#include <chrono>
#include <algorithm>
#include <array>
#include <cctype>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <functional>
#include <future>
#include <iomanip>
#include <iostream>
#include <limits>
#include <memory>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "fto/alg.h"
#include "fto/candidate_score.h"
#include "fto/center_bridge.h"
#include "fto/ida.h"
#include "fto/pdb.h"
#include "fto/rank.h"

using namespace fto;

namespace {

struct VerificationCase {
    std::string name;
    std::string scramble;
    int max_depth = 0;
    std::optional<int> expect_depth;
    std::optional<int> expect_no_solution_through;
    int line_number = 0;
    int search_start_depth = 0;
    bool resumed = false;
};

struct GpuPrefixNode {
    FtoState state;
    std::array<uint8_t, 8> moves{};
    std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs> bridge_ranks{};
    uint64_t edge_rank = 0;
    uint8_t bridge_rank_count = 0;
    uint8_t length = 0;
    Move last_move = Move::R;
    int h = 0;
    int edge_h = 0;
    int bridge_h = 0;
    int cpu_h = 0;
};

struct GpuPrefixDepthStats {
    int depth = 0;
    uint64_t survivors = 0;
    uint64_t pruned = 0;
};

struct GpuIdaDepthStats {
    int depth = 0;
    uint64_t leaves = 0;
    uint64_t split_nodes = 0;
    uint64_t gpu_nodes = 0;
    uint64_t gpu_child_evaluated = 0;
    uint64_t gpu_child_pruned = 0;
    uint64_t gpu_ms = 0;
    uint64_t batches = 0;
    uint64_t queue_wait_ms = 0;
    bool fallback = false;
};

struct GpuPrefixProofStats {
    bool enabled = false;
    int prefix_depth = 0;
    size_t score_batch = 0;
    uint64_t prefixes = 0;
    uint64_t gpu_score_ms = 0;
    bool gpu_ida_enabled = false;
    int gpu_ida_depth = 0;
    size_t gpu_ida_batch = 0;
    uint64_t gpu_ida_leaves = 0;
    uint64_t gpu_ida_split_nodes = 0;
    uint64_t gpu_ida_nodes = 0;
    uint64_t gpu_ida_child_evaluated = 0;
    uint64_t gpu_ida_child_pruned = 0;
    uint64_t gpu_ida_ms = 0;
    uint64_t gpu_ida_batches = 0;
    uint64_t gpu_ida_queue_wait_ms = 0;
    uint64_t gpu_ida_fallback_depths = 0;
    std::vector<GpuPrefixDepthStats> depths;
    std::vector<GpuIdaDepthStats> gpu_ida_depths;
    std::string gpu_heuristic_stack;
    bool gpu_full_projection_enabled = false;
    bool gpu_child_pruning_enabled = false;
    int gpu_child_prune_max_remaining = -1;
    uint64_t max_active_survivors = 0;
    bool bounded_partial = false;
    int bounded_partial_active_depth = -1;
    uint64_t bounded_completed_survivors = 0;
    uint64_t bounded_active_survivor_count = 0;
};

struct VerifyCheckpoint {
    bool reusable = false;
    uint64_t survivor_checksum = 0;
    int completed_no_solution_through = -1;
    int active_depth = -1;
    int active_prefix_depth = -1;
    uint64_t completed_survivors = 0;
    uint64_t active_survivor_count = 0;
    uint64_t active_depth_nodes = 0;
    std::vector<uint64_t> nodes_by_depth;
};

struct VerifyMetricsSink {
    std::string path;
    std::chrono::steady_clock::time_point start_steady = std::chrono::steady_clock::now();
    std::chrono::steady_clock::time_point last_steady = start_steady;
    bool has_last = false;
    uint64_t last_completed_survivors = 0;
    uint64_t last_active_depth_nodes = 0;
    uint64_t last_gpu_nodes = 0;
    uint64_t last_gpu_batches = 0;
    uint64_t last_gpu_leaves = 0;
    uint64_t last_gpu_split_nodes = 0;
    uint64_t last_gpu_ms = 0;
    uint64_t last_gpu_queue_wait_ms = 0;
};

std::string trim(const std::string& value) {
    const char* ws = " \t\r\n";
    const size_t first = value.find_first_not_of(ws);
    if (first == std::string::npos) return "";
    const size_t last = value.find_last_not_of(ws);
    return value.substr(first, last - first + 1);
}

std::vector<std::string> split_pipe(const std::string& line) {
    std::vector<std::string> out;
    size_t start = 0;
    while (start <= line.size()) {
        const size_t pos = line.find('|', start);
        if (pos == std::string::npos) {
            out.push_back(line.substr(start));
            break;
        }
        out.push_back(line.substr(start, pos - start));
        start = pos + 1;
    }
    return out;
}

std::optional<int> parse_optional_int(const std::string& value, const std::string& field, int line_number) {
    const std::string cleaned = trim(value);
    if (cleaned.empty()) return std::nullopt;
    try {
        size_t used = 0;
        const int result = std::stoi(cleaned, &used);
        if (used != cleaned.size()) throw std::invalid_argument("trailing characters");
        return result;
    } catch (const std::exception&) {
        std::ostringstream msg;
        msg << "line " << line_number << ": bad integer in " << field;
        throw std::runtime_error(msg.str());
    }
}

int parse_required_int(const std::string& value, const std::string& field, int line_number) {
    const auto parsed = parse_optional_int(value, field, line_number);
    if (!parsed.has_value()) {
        std::ostringstream msg;
        msg << "line " << line_number << ": missing required " << field;
        throw std::runtime_error(msg.str());
    }
    return *parsed;
}

std::vector<VerificationCase> load_cases(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("could not open cases file: " + path);

    std::vector<VerificationCase> cases;
    std::string line;
    int line_number = 0;
    while (std::getline(in, line)) {
        ++line_number;
        if (line_number == 1 && line.size() >= 3 &&
            static_cast<unsigned char>(line[0]) == 0xEF &&
            static_cast<unsigned char>(line[1]) == 0xBB &&
            static_cast<unsigned char>(line[2]) == 0xBF) {
            line.erase(0, 3);
        }

        const std::string cleaned = trim(line);
        if (cleaned.empty() || cleaned[0] == '#') continue;
        if (cleaned == "name|max_depth|expect_depth|expect_no_solution_through|scramble") continue;

        const std::vector<std::string> fields = split_pipe(line);
        if (fields.size() != 5) {
            std::ostringstream msg;
            msg << "line " << line_number << ": expected 5 pipe-delimited fields";
            throw std::runtime_error(msg.str());
        }

        VerificationCase c;
        c.name = trim(fields[0]);
        c.max_depth = parse_required_int(fields[1], "max_depth", line_number);
        c.expect_depth = parse_optional_int(fields[2], "expect_depth", line_number);
        c.expect_no_solution_through =
            parse_optional_int(fields[3], "expect_no_solution_through", line_number);
        c.scramble = trim(fields[4]);
        c.line_number = line_number;

        if (c.name.empty()) {
            std::ostringstream msg;
            msg << "line " << line_number << ": missing case name";
            throw std::runtime_error(msg.str());
        }
        if (c.max_depth < 0 || c.max_depth == std::numeric_limits<int>::max()) {
            std::ostringstream msg;
            msg << "line " << line_number << ": max_depth must be nonnegative and below INT_MAX";
            throw std::runtime_error(msg.str());
        }
        if (c.expect_depth.has_value() == c.expect_no_solution_through.has_value()) {
            std::ostringstream msg;
            msg << "line " << line_number
                << ": provide exactly one of expect_depth or expect_no_solution_through";
            throw std::runtime_error(msg.str());
        }
        if (c.expect_depth && (*c.expect_depth < 0 || *c.expect_depth > c.max_depth)) {
            std::ostringstream msg;
            msg << "line " << line_number << ": expect_depth must be between 0 and max_depth";
            throw std::runtime_error(msg.str());
        }
        if (c.expect_no_solution_through.has_value()) {
            if (*c.expect_no_solution_through < 0 || c.max_depth < *c.expect_no_solution_through) {
                std::ostringstream msg;
                msg << "line " << line_number
                    << ": max_depth must be at least expect_no_solution_through";
                throw std::runtime_error(msg.str());
            }
        }

        cases.push_back(c);
    }

    if (in.bad()) throw std::runtime_error("error reading cases file: " + path);
    if (cases.empty()) throw std::runtime_error("cases file contains no verification cases");
    return cases;
}

std::string arg_value(int argc, char** argv, const std::string& key, const std::string& fallback = "") {
    for (int i = 1; i + 1 < argc; ++i) {
        if (argv[i] == key) return argv[i + 1];
    }
    return fallback;
}

std::vector<std::string> arg_values(int argc, char** argv, const std::string& key) {
    std::vector<std::string> values;
    for (int i = 1; i + 1 < argc; ++i) {
        if (argv[i] == key) values.push_back(argv[i + 1]);
    }
    return values;
}

int int_arg(int argc, char** argv, const std::string& key, int fallback) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return fallback;
    size_t used = 0;
    const int result = std::stoi(value, &used);
    if (used != value.size()) throw std::invalid_argument("invalid " + key);
    return result;
}

uint64_t uint64_arg(int argc, char** argv, const std::string& key, uint64_t fallback) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return fallback;
    if (value.find_first_not_of("0123456789") != std::string::npos) {
        throw std::invalid_argument("invalid " + key);
    }
    return static_cast<uint64_t>(std::stoull(value));
}

bool has_arg(int argc, char** argv, const std::string& key) {
    for (int i = 1; i < argc; ++i) {
        if (argv[i] == key) return true;
    }
    return false;
}

void print_usage() {
    std::cout
        << "fto_verify_cases --cases tests\\cases\\shallow_cases.txt [--edge-pdb path]\n"
        << "                 [--center-bridge-pdb path]... [--no-default-pdbs]\n"
        << "                 [--gpu-prefix-depth N] [--gpu-prefix-batch N]\n"
        << "                 [--gpu-recursive-ida] [--gpu-recursive-depth N]\n"
        << "                 [--gpu-recursive-batch N]\n"
        << "                 [--gpu-legacy-heuristic] [--no-gpu-child-pruning]\n"
        << "                 [--gpu-child-prune-max-remaining N]\n"
        << "                 [--checkpoint-survivors N]\n"
        << "                 [--max-active-survivors N]\n"
        << "                 [--branch-ledger-out path]\n"
        << "                 [--start-depth N] [--assume-no-solution-through N]\n"
        << "                 [--no-vertex-pdb] [--no-center-pdb] [--no-center-pair-pdb]\n"
        << "                 [--no-move-ordering] [--no-commutation-pruning]\n"
        << "                 [--jsonl] [--proof-out path]\n"
        << "                 [--checkpoint-out path] [--no-resume-checkpoint]\n\n"
        << "                 [--case-batch-count N] [--case-batch-index N]\n\n"
        << "                 [--metrics-out path]\n\n"
        << "Case file format:\n"
        << "  name|max_depth|expect_depth|expect_no_solution_through|scramble\n";
}

std::vector<VerificationCase> filter_cases_for_batch(
    const std::vector<VerificationCase>& cases,
    int case_batch_count,
    int case_batch_index) {
    if (case_batch_count <= 1) return cases;
    std::vector<VerificationCase> filtered;
    filtered.reserve(cases.size());
    for (size_t i = 0; i < cases.size(); ++i) {
        if (static_cast<int>(i % static_cast<size_t>(case_batch_count)) == case_batch_index) {
            filtered.push_back(cases[i]);
        }
    }
    return filtered;
}

FtoState state_from_scramble(const std::string& scramble) {
    FtoState state = FtoState::solved();
    for (Move move : parse_alg(scramble)) apply_move(state, move);
    return state;
}

std::string json_escape(const std::string& value) {
    std::string out;
    out.reserve(value.size() + 8);
    for (char ch : value) {
        switch (ch) {
        case '\\': out += "\\\\"; break;
        case '"': out += "\\\""; break;
        case '\n': out += "\\n"; break;
        case '\r': out += "\\r"; break;
        case '\t': out += "\\t"; break;
        default: out += ch; break;
        }
    }
    return out;
}

std::string text_quote(const std::string& value) {
    return "\"" + json_escape(value) + "\"";
}

std::string current_time_iso() {
    const auto now = std::chrono::system_clock::now();
    const std::time_t tt = std::chrono::system_clock::to_time_t(now);
    std::tm tm{};
#if defined(_WIN32)
    localtime_s(&tm, &tt);
#else
    localtime_r(&tt, &tm);
#endif
    std::ostringstream out;
    out << std::put_time(&tm, "%Y-%m-%dT%H:%M:%S");
    return out.str();
}

std::string nodes_by_depth_csv(const std::vector<uint64_t>& nodes_by_depth) {
    std::ostringstream out;
    for (size_t i = 0; i < nodes_by_depth.size(); ++i) {
        if (i != 0) out << ",";
        out << nodes_by_depth[i];
    }
    return out.str();
}

std::vector<uint64_t> parse_nodes_by_depth_csv(const std::string& text) {
    std::vector<uint64_t> out;
    if (text.empty()) return out;

    size_t start = 0;
    while (start <= text.size()) {
        const size_t pos = text.find(',', start);
        const std::string part = trim(text.substr(start, pos == std::string::npos
            ? std::string::npos
            : pos - start));
        if (!part.empty()) {
            out.push_back(static_cast<uint64_t>(std::stoull(part)));
        }
        if (pos == std::string::npos) break;
        start = pos + 1;
    }
    return out;
}

std::optional<std::string> json_string_field(const std::string& line, const std::string& key) {
    const std::string needle = "\"" + key + "\":\"";
    const size_t start = line.find(needle);
    if (start == std::string::npos) return std::nullopt;
    std::string out;
    for (size_t i = start + needle.size(); i < line.size(); ++i) {
        const char ch = line[i];
        if (ch == '\\' && i + 1 < line.size()) {
            const char next = line[++i];
            switch (next) {
            case 'n': out.push_back('\n'); break;
            case '"': out.push_back('"'); break;
            case '\\': out.push_back('\\'); break;
            default: out.push_back(next); break;
            }
            continue;
        }
        if (ch == '"') return out;
        out.push_back(ch);
    }
    return std::nullopt;
}

std::optional<int> json_int_field(const std::string& line, const std::string& key) {
    const std::string needle = "\"" + key + "\":";
    const size_t start = line.find(needle);
    if (start == std::string::npos) return std::nullopt;
    size_t value_start = start + needle.size();
    while (value_start < line.size() && line[value_start] == ' ') ++value_start;
    size_t value_end = value_start;
    if (value_end < line.size() && line[value_end] == '-') ++value_end;
    while (value_end < line.size() && std::isdigit(static_cast<unsigned char>(line[value_end]))) {
        ++value_end;
    }
    if (value_end == value_start) return std::nullopt;
    return std::stoi(line.substr(value_start, value_end - value_start));
}

std::optional<uint64_t> json_uint64_field(const std::string& line, const std::string& key) {
    const std::string needle = "\"" + key + "\":";
    const size_t start = line.find(needle);
    if (start == std::string::npos) return std::nullopt;
    size_t value_start = start + needle.size();
    while (value_start < line.size() && line[value_start] == ' ') ++value_start;
    size_t value_end = value_start;
    while (value_end < line.size() && std::isdigit(static_cast<unsigned char>(line[value_end]))) {
        ++value_end;
    }
    if (value_end == value_start) return std::nullopt;
    return static_cast<uint64_t>(std::stoull(line.substr(value_start, value_end - value_start)));
}

// Guard against torn writes and accidental edits. Checkpoints remain trusted
// local inputs, never independently verified proof certificates.
uint64_t checkpoint_checksum(const std::string& payload) {
    uint64_t hash = 14695981039346656037ull;
    for (unsigned char ch : payload) hash = (hash ^ ch) * 1099511628211ull;
    return hash;
}

VerifyCheckpoint load_verify_checkpoint(
    const std::string& checkpoint_path,
    const VerificationCase& c) {

    VerifyCheckpoint checkpoint;
    if (checkpoint_path.empty()) return checkpoint;

    std::ifstream in(checkpoint_path);
    if (!in) return checkpoint;

    std::string line;
    while (std::getline(in, line)) {
        if (line.rfind("{\"verifier_checkpoint\":{", 0) != 0) continue;
        const std::string marker = ",\"record_checksum\":";
        const auto end = line.rfind(marker);
        if (end == std::string::npos ||
            line.substr(end) != marker + std::to_string(checkpoint_checksum(line.substr(0, end))) + "}}") {
            continue;
        }

        const auto name = json_string_field(line, "name");
        const auto scramble = json_string_field(line, "scramble");
        const auto completed = json_int_field(line, "completed_no_solution_through");
        const auto active_depth = json_int_field(line, "active_depth");
        const auto active_prefix_depth = json_int_field(line, "active_prefix_depth");
        const auto completed_survivors = json_uint64_field(line, "completed_survivors");
        const auto active_survivor_count = json_uint64_field(line, "active_survivor_count");
        const auto active_depth_nodes = json_uint64_field(line, "active_depth_nodes");
        const auto nodes_csv = json_string_field(line, "nodes_by_depth");
        if (!name.has_value() || !scramble.has_value() || !completed.has_value()) continue;
        if (*name != c.name || *scramble != c.scramble) continue;

        // Version 1 could silently carry an assumed lower bound into a fresh run.
        if (json_int_field(line, "version") != 2 ||
            json_string_field(line, "goal_mode") != "fixed" ||
            json_int_field(line, "search_start_depth") != c.search_start_depth ||
            json_int_field(line, "max_depth") != c.max_depth ||
            !nodes_csv || !active_depth || !active_prefix_depth || !completed_survivors ||
            !active_survivor_count || !active_depth_nodes ||
            *completed < c.search_start_depth - 1 || *completed > c.max_depth ||
            (*active_depth != -1 && *active_depth != *completed + 1) ||
            *completed_survivors > *active_survivor_count) continue;
        const auto checksum = json_uint64_field(line, "survivor_checksum");
        if (!checksum) continue;
        const auto nodes = parse_nodes_by_depth_csv(*nodes_csv);
        if (nodes.size() != static_cast<size_t>(*completed - c.search_start_depth + 1)) continue;

        checkpoint.reusable = true;
        checkpoint.survivor_checksum = *checksum;
        checkpoint.completed_no_solution_through = *completed;
        checkpoint.active_depth = active_depth.value_or(-1);
        checkpoint.active_prefix_depth = active_prefix_depth.value_or(-1);
        checkpoint.completed_survivors = completed_survivors.value_or(0);
        checkpoint.active_survivor_count = active_survivor_count.value_or(0);
        checkpoint.active_depth_nodes = active_depth_nodes.value_or(0);
        checkpoint.nodes_by_depth = nodes;
    }
    return checkpoint;
}

void write_verify_checkpoint(
    const std::string& checkpoint_path,
    const VerificationCase& c,
    int completed_no_solution_through,
    int active_depth,
    int active_prefix_depth,
    uint64_t completed_survivors,
    uint64_t active_survivor_count,
    uint64_t active_depth_nodes,
    const std::vector<uint64_t>& nodes_by_depth,
    uint64_t max_active_survivors = 0,
    bool bounded_partial = false,
    uint64_t survivor_checksum = 0) {

    if (checkpoint_path.empty()) return;
    const std::filesystem::path path(checkpoint_path);
    if (path.has_parent_path()) {
        std::filesystem::create_directories(path.parent_path());
    }

    const std::filesystem::path tmp = path.string() + ".tmp";
    {
        std::ofstream out(tmp, std::ios::binary);
        if (!out) throw std::runtime_error("could not write verifier checkpoint: " + checkpoint_path);
        std::ostringstream payload;
        payload
            << "{\"verifier_checkpoint\":{\"version\":2,\"goal_mode\":\"fixed\""
            << ",\"search_start_depth\":" << c.search_start_depth
            << ",\"survivor_checksum\":" << survivor_checksum
            << ",\"name\":\"" << json_escape(c.name) << "\""
            << ",\"line\":" << c.line_number
            << ",\"max_depth\":" << c.max_depth
            << ",\"completed_no_solution_through\":" << completed_no_solution_through
            << ",\"active_depth\":" << active_depth
            << ",\"active_prefix_depth\":" << active_prefix_depth
            << ",\"completed_survivors\":" << completed_survivors
            << ",\"active_survivor_count\":" << active_survivor_count
            << ",\"remaining_survivors\":"
            << (completed_survivors >= active_survivor_count
                ? 0
                : active_survivor_count - completed_survivors)
            << ",\"max_active_survivors\":" << max_active_survivors
            << ",\"benchmark_partial\":" << (bounded_partial ? "true" : "false")
            << ",\"active_depth_nodes\":" << active_depth_nodes
            << ",\"nodes_by_depth\":\"" << json_escape(nodes_by_depth_csv(nodes_by_depth)) << "\""
            << ",\"scramble\":\"" << json_escape(c.scramble) << "\"";
        const std::string record = payload.str();
        out << record << ",\"record_checksum\":" << checkpoint_checksum(record) << "}}\n";
        out.close();
        if (!out) throw std::runtime_error("incomplete verifier checkpoint: " + checkpoint_path);
    }

    std::error_code ec;
    std::filesystem::rename(tmp, path, ec);
    if (ec) {
        std::filesystem::remove(path, ec);
        ec.clear();
        std::filesystem::rename(tmp, path, ec);
        if (ec) {
            throw std::runtime_error("could not replace verifier checkpoint: " + checkpoint_path);
        }
    }
}

std::string gpu_prefix_depth_stats_csv(const std::vector<GpuPrefixDepthStats>& depths) {
    std::ostringstream out;
    for (size_t i = 0; i < depths.size(); ++i) {
        if (i != 0) out << ",";
        out << depths[i].depth << ":" << depths[i].survivors << "/" << depths[i].pruned;
    }
    return out.str();
}

std::string gpu_ida_depth_stats_csv(const std::vector<GpuIdaDepthStats>& depths) {
    std::ostringstream out;
    for (size_t i = 0; i < depths.size(); ++i) {
        if (i != 0) out << ",";
        out
            << depths[i].depth
            << ":leaves=" << depths[i].leaves
            << "/split=" << depths[i].split_nodes
            << "/gpu_nodes=" << depths[i].gpu_nodes
            << "/child_evaluated=" << depths[i].gpu_child_evaluated
            << "/child_pruned=" << depths[i].gpu_child_pruned
            << "/gpu_ms=" << depths[i].gpu_ms
            << "/batches=" << depths[i].batches
            << "/queue_wait_ms=" << depths[i].queue_wait_ms
            << "/fallback=" << (depths[i].fallback ? "yes" : "no");
    }
    return out.str();
}

struct StateSignature {
    uint64_t edge_rank = 0;
    uint32_t vertex_raw_rank = 0;
    std::array<uint32_t, 2> center_ranks{};
};

StateSignature signature_for(const FtoState& state) {
    StateSignature sig;
    sig.edge_rank = rank_edges_even_12(state.edge_perm);
    sig.vertex_raw_rank = rank_vertices_raw(state);
    sig.center_ranks = rank_regular_centers(state);
    return sig;
}

bool solution_solves(const FtoState& start, const std::vector<Move>& solution) {
    FtoState state = start;
    for (Move move : solution) apply_move(state, move);
    return state.is_solved();
}

bool expectation_ok(const VerificationCase& c, const IdaProof& proof) {
    if (c.expect_depth.has_value()) {
        return proof.found && proof.depth == *c.expect_depth;
    }
    if (c.expect_no_solution_through.has_value()) {
        return !proof.found || proof.depth > *c.expect_no_solution_through;
    }
    return false;
}

bool expectation_ok_with_assumption(
    const VerificationCase& c,
    const IdaProof& proof,
    int start_depth,
    int assumed_no_solution_through) {
    if (c.expect_depth.has_value()) {
        return expectation_ok(c, proof);
    }
    if (!c.expect_no_solution_through.has_value()) return false;
    if (proof.found && proof.depth <= *c.expect_no_solution_through) return false;
    if (start_depth <= 0) return proof.max_depth_searched >= *c.expect_no_solution_through;
    return assumed_no_solution_through >= start_depth - 1 &&
           proof.max_depth_searched >= *c.expect_no_solution_through;
}

int cpu_projection_heuristic_bounded(
    const FtoState& state,
    const HeuristicSet& heuristics,
    int cutoff) {
    int h = 0;
    auto raise = [&](int value) {
        h = std::max(h, value);
        return h > cutoff;
    };

    if (heuristics.vertex_pdb) {
        if (raise(vertex_pdb_distance(state))) return h;
    }
    if (heuristics.center_pdb) {
        if (raise(center_pdb_distance_bounded(state, cutoff))) return h;
    }
    if (heuristics.center_pair_pdb) {
        if (raise(center_pair_pdb_distance_bounded(state, cutoff))) return h;
    }
    return h;
}

int gpu_split_heuristic_bounded(
    const FtoState& state,
    const HeuristicSet& heuristics,
    uint64_t edge_rank,
    const std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs>& bridge_ranks,
    uint8_t bridge_rank_count,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    int cutoff) {

    int h = 0;
    auto raise = [&](int value) {
        h = std::max(h, value);
        return h > cutoff;
    };

    if (heuristics.edge_pdb != nullptr && heuristics.edge_pdb->is_set(edge_rank)) {
        if (raise(static_cast<int>(heuristics.edge_pdb->get(edge_rank)))) return h;
    }
    if (heuristics.vertex_pdb) {
        if (raise(vertex_pdb_distance(state))) return h;
    }
    if (heuristics.center_pdb) {
        if (raise(center_pdb_distance_bounded(state, cutoff))) return h;
    }
    if (heuristics.center_pair_pdb) {
        if (raise(center_pair_pdb_distance_bounded(state, cutoff))) return h;
    }

    const size_t bridge_limit = std::min<size_t>(
        std::min<size_t>(static_cast<size_t>(bridge_rank_count), center_bridge_pdbs.size()),
        bridge_ranks.size());
    for (size_t bridge = 0; bridge < bridge_limit; ++bridge) {
        const CenterBridgePdb* pdb = center_bridge_pdbs[bridge];
        if (pdb == nullptr) continue;
        const uint32_t rank = bridge_ranks[bridge];
        if (pdb->is_set(rank)) {
            if (raise(static_cast<int>(pdb->get(rank)))) return h;
        }
    }
    return h;
}

void generate_gpu_prefixes_rec(
    const FtoState& state,
    int remaining,
    Move last,
    bool has_last,
    const IdaOptions& options,
    std::array<uint8_t, 8>& moves,
    int length,
    std::vector<GpuPrefixNode>& out) {

    if (remaining == 0) {
        GpuPrefixNode node;
        node.state = state;
        node.moves = moves;
        node.length = static_cast<uint8_t>(length);
        node.last_move = last;
        out.push_back(node);
        return;
    }

    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        if (has_last) {
            const int face = move_face(move);
            const int last_face = move_face(last);
            if (face == last_face ||
                (options.commutation_pruning &&
                 move_faces_commute(face, last_face) &&
                 face < last_face)) {
                continue;
            }
        }
        FtoState child = state;
        apply_move(child, move);
        moves[static_cast<size_t>(length)] = static_cast<uint8_t>(mi);
        generate_gpu_prefixes_rec(child, remaining - 1, move, true, options, moves, length + 1, out);
    }
}

uint64_t canonical_prefix_count(int prefix_depth, const IdaOptions& options) {
    if (prefix_depth <= 0) return 0;
    std::array<uint64_t, kNumMoves> by_last{};
    by_last.fill(1);
    uint64_t total = kNumMoves;
    for (int depth = 1; depth < prefix_depth; ++depth) {
        std::array<uint64_t, kNumMoves> next{};
        total = 0;
        for (int last_idx = 0; last_idx < kNumMoves; ++last_idx) {
            const Move last = static_cast<Move>(last_idx);
            for (int mi = 0; mi < kNumMoves; ++mi) {
                const Move move = static_cast<Move>(mi);
                const int face = move_face(move);
                const int last_face = move_face(last);
                if (face == last_face ||
                    (options.commutation_pruning &&
                     move_faces_commute(face, last_face) &&
                     face < last_face)) {
                    continue;
                }
                next[mi] += by_last[last_idx];
            }
        }
        for (uint64_t count : next) total += count;
        by_last = next;
    }
    return total;
}

std::vector<GpuPrefixNode> generate_gpu_prefixes(
    const FtoState& start,
    int prefix_depth,
    const IdaOptions& options) {
    std::vector<GpuPrefixNode> prefixes;
    if (prefix_depth <= 0) return prefixes;
    const uint64_t expected = canonical_prefix_count(prefix_depth, options);
    if (expected <= static_cast<uint64_t>(std::numeric_limits<size_t>::max())) {
        prefixes.reserve(static_cast<size_t>(expected));
    }
    std::array<uint8_t, 8> moves{};
    generate_gpu_prefixes_rec(start, prefix_depth, Move::R, false, options, moves, 0, prefixes);
    return prefixes;
}

void score_gpu_prefixes(
    std::vector<GpuPrefixNode>& prefixes,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    const CandidateGpuScorer& scorer,
    size_t score_batch,
    int max_remaining_after_prefix,
    GpuPrefixProofStats& stats) {

    if (score_batch == 0) score_batch = 262144;
    stats.score_batch = score_batch;

    const auto start = std::chrono::steady_clock::now();
    std::vector<uint64_t> edge_ranks;
    std::vector<uint32_t> bridge_ranks;
    for (size_t base = 0; base < prefixes.size(); base += score_batch) {
        const size_t count = std::min(score_batch, prefixes.size() - base);
        edge_ranks.clear();
        bridge_ranks.clear();
        edge_ranks.reserve(count);
        bridge_ranks.reserve(count * center_bridge_pdbs.size());

        for (size_t i = 0; i < count; ++i) {
            const FtoState& state = prefixes[base + i].state;
            edge_ranks.push_back(rank_edges_even_12(state.edge_perm));
            for (const CenterBridgePdb* pdb : center_bridge_pdbs) {
                bridge_ranks.push_back(static_cast<uint32_t>(
                    rank_center_bridge_projection(state, pdb->spec())));
            }
        }

        const CandidateGpuScores scores = scorer.score(edge_ranks, bridge_ranks);
        for (size_t i = 0; i < count; ++i) {
            GpuPrefixNode& node = prefixes[base + i];
            node.edge_rank = edge_ranks[i];
            node.bridge_rank_count = static_cast<uint8_t>(
                std::min<size_t>(center_bridge_pdbs.size(), node.bridge_ranks.size()));
            for (size_t bridge = 0; bridge < static_cast<size_t>(node.bridge_rank_count); ++bridge) {
                node.bridge_ranks[bridge] =
                    bridge_ranks[i * center_bridge_pdbs.size() + bridge];
            }
            node.edge_h = i < scores.edge_h.size() ? scores.edge_h[i] : 0;
            node.bridge_h = i < scores.center_bridge_h.size() ? scores.center_bridge_h[i] : 0;
            const int gpu_h = std::max(node.edge_h, node.bridge_h);
            if (gpu_h > max_remaining_after_prefix) {
                node.cpu_h = 0;
                node.h = gpu_h;
                continue;
            }
            node.cpu_h = cpu_projection_heuristic_bounded(
                node.state,
                heuristics,
                max_remaining_after_prefix);
            node.h = std::max(node.cpu_h, gpu_h);
        }
    }
    const auto end = std::chrono::steady_clock::now();
    stats.gpu_score_ms = static_cast<uint64_t>(
        std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count());
}

IdaSearchPrefix to_ida_prefix(const GpuPrefixNode& node) {
    IdaSearchPrefix prefix;
    prefix.state = node.state;
    prefix.moves.reserve(node.length);
    for (int i = 0; i < node.length; ++i) {
        prefix.moves.push_back(static_cast<Move>(node.moves[static_cast<size_t>(i)]));
    }
    prefix.last_move = node.last_move;
    prefix.has_last_move = node.length > 0;
    return prefix;
}

std::vector<IdaSearchPrefix> to_ida_prefixes(
    const std::vector<const GpuPrefixNode*>& nodes) {

    std::vector<IdaSearchPrefix> prefixes;
    prefixes.reserve(nodes.size());
    for (const GpuPrefixNode* node : nodes) {
        prefixes.push_back(to_ida_prefix(*node));
    }
    return prefixes;
}

void append_prefix_moves(const GpuPrefixNode& node, std::vector<Move>& path) {
    path.clear();
    path.reserve(node.length + kCandidateGpuIdaMaxSuffixDepth);
    for (int i = 0; i < node.length; ++i) {
        path.push_back(static_cast<Move>(node.moves[static_cast<size_t>(i)]));
    }
}

struct SplitMoveCandidate {
    Move move = Move::R;
    int heuristic = 0;
    int order = 0;
    FtoState state;
    uint64_t edge_rank = 0;
    std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs> bridge_ranks{};
    uint8_t bridge_rank_count = 0;
};

// The survivor count alone does not identify a prefix list. Changing PDBs
// or commutation pruning can change the list without changing its size.
uint64_t survivor_checksum(const std::vector<const GpuPrefixNode*>& survivors) {
    uint64_t hash = 14695981039346656037ull;
    for (const auto* prefix : survivors) {
        hash = (hash ^ prefix->length) * 1099511628211ull;
        for (int i = 0; i < prefix->length; ++i) {
            hash = (hash ^ prefix->moves[i]) * 1099511628211ull;
        }
    }
    return hash;
}

struct GpuIdaDepthRun {
    IdaProof proof;
    bool partial = false;
    uint64_t resumed_nodes = 0;
    uint64_t leaves = 0;
    uint64_t split_nodes = 0;
    uint64_t gpu_nodes = 0;
    uint64_t gpu_child_evaluated = 0;
    uint64_t gpu_child_pruned = 0;
    uint64_t gpu_ms = 0;
    uint64_t batches = 0;
    uint64_t queue_wait_ms = 0;
};

void append_verify_branch_ledger(
    const std::string& ledger_path,
    const VerificationCase& c,
    int active_depth,
    int active_prefix_depth,
    uint64_t branch_start,
    uint64_t branch_end,
    uint64_t active_survivor_count,
    uint64_t active_depth_nodes,
    uint64_t chunk_nodes,
    const GpuIdaDepthRun* gpu_run) {

    if (ledger_path.empty() || branch_end <= branch_start) return;
    const std::filesystem::path path(ledger_path);
    if (path.has_parent_path()) {
        std::filesystem::create_directories(path.parent_path());
    }

    std::ofstream out(path, std::ios::binary | std::ios::app);
    if (!out) throw std::runtime_error("could not append verifier branch ledger: " + ledger_path);
    out
        << "{\"verifier_branch_chunk\":{\"version\":1"
        << ",\"timestamp\":\"" << current_time_iso() << "\""
        << ",\"name\":\"" << json_escape(c.name) << "\""
        << ",\"line\":" << c.line_number
        << ",\"max_depth\":" << c.max_depth
        << ",\"active_depth\":" << active_depth
        << ",\"active_prefix_depth\":" << active_prefix_depth
        << ",\"branch_start\":" << branch_start
        << ",\"branch_end\":" << branch_end
        << ",\"completed_survivors\":" << branch_end
        << ",\"active_survivor_count\":" << active_survivor_count
        << ",\"status\":\"no_solution\""
        << ",\"active_depth_nodes\":" << active_depth_nodes
        << ",\"chunk_nodes\":" << chunk_nodes;
    if (gpu_run != nullptr) {
        out
            << ",\"gpu_nodes\":" << gpu_run->gpu_nodes
            << ",\"gpu_child_evaluated\":" << gpu_run->gpu_child_evaluated
            << ",\"gpu_child_pruned\":" << gpu_run->gpu_child_pruned
            << ",\"gpu_batches\":" << gpu_run->batches
            << ",\"gpu_leaves\":" << gpu_run->leaves
            << ",\"gpu_split_nodes\":" << gpu_run->split_nodes
            << ",\"gpu_ms\":" << gpu_run->gpu_ms
            << ",\"gpu_queue_wait_ms\":" << gpu_run->queue_wait_ms;
    }
    out
        << ",\"scramble\":\"" << json_escape(c.scramble) << "\""
        << "}}\n";
}

uint64_t gpu_ida_run_nodes(const GpuIdaDepthRun& run) {
    return run.resumed_nodes + run.split_nodes + run.gpu_nodes;
}

uint64_t estimate_gpu_split_leaves_per_survivor(int split_remaining) {
    uint64_t leaves = 1;
    for (int i = 0; i < split_remaining; ++i) {
        if (leaves > std::numeric_limits<uint64_t>::max() / 8) {
            return std::numeric_limits<uint64_t>::max();
        }
        leaves *= 8;
    }
    return leaves;
}

void write_verify_metrics_snapshot(
    VerifyMetricsSink& sink,
    const VerificationCase& c,
    const std::string& event,
    int active_depth,
    int active_prefix_depth,
    uint64_t completed_survivors,
    uint64_t active_survivor_count,
    uint64_t active_depth_nodes,
    const GpuIdaDepthRun* gpu_run,
    uint64_t max_active_survivors = 0) {

    if (sink.path.empty()) return;
    try {
    const std::filesystem::path path(sink.path);
    if (path.has_parent_path()) {
        std::filesystem::create_directories(path.parent_path());
    }

    const auto now = std::chrono::steady_clock::now();
    const uint64_t elapsed_ms = static_cast<uint64_t>(
        std::chrono::duration_cast<std::chrono::milliseconds>(now - sink.start_steady).count());
    const uint64_t delta_ms = sink.has_last
        ? static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::milliseconds>(now - sink.last_steady).count())
        : 0;
    const uint64_t gpu_nodes = gpu_run == nullptr ? 0 : gpu_run->gpu_nodes;
    const uint64_t gpu_child_evaluated = gpu_run == nullptr ? 0 : gpu_run->gpu_child_evaluated;
    const uint64_t gpu_child_pruned = gpu_run == nullptr ? 0 : gpu_run->gpu_child_pruned;
    const uint64_t gpu_batches = gpu_run == nullptr ? 0 : gpu_run->batches;
    const uint64_t gpu_leaves = gpu_run == nullptr ? 0 : gpu_run->leaves;
    const uint64_t gpu_split_nodes = gpu_run == nullptr ? 0 : gpu_run->split_nodes;
    const uint64_t gpu_ms = gpu_run == nullptr ? 0 : gpu_run->gpu_ms;
    const uint64_t gpu_queue_wait_ms = gpu_run == nullptr ? 0 : gpu_run->queue_wait_ms;

    const uint64_t delta_completed = sink.has_last && completed_survivors >= sink.last_completed_survivors
        ? completed_survivors - sink.last_completed_survivors
        : 0;
    const uint64_t delta_nodes = sink.has_last && active_depth_nodes >= sink.last_active_depth_nodes
        ? active_depth_nodes - sink.last_active_depth_nodes
        : 0;
    const uint64_t delta_gpu_nodes = sink.has_last && gpu_nodes >= sink.last_gpu_nodes
        ? gpu_nodes - sink.last_gpu_nodes
        : 0;
    const uint64_t delta_gpu_batches = sink.has_last && gpu_batches >= sink.last_gpu_batches
        ? gpu_batches - sink.last_gpu_batches
        : 0;
    const uint64_t delta_gpu_leaves = sink.has_last && gpu_leaves >= sink.last_gpu_leaves
        ? gpu_leaves - sink.last_gpu_leaves
        : 0;
    const uint64_t delta_gpu_split_nodes = sink.has_last && gpu_split_nodes >= sink.last_gpu_split_nodes
        ? gpu_split_nodes - sink.last_gpu_split_nodes
        : 0;
    const uint64_t delta_gpu_ms = sink.has_last && gpu_ms >= sink.last_gpu_ms
        ? gpu_ms - sink.last_gpu_ms
        : 0;
    const uint64_t delta_gpu_queue_wait_ms =
        sink.has_last && gpu_queue_wait_ms >= sink.last_gpu_queue_wait_ms
        ? gpu_queue_wait_ms - sink.last_gpu_queue_wait_ms
        : 0;
    const double delta_seconds = delta_ms == 0 ? 0.0 : static_cast<double>(delta_ms) / 1000.0;
    const double branches_per_sec = delta_seconds == 0.0
        ? 0.0
        : static_cast<double>(delta_completed) / delta_seconds;
    const double nodes_per_sec = delta_seconds == 0.0
        ? 0.0
        : static_cast<double>(delta_nodes) / delta_seconds;
    const double gpu_nodes_per_sec = delta_seconds == 0.0
        ? 0.0
        : static_cast<double>(delta_gpu_nodes) / delta_seconds;
    const double survivor_percent = active_survivor_count == 0
        ? 0.0
        : (100.0 * static_cast<double>(completed_survivors) /
            static_cast<double>(active_survivor_count));
    const double gpu_node_percent = active_depth_nodes == 0
        ? 0.0
        : (100.0 * static_cast<double>(gpu_nodes) / static_cast<double>(active_depth_nodes));
    const double delta_gpu_node_percent = delta_nodes == 0
        ? 0.0
        : (100.0 * static_cast<double>(delta_gpu_nodes) / static_cast<double>(delta_nodes));

    std::ofstream out(sink.path, std::ios::binary | std::ios::app);
    if (!out) throw std::runtime_error("could not write verifier metrics: " + sink.path);
    out
        << "{\"verifier_metrics\":{\"version\":1"
        << ",\"timestamp\":\"" << current_time_iso() << "\""
        << ",\"event\":\"" << json_escape(event) << "\""
        << ",\"name\":\"" << json_escape(c.name) << "\""
        << ",\"line\":" << c.line_number
        << ",\"active_depth\":" << active_depth
        << ",\"active_prefix_depth\":" << active_prefix_depth
        << ",\"completed_survivors\":" << completed_survivors
        << ",\"active_survivor_count\":" << active_survivor_count
        << ",\"remaining_survivors\":"
        << (completed_survivors >= active_survivor_count ? 0 : active_survivor_count - completed_survivors)
        << ",\"max_active_survivors\":" << max_active_survivors
        << ",\"benchmark_partial\":"
        << (max_active_survivors > 0 && completed_survivors < active_survivor_count
            ? "true"
            : "false")
        << ",\"survivor_percent\":" << survivor_percent
        << ",\"active_depth_nodes\":" << active_depth_nodes
        << ",\"elapsed_ms\":" << elapsed_ms
        << ",\"delta_ms\":" << delta_ms
        << ",\"delta_survivors\":" << delta_completed
        << ",\"delta_nodes\":" << delta_nodes
        << ",\"branches_per_sec\":" << branches_per_sec
        << ",\"nodes_per_sec\":" << nodes_per_sec
        << ",\"avg_nodes_per_completed_survivor\":"
        << (completed_survivors == 0 ? 0.0 : static_cast<double>(active_depth_nodes) /
            static_cast<double>(completed_survivors))
        << ",\"gpu_nodes\":" << gpu_nodes
        << ",\"gpu_node_percent\":" << gpu_node_percent
        << ",\"gpu_child_evaluated\":" << gpu_child_evaluated
        << ",\"gpu_child_pruned\":" << gpu_child_pruned
        << ",\"gpu_child_prune_percent\":"
        << (gpu_child_evaluated == 0 ? 0.0 :
            (100.0 * static_cast<double>(gpu_child_pruned) /
                static_cast<double>(gpu_child_evaluated)))
        << ",\"gpu_batches\":" << gpu_batches
        << ",\"gpu_leaves\":" << gpu_leaves
        << ",\"gpu_split_nodes\":" << gpu_split_nodes
        << ",\"gpu_ms\":" << gpu_ms
        << ",\"gpu_queue_wait_ms\":" << gpu_queue_wait_ms
        << ",\"delta_gpu_nodes\":" << delta_gpu_nodes
        << ",\"delta_gpu_batches\":" << delta_gpu_batches
        << ",\"delta_gpu_leaves\":" << delta_gpu_leaves
        << ",\"delta_gpu_split_nodes\":" << delta_gpu_split_nodes
        << ",\"delta_gpu_ms\":" << delta_gpu_ms
        << ",\"delta_gpu_queue_wait_ms\":" << delta_gpu_queue_wait_ms
        << ",\"gpu_nodes_per_sec\":" << gpu_nodes_per_sec
        << ",\"delta_gpu_node_percent\":" << delta_gpu_node_percent
        << "}}\n";

    sink.has_last = true;
    sink.last_steady = now;
    sink.last_completed_survivors = completed_survivors;
    sink.last_active_depth_nodes = active_depth_nodes;
    sink.last_gpu_nodes = gpu_nodes;
    sink.last_gpu_batches = gpu_batches;
    sink.last_gpu_leaves = gpu_leaves;
    sink.last_gpu_split_nodes = gpu_split_nodes;
    sink.last_gpu_ms = gpu_ms;
    sink.last_gpu_queue_wait_ms = gpu_queue_wait_ms;
    } catch (const std::exception&) {
        // Metrics are diagnostic only; never let telemetry interrupt a proof run.
    }
}

struct GpuIdaBatchRunResult {
    CandidateGpuIdaResult result;
    size_t leaf_count = 0;
};

GpuIdaBatchRunResult run_gpu_ida_batch(
    std::vector<CandidateGpuIdaInput> batch,
    const CandidateGpuScorer& scorer,
    int suffix_depth) {

    GpuIdaBatchRunResult out;
    out.leaf_count = batch.size();
    out.result = scorer.search_ida_suffixes(batch, suffix_depth);
    return out;
}

class GpuIdaBatchQueue {
public:
    GpuIdaBatchQueue(
        const CandidateGpuScorer& scorer,
        int suffix_depth,
        GpuIdaDepthRun& run)
        : scorer_(scorer), suffix_depth_(suffix_depth), run_(run) {}

    bool submit(std::vector<CandidateGpuIdaInput>& batch) {
        if (batch.empty()) return false;
        if (collect()) return true;
        std::vector<CandidateGpuIdaInput> submitted;
        submitted.swap(batch);
        pending_ = std::async(
            std::launch::async,
            run_gpu_ida_batch,
            std::move(submitted),
            std::cref(scorer_),
            suffix_depth_);
        return false;
    }

    bool collect() {
        if (!pending_.valid()) return false;
        const auto wait_start = std::chrono::steady_clock::now();
        GpuIdaBatchRunResult batch_result = pending_.get();
        const auto wait_end = std::chrono::steady_clock::now();
        run_.queue_wait_ms += static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::milliseconds>(
                wait_end - wait_start).count());

        const CandidateGpuIdaResult& result = batch_result.result;
        run_.leaves += static_cast<uint64_t>(batch_result.leaf_count);
        run_.gpu_nodes += result.nodes;
        run_.gpu_child_evaluated += result.child_evaluated;
        run_.gpu_child_pruned += result.child_pruned;
        run_.gpu_ms += result.elapsed_ms;
        ++run_.batches;

        if (result.found) {
            run_.proof.found = true;
            run_.proof.solution = result.solution;
            run_.proof.depth = static_cast<int>(result.solution.size());
            return true;
        }
        if (!result.complete) {
            throw std::runtime_error("GPU IDA suffix search reported incomplete work");
        }
        return false;
    }

private:
    const CandidateGpuScorer& scorer_;
    int suffix_depth_ = 0;
    GpuIdaDepthRun& run_;
    std::future<GpuIdaBatchRunResult> pending_;
};

CandidateGpuIdaInput make_gpu_ida_input(
    const FtoState& state,
    uint64_t edge_rank,
    const std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs>& bridge_ranks,
    uint8_t bridge_rank_count,
    const std::vector<Move>& path,
    Move last,
    bool has_last,
    const IdaOptions& options) {

    if (path.size() > kCandidateGpuIdaMaxPrefixMoves) {
        throw std::runtime_error("GPU IDA split path exceeds fixed prefix storage");
    }

    CandidateGpuIdaInput input;
    input.state = state;
    input.edge_rank = edge_rank;
    input.center_bridge_ranks = bridge_ranks;
    input.center_bridge_rank_count = bridge_rank_count;
    input.vertex_raw_rank = rank_vertices_raw(state);
    input.center_ranks = rank_regular_centers(state);
    input.center_pair_ranks = rank_center_pair_projections(state);
    input.has_rank_data = true;
    input.prefix_length = static_cast<uint8_t>(path.size());
    input.last_move = last;
    input.has_last_move = has_last;
    input.commutation_pruning = options.commutation_pruning;
    for (size_t i = 0; i < path.size(); ++i) {
        input.prefix_moves[i] = static_cast<uint8_t>(move_index(path[i]));
    }
    return input;
}

bool generate_gpu_ida_leaves_rec(
    const FtoState& state,
    uint64_t edge_rank,
    const std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs>& bridge_ranks,
    uint8_t bridge_rank_count,
    int split_remaining,
    int total_remaining,
    Move last,
    bool has_last,
    std::vector<Move>& path,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    size_t batch_size,
    std::vector<CandidateGpuIdaInput>& batch,
    GpuIdaBatchQueue& gpu_queue,
    GpuIdaDepthRun& run,
    int known_heuristic = -1) {

    if (split_remaining == 0) {
        if (state.is_solved()) {
            ++run.split_nodes;
            run.proof.found = true;
            run.proof.solution = path;
            run.proof.depth = static_cast<int>(path.size());
            return true;
        }
        const int h = known_heuristic >= 0
            ? known_heuristic
            : admissible_heuristic_bounded(state, heuristics, total_remaining);
        if (h > total_remaining) {
            ++run.split_nodes;
            return false;
        }

        batch.push_back(make_gpu_ida_input(
            state,
            edge_rank,
            bridge_ranks,
            bridge_rank_count,
            path,
            last,
            has_last,
            options));
        if (batch.size() >= batch_size) {
            return gpu_queue.submit(batch);
        }
        return false;
    }

    ++run.split_nodes;
    if (state.is_solved()) {
        run.proof.found = true;
        run.proof.solution = path;
        run.proof.depth = static_cast<int>(path.size());
        return true;
    }
    const int h = known_heuristic >= 0
        ? known_heuristic
        : admissible_heuristic_bounded(state, heuristics, total_remaining);
    if (h > total_remaining) {
        return false;
    }

    std::array<SplitMoveCandidate, kNumMoves> ordered{};
    int candidate_count = 0;
    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        if (has_last) {
            const int face = move_face(move);
            const int last_face = move_face(last);
            if (face == last_face ||
                (options.commutation_pruning &&
                 move_faces_commute(face, last_face) &&
                 face < last_face)) {
                continue;
            }
        }

        FtoState child = state;
        apply_move(child, move);
        const uint64_t child_edge_rank = rank_edges_even_12(child.edge_perm);
        std::array<uint32_t, kCandidateGpuIdaMaxBridgePdbs> child_bridge_ranks = bridge_ranks;
        const size_t bridge_limit = std::min<size_t>(
            static_cast<size_t>(bridge_rank_count),
            center_bridge_pdbs.size());
        for (size_t bridge = 0; bridge < bridge_limit; ++bridge) {
            child_bridge_ranks[bridge] = static_cast<uint32_t>(
                center_bridge_moved_rank(
                    center_bridge_pdbs[bridge]->spec(),
                    bridge_ranks[bridge],
                    move));
        }

        int child_h = -1;
        if (options.move_ordering) {
            child_h = child.is_solved()
                ? 0
                : gpu_split_heuristic_bounded(
                    child,
                    heuristics,
                    child_edge_rank,
                    child_bridge_ranks,
                    bridge_rank_count,
                    center_bridge_pdbs,
                    total_remaining - 1);
            if (child_h > total_remaining - 1) {
                continue;
            }
        }
        ordered[candidate_count++] = SplitMoveCandidate{
            move,
            child_h,
            mi,
            child,
            child_edge_rank,
            child_bridge_ranks,
            bridge_rank_count};
    }

    if (options.move_ordering) {
        std::sort(ordered.begin(), ordered.begin() + candidate_count,
                  [](const SplitMoveCandidate& a, const SplitMoveCandidate& b) {
                      if (a.heuristic != b.heuristic) return a.heuristic < b.heuristic;
                      return a.order < b.order;
                  });
    }

    for (int i = 0; i < candidate_count; ++i) {
        const Move move = ordered[i].move;
        path.push_back(move);
        if (generate_gpu_ida_leaves_rec(
                ordered[i].state,
                ordered[i].edge_rank,
                ordered[i].bridge_ranks,
                ordered[i].bridge_rank_count,
                split_remaining - 1,
                total_remaining - 1,
                move,
                true,
                path,
                heuristics,
                options,
                center_bridge_pdbs,
                batch_size,
                batch,
                gpu_queue,
                run,
                options.move_ordering ? ordered[i].heuristic : -1)) {
            return true;
        }
        path.pop_back();
    }
    return false;
}

GpuIdaDepthRun ida_search_gpu_suffix_at_depth(
    const std::vector<const GpuPrefixNode*>& survivors,
    int total_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    const CandidateGpuScorer& scorer,
    int max_suffix_depth,
    size_t batch_size,
    uint64_t checkpoint_survivors,
    uint64_t max_active_survivors,
    uint64_t resume_survivor_count,
    uint64_t resume_depth_nodes,
    const std::function<void(uint64_t, uint64_t, const GpuIdaDepthRun&)>&
        checkpoint_complete_survivors) {

    GpuIdaDepthRun run;
    run.proof.max_depth_searched = total_depth;
    if (batch_size == 0) batch_size = 65536;

    std::vector<CandidateGpuIdaInput> batch;
    batch.reserve(batch_size);
    const int common_prefix_depth = survivors.empty()
        ? 0
        : static_cast<int>(survivors.front()->length);
    const int common_remaining = std::max(0, total_depth - common_prefix_depth);
    const int suffix_depth = std::min(max_suffix_depth, common_remaining);
    resume_survivor_count = std::min<uint64_t>(
        resume_survivor_count,
        static_cast<uint64_t>(survivors.size()));
    run.resumed_nodes = resume_survivor_count == 0 ? 0 : resume_depth_nodes;
    GpuIdaBatchQueue gpu_queue(scorer, suffix_depth, run);
    std::vector<Move> path;
    uint64_t survivor_index = 0;
    uint64_t completed_since_checkpoint = 0;
    const int common_split_remaining = common_remaining - suffix_depth;
    const uint64_t estimated_leaves_per_survivor =
        estimate_gpu_split_leaves_per_survivor(common_split_remaining);
    const uint64_t auto_checkpoint_interval =
        std::max<uint64_t>(1024, static_cast<uint64_t>(batch_size) /
            std::max<uint64_t>(1, estimated_leaves_per_survivor));
    const uint64_t checkpoint_survivor_interval =
        checkpoint_survivors == 0 ? auto_checkpoint_interval : checkpoint_survivors;
    const uint64_t survivor_limit = max_active_survivors == 0
        ? static_cast<uint64_t>(survivors.size())
        : std::min<uint64_t>(max_active_survivors, static_cast<uint64_t>(survivors.size()));
    for (const GpuPrefixNode* prefix : survivors) {
        if (survivor_index >= survivor_limit) break;
        if (survivor_index < resume_survivor_count) {
            ++survivor_index;
            continue;
        }

        const int prefix_depth = static_cast<int>(prefix->length);
        if (prefix_depth > total_depth) {
            ++survivor_index;
            continue;
        }

        const int remaining = total_depth - prefix_depth;
        if (std::min(max_suffix_depth, remaining) != suffix_depth) {
            throw std::runtime_error("GPU IDA queue cannot mix suffix depths");
        }
        const int split_remaining = remaining - suffix_depth;
        append_prefix_moves(*prefix, path);
        if (generate_gpu_ida_leaves_rec(
                prefix->state,
                prefix->edge_rank,
                prefix->bridge_ranks,
                prefix->bridge_rank_count,
                split_remaining,
                remaining,
                prefix->last_move,
                prefix->length > 0,
                path,
                heuristics,
                options,
                center_bridge_pdbs,
                batch_size,
                batch,
                gpu_queue,
                run,
                prefix->h)) {
            batch.clear();
            break;
        }

        ++survivor_index;
        ++completed_since_checkpoint;
        if (checkpoint_complete_survivors &&
            completed_since_checkpoint >= checkpoint_survivor_interval) {
            if (gpu_queue.submit(batch)) {
                batch.clear();
                break;
            }
            if (!run.proof.found) {
                gpu_queue.collect();
            }
            if (run.proof.found) break;
            checkpoint_complete_survivors(survivor_index, gpu_ida_run_nodes(run), run);
            completed_since_checkpoint = 0;
        }
    }

    if (!run.proof.found) {
        if (gpu_queue.submit(batch)) {
            batch.clear();
        }
    }
    if (!run.proof.found) {
        gpu_queue.collect();
    }
    if (!run.proof.found && checkpoint_complete_survivors) {
        checkpoint_complete_survivors(survivor_index, gpu_ida_run_nodes(run), run);
    }

    run.partial = !run.proof.found && survivor_index < static_cast<uint64_t>(survivors.size());
    if (run.partial) {
        run.proof.max_depth_searched = total_depth - 1;
    }
    run.proof.nodes = gpu_ida_run_nodes(run);
    if (!run.partial) {
        run.proof.nodes_by_depth.push_back(run.proof.nodes);
    }
    return run;
}

IdaProof ida_search_gpu_prefix_filtered(
    const FtoState& start,
    int start_depth,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const std::vector<GpuPrefixNode>& prefixes,
    int prefix_depth,
    const CandidateGpuScorer* gpu_ida_scorer,
    const std::vector<const CenterBridgePdb*>& gpu_bridge_pdbs,
    bool gpu_ida_enabled,
    int gpu_ida_depth,
    size_t gpu_ida_batch,
    uint64_t checkpoint_survivor_interval,
    uint64_t max_active_survivors,
    GpuPrefixProofStats& stats,
    const std::vector<uint64_t>& resumed_nodes_by_depth,
    int resume_active_depth,
    uint64_t resume_completed_survivors,
    uint64_t resume_active_survivor_count,
    uint64_t resume_active_depth_nodes,
    uint64_t resume_survivor_checksum,
    const std::function<void(int, const std::vector<uint64_t>&)>& checkpoint_complete_depth,
    const std::function<void(int, uint64_t, uint64_t, uint64_t, uint64_t, const std::vector<uint64_t>&, const GpuIdaDepthRun*)>&
        checkpoint_active_depth) {

    IdaProof proof;
    proof.nodes_by_depth = resumed_nodes_by_depth;
    uint64_t total_nodes = 0;
    for (const uint64_t nodes : resumed_nodes_by_depth) {
        total_nodes += nodes;
    }
    std::vector<const GpuPrefixNode*> survivors;
    survivors.reserve(prefixes.size());

    for (int depth = start_depth; depth <= max_depth; ++depth) {
        proof.max_depth_searched = depth;

        if (depth < prefix_depth) {
            const IdaProof depth_proof =
                ida_search_depth_range(start, depth, depth, heuristics, options);
            const uint64_t depth_nodes = depth_proof.nodes_by_depth.empty()
                ? depth_proof.nodes
                : depth_proof.nodes_by_depth.back();
            total_nodes += depth_nodes;
            proof.nodes_by_depth.push_back(depth_nodes);
            if (depth_proof.found) {
                proof.found = true;
                proof.solution = depth_proof.solution;
                proof.depth = depth_proof.depth;
                proof.nodes = total_nodes;
                return proof;
            }
            if (checkpoint_complete_depth) {
                checkpoint_complete_depth(depth, proof.nodes_by_depth);
            }
            continue;
        }

        survivors.clear();
        const int remaining_after_prefix = depth - prefix_depth;
        uint64_t pruned = 0;
        for (const GpuPrefixNode& prefix : prefixes) {
            if (prefix.h > remaining_after_prefix) {
                ++pruned;
                continue;
            }
            survivors.push_back(&prefix);
        }

        stats.depths.push_back(GpuPrefixDepthStats{
            depth,
            static_cast<uint64_t>(survivors.size()),
            pruned,
        });

        if (survivors.empty()) {
            proof.nodes_by_depth.push_back(0);
            if (checkpoint_complete_depth) {
                checkpoint_complete_depth(depth, proof.nodes_by_depth);
            }
            continue;
        }

        IdaProof depth_proof;
        bool used_gpu_ida = false;
        bool gpu_ida_fallback = false;
        GpuIdaDepthRun gpu_run;
        if (gpu_ida_enabled && gpu_ida_scorer != nullptr) {
            try {
                const uint64_t checksum = survivor_checksum(survivors);
                const bool resume_this_depth = resume_active_depth == depth &&
                    resume_active_survivor_count == survivors.size() &&
                    resume_survivor_checksum == checksum;
                const uint64_t skip_survivors = resume_this_depth ? resume_completed_survivors : 0;
                const uint64_t skip_nodes = resume_this_depth ? resume_active_depth_nodes : 0;
                const auto checkpoint_survivor_progress =
                    [&](uint64_t completed_survivors,
                        uint64_t active_depth_nodes,
                        const GpuIdaDepthRun& active_run) {
                        if (!checkpoint_active_depth) return;
                        checkpoint_active_depth(
                            depth,
                            completed_survivors,
                            static_cast<uint64_t>(survivors.size()),
                            active_depth_nodes,
                            checksum,
                            proof.nodes_by_depth,
                            &active_run);
                    };
                gpu_run = ida_search_gpu_suffix_at_depth(
                    survivors,
                    depth,
                    heuristics,
                    options,
                    gpu_bridge_pdbs,
                    *gpu_ida_scorer,
                    gpu_ida_depth,
                    gpu_ida_batch,
                    checkpoint_survivor_interval,
                    max_active_survivors,
                    skip_survivors,
                    skip_nodes,
                    checkpoint_survivor_progress);
                depth_proof = gpu_run.proof;
                used_gpu_ida = true;
            } catch (const std::exception&) {
                if (max_active_survivors > 0) {
                    throw;
                }
                gpu_ida_fallback = true;
                ++stats.gpu_ida_fallback_depths;
                depth_proof = ida_search_prefixes_at_depth(
                    to_ida_prefixes(survivors),
                    depth,
                    heuristics,
                    options);
            }
        } else {
            depth_proof = ida_search_prefixes_at_depth(
                to_ida_prefixes(survivors),
                depth,
                heuristics,
                options);
        }
        if (used_gpu_ida || gpu_ida_fallback) {
            stats.gpu_ida_depths.push_back(GpuIdaDepthStats{
                depth,
                gpu_run.leaves,
                gpu_run.split_nodes,
                gpu_run.gpu_nodes,
                gpu_run.gpu_child_evaluated,
                gpu_run.gpu_child_pruned,
                gpu_run.gpu_ms,
                gpu_run.batches,
                gpu_run.queue_wait_ms,
                gpu_ida_fallback,
            });
            stats.gpu_ida_leaves += gpu_run.leaves;
            stats.gpu_ida_split_nodes += gpu_run.split_nodes;
            stats.gpu_ida_nodes += gpu_run.gpu_nodes;
            stats.gpu_ida_child_evaluated += gpu_run.gpu_child_evaluated;
            stats.gpu_ida_child_pruned += gpu_run.gpu_child_pruned;
            stats.gpu_ida_ms += gpu_run.gpu_ms;
            stats.gpu_ida_batches += gpu_run.batches;
            stats.gpu_ida_queue_wait_ms += gpu_run.queue_wait_ms;
        }
        total_nodes += depth_proof.nodes;
        if (gpu_run.partial) {
            stats.bounded_partial = true;
            stats.bounded_partial_active_depth = depth;
            stats.bounded_completed_survivors =
                std::min<uint64_t>(
                    max_active_survivors,
                    static_cast<uint64_t>(survivors.size()));
            stats.bounded_active_survivor_count = static_cast<uint64_t>(survivors.size());
            proof.max_depth_searched = depth - 1;
            proof.nodes = total_nodes;
            return proof;
        }
        proof.nodes_by_depth.push_back(depth_proof.nodes);
        if (depth_proof.found) {
            proof.found = true;
            proof.solution = depth_proof.solution;
            proof.depth = depth_proof.depth;
            proof.nodes = total_nodes;
            return proof;
        }
        if (checkpoint_complete_depth) {
            checkpoint_complete_depth(depth, proof.nodes_by_depth);
        }
    }

    proof.nodes = total_nodes;
    return proof;
}

IdaProof ida_search_depth_range_checkpointed(
    const FtoState& start,
    int start_depth,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const std::vector<uint64_t>& resumed_nodes_by_depth,
    const std::function<void(int, const std::vector<uint64_t>&)>& checkpoint_complete_depth) {

    IdaProof proof;
    proof.nodes_by_depth = resumed_nodes_by_depth;
    uint64_t total_nodes = 0;
    for (const uint64_t nodes : resumed_nodes_by_depth) {
        total_nodes += nodes;
    }

    for (int depth = start_depth; depth <= max_depth; ++depth) {
        proof.max_depth_searched = depth;
        const IdaProof depth_proof =
            ida_search_depth_range(start, depth, depth, heuristics, options);
        const uint64_t depth_nodes = depth_proof.nodes_by_depth.empty()
            ? depth_proof.nodes
            : depth_proof.nodes_by_depth.back();
        total_nodes += depth_nodes;
        proof.nodes_by_depth.push_back(depth_nodes);
        if (depth_proof.found) {
            proof.found = true;
            proof.solution = depth_proof.solution;
            proof.depth = depth_proof.depth;
            proof.nodes = total_nodes;
            return proof;
        }
        if (checkpoint_complete_depth) {
            checkpoint_complete_depth(depth, proof.nodes_by_depth);
        }
    }

    proof.nodes = total_nodes;
    return proof;
}

void print_case_text(
    std::ostream& out,
    const VerificationCase& c,
    const IdaProof& proof,
    const StateSignature& sig,
    int initial_h,
    long long time_ms,
    bool ok,
    bool partial,
    const GpuPrefixProofStats* gpu_stats) {

    out
        << "case name=" << text_quote(c.name)
        << " goal_mode=fixed search_start_depth=" << c.search_start_depth
        << " resumed=" << (c.resumed ? "yes" : "no")
        << " status=" << (partial ? "partial" : (ok ? "ok" : "failed"))
        << " line=" << c.line_number
        << " max_depth=" << c.max_depth
        << " initial_h=" << initial_h
        << " found=" << (proof.found ? "yes" : "no")
        << " nodes=" << proof.nodes
        << " time_ms=" << time_ms
        << " edge_rank=" << sig.edge_rank
        << " vertex_raw_rank=" << sig.vertex_raw_rank
        << " center_ranks=" << sig.center_ranks[0] << "," << sig.center_ranks[1];

    if (c.expect_depth.has_value()) {
        out << " expect_depth=" << *c.expect_depth;
    }
    if (c.expect_no_solution_through.has_value()) {
        out << " expect_no_solution_through=" << *c.expect_no_solution_through;
    }
    if (partial) {
        out
            << " partial=yes"
            << " benchmark_partial=yes";
    } else if (proof.found) {
        out
            << " depth=" << proof.depth
            << " solution=" << text_quote(format_alg(proof.solution));
    } else {
        out << (c.search_start_depth ? " conditional_no_solution_through=" : " proved_no_solution_through=")
            << proof.max_depth_searched;
    }

    out
        << " nodes_by_depth=" << text_quote(nodes_by_depth_csv(proof.nodes_by_depth))
        << " scramble=" << text_quote(c.scramble);
    if (gpu_stats != nullptr && gpu_stats->enabled) {
        const double gpu_node_percent = proof.nodes == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_nodes) /
               static_cast<double>(proof.nodes));
        const double gpu_split_percent = proof.nodes == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_split_nodes) /
               static_cast<double>(proof.nodes));
        const double gpu_child_prune_percent = gpu_stats->gpu_ida_child_evaluated == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_child_pruned) /
               static_cast<double>(gpu_stats->gpu_ida_child_evaluated));
        out
            << " gpu_prefix_depth=" << gpu_stats->prefix_depth
            << " gpu_prefixes=" << gpu_stats->prefixes
            << " gpu_prefix_score_batch=" << gpu_stats->score_batch
            << " gpu_prefix_score_ms=" << gpu_stats->gpu_score_ms
            << " gpu_prefix_depth_stats="
            << text_quote(gpu_prefix_depth_stats_csv(gpu_stats->depths))
            << " gpu_ida_enabled=" << (gpu_stats->gpu_ida_enabled ? "yes" : "no")
            << " gpu_ida_depth=" << gpu_stats->gpu_ida_depth
            << " gpu_ida_batch=" << gpu_stats->gpu_ida_batch
            << " gpu_ida_leaves=" << gpu_stats->gpu_ida_leaves
            << " gpu_ida_split_nodes=" << gpu_stats->gpu_ida_split_nodes
            << " gpu_ida_nodes=" << gpu_stats->gpu_ida_nodes
            << " gpu_ida_node_percent=" << gpu_node_percent
            << " gpu_ida_split_node_percent=" << gpu_split_percent
            << " gpu_heuristic_stack=" << text_quote(gpu_stats->gpu_heuristic_stack)
            << " gpu_full_projection_enabled="
            << (gpu_stats->gpu_full_projection_enabled ? "yes" : "no")
            << " gpu_child_pruning_enabled="
            << (gpu_stats->gpu_child_pruning_enabled ? "yes" : "no")
            << " gpu_child_prune_max_remaining="
            << gpu_stats->gpu_child_prune_max_remaining
            << " max_active_survivors=" << gpu_stats->max_active_survivors
            << " benchmark_partial="
            << (gpu_stats->bounded_partial ? "yes" : "no")
            << " partial_active_depth=" << gpu_stats->bounded_partial_active_depth
            << " partial_completed_survivors="
            << gpu_stats->bounded_completed_survivors
            << " partial_active_survivor_count="
            << gpu_stats->bounded_active_survivor_count
            << " gpu_child_evaluated=" << gpu_stats->gpu_ida_child_evaluated
            << " gpu_child_pruned=" << gpu_stats->gpu_ida_child_pruned
            << " gpu_child_prune_percent=" << gpu_child_prune_percent
            << " gpu_ida_ms=" << gpu_stats->gpu_ida_ms
            << " gpu_ida_batches=" << gpu_stats->gpu_ida_batches
            << " gpu_ida_queue_wait_ms=" << gpu_stats->gpu_ida_queue_wait_ms
            << " gpu_ida_fallback_depths=" << gpu_stats->gpu_ida_fallback_depths
            << " gpu_ida_depth_stats="
            << text_quote(gpu_ida_depth_stats_csv(gpu_stats->gpu_ida_depths));
    }
    out << "\n";
}

void print_case_jsonl(
    std::ostream& out,
    const VerificationCase& c,
    const IdaProof& proof,
    const StateSignature& sig,
    int initial_h,
    long long time_ms,
    bool ok,
    bool partial,
    const GpuPrefixProofStats* gpu_stats) {

    out
        << "{\"name\":\"" << json_escape(c.name) << "\""
        << ",\"goal_mode\":\"fixed\",\"search_start_depth\":" << c.search_start_depth
        << ",\"resumed\":" << (c.resumed ? "true" : "false")
        << ",\"status\":\"" << (partial ? "partial" : (ok ? "ok" : "failed")) << "\""
        << ",\"line\":" << c.line_number
        << ",\"scramble\":\"" << json_escape(c.scramble) << "\""
        << ",\"max_depth\":" << c.max_depth
        << ",\"initial_h\":" << initial_h
        << ",\"found\":" << (proof.found ? "true" : "false")
        << ",\"nodes\":" << proof.nodes
        << ",\"time_ms\":" << time_ms
        << ",\"edge_rank\":" << sig.edge_rank
        << ",\"vertex_raw_rank\":" << sig.vertex_raw_rank
        << ",\"center_ranks\":[" << sig.center_ranks[0] << "," << sig.center_ranks[1] << "]";

    if (c.expect_depth.has_value()) {
        out << ",\"expect_depth\":" << *c.expect_depth;
    }
    if (c.expect_no_solution_through.has_value()) {
        out << ",\"expect_no_solution_through\":" << *c.expect_no_solution_through;
    }
    if (partial) {
        out
            << ",\"partial\":true"
            << ",\"benchmark_partial\":true";
    } else if (proof.found) {
        out
            << ",\"depth\":" << proof.depth
            << ",\"solution\":\"" << json_escape(format_alg(proof.solution)) << "\"";
    } else {
        out << (c.search_start_depth ? ",\"conditional_no_solution_through\":" : ",\"proved_no_solution_through\":")
            << proof.max_depth_searched;
    }
    out << ",\"nodes_by_depth\":[";
    for (size_t i = 0; i < proof.nodes_by_depth.size(); ++i) {
        if (i != 0) out << ",";
        out << proof.nodes_by_depth[i];
    }
    out << "]";
    if (gpu_stats != nullptr && gpu_stats->enabled) {
        const double gpu_node_percent = proof.nodes == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_nodes) /
               static_cast<double>(proof.nodes));
        const double gpu_split_percent = proof.nodes == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_split_nodes) /
               static_cast<double>(proof.nodes));
        const double gpu_child_prune_percent = gpu_stats->gpu_ida_child_evaluated == 0
            ? 0.0
            : (100.0 * static_cast<double>(gpu_stats->gpu_ida_child_pruned) /
               static_cast<double>(gpu_stats->gpu_ida_child_evaluated));
        out
            << ",\"gpu_prefix_depth\":" << gpu_stats->prefix_depth
            << ",\"gpu_prefixes\":" << gpu_stats->prefixes
            << ",\"gpu_prefix_score_batch\":" << gpu_stats->score_batch
            << ",\"gpu_prefix_score_ms\":" << gpu_stats->gpu_score_ms
            << ",\"gpu_prefix_depth_stats\":[";
        for (size_t i = 0; i < gpu_stats->depths.size(); ++i) {
            if (i != 0) out << ",";
            const GpuPrefixDepthStats& depth = gpu_stats->depths[i];
            out
                << "{\"depth\":" << depth.depth
                << ",\"survivors\":" << depth.survivors
                << ",\"pruned\":" << depth.pruned
                << "}";
        }
        out
            << "]"
            << ",\"gpu_ida_enabled\":" << (gpu_stats->gpu_ida_enabled ? "true" : "false")
            << ",\"gpu_ida_depth\":" << gpu_stats->gpu_ida_depth
            << ",\"gpu_ida_batch\":" << gpu_stats->gpu_ida_batch
            << ",\"gpu_ida_leaves\":" << gpu_stats->gpu_ida_leaves
            << ",\"gpu_ida_split_nodes\":" << gpu_stats->gpu_ida_split_nodes
            << ",\"gpu_ida_nodes\":" << gpu_stats->gpu_ida_nodes
            << ",\"gpu_ida_node_percent\":" << gpu_node_percent
            << ",\"gpu_ida_split_node_percent\":" << gpu_split_percent
            << ",\"gpu_heuristic_stack\":\"" << json_escape(gpu_stats->gpu_heuristic_stack) << "\""
            << ",\"gpu_full_projection_enabled\":"
            << (gpu_stats->gpu_full_projection_enabled ? "true" : "false")
            << ",\"gpu_child_pruning_enabled\":"
            << (gpu_stats->gpu_child_pruning_enabled ? "true" : "false")
            << ",\"gpu_child_prune_max_remaining\":"
            << gpu_stats->gpu_child_prune_max_remaining
            << ",\"max_active_survivors\":" << gpu_stats->max_active_survivors
            << ",\"bounded_benchmark_partial\":"
            << (gpu_stats->bounded_partial ? "true" : "false")
            << ",\"partial_active_depth\":" << gpu_stats->bounded_partial_active_depth
            << ",\"partial_completed_survivors\":"
            << gpu_stats->bounded_completed_survivors
            << ",\"partial_active_survivor_count\":"
            << gpu_stats->bounded_active_survivor_count
            << ",\"gpu_child_evaluated\":" << gpu_stats->gpu_ida_child_evaluated
            << ",\"gpu_child_pruned\":" << gpu_stats->gpu_ida_child_pruned
            << ",\"gpu_child_prune_percent\":" << gpu_child_prune_percent
            << ",\"gpu_ida_ms\":" << gpu_stats->gpu_ida_ms
            << ",\"gpu_ida_batches\":" << gpu_stats->gpu_ida_batches
            << ",\"gpu_ida_queue_wait_ms\":" << gpu_stats->gpu_ida_queue_wait_ms
            << ",\"gpu_ida_fallback_depths\":" << gpu_stats->gpu_ida_fallback_depths
            << ",\"gpu_ida_depth_stats\":[";
        for (size_t i = 0; i < gpu_stats->gpu_ida_depths.size(); ++i) {
            if (i != 0) out << ",";
            const GpuIdaDepthStats& depth = gpu_stats->gpu_ida_depths[i];
            out
                << "{\"depth\":" << depth.depth
                << ",\"leaves\":" << depth.leaves
                << ",\"split_nodes\":" << depth.split_nodes
                << ",\"gpu_nodes\":" << depth.gpu_nodes
                << ",\"gpu_child_evaluated\":" << depth.gpu_child_evaluated
                << ",\"gpu_child_pruned\":" << depth.gpu_child_pruned
                << ",\"gpu_ms\":" << depth.gpu_ms
                << ",\"batches\":" << depth.batches
                << ",\"queue_wait_ms\":" << depth.queue_wait_ms
                << ",\"fallback\":" << (depth.fallback ? "true" : "false")
                << "}";
        }
        out << "]";
    }
    out << "}\n";
}

std::string command_line(int argc, char** argv) {
    std::ostringstream out;
    for (int i = 0; i < argc; ++i) {
        if (i != 0) out << ' ';
        out << argv[i];
    }
    return out.str();
}

std::string default_edge_pdb_path() {
    return "data\\edge_full_3050.pdb";
}

std::vector<std::string> default_center_bridge_pdb_paths() {
    return {
        "data\\bridges\\center_bridge_o0_m1_c0.pdb",
        "data\\bridges\\center_bridge_o0_m1_c1.pdb",
        "data\\bridges\\center_bridge_o0_m1_c2.pdb",
        "data\\bridges\\center_bridge_o0_m1_c3.pdb",
        "data\\bridges\\center_bridge_o1_m0_c0.pdb",
        "data\\bridges\\center_bridge_o1_m0_c1.pdb",
        "data\\bridges\\center_bridge_o1_m0_c2.pdb",
        "data\\bridges\\center_bridge_o1_m0_c3.pdb",
    };
}

bool all_files_exist(const std::vector<std::string>& paths) {
    for (const std::string& path : paths) {
        if (!std::filesystem::exists(path)) return false;
    }
    return true;
}

std::string gpu_heuristic_stack_name(
    const CandidateGpuProjectionConfig& config,
    bool has_edge,
    size_t bridge_count) {

    std::vector<std::string> parts;
    if (has_edge) parts.push_back("edge");
    if (config.vertex_pdb) parts.push_back("vertex");
    if (config.center_pdb) parts.push_back("center");
    if (config.center_pair_pdb) parts.push_back("center_pair");
    if (bridge_count > 0) parts.push_back("bridge");
    std::ostringstream out;
    for (size_t i = 0; i < parts.size(); ++i) {
        if (i != 0) out << ",";
        out << parts[i];
    }
    return out.str();
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (argc < 2 || has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const std::string cases_path = arg_value(argc, argv, "--cases");
        if (cases_path.empty()) throw std::runtime_error("missing required --cases path");
        const std::string proof_out_path = arg_value(argc, argv, "--proof-out");
        const std::string checkpoint_path =
            arg_value(argc, argv, "--checkpoint-out",
                proof_out_path.empty() ? "" : proof_out_path + ".checkpoint.jsonl");
        const std::string metrics_path =
            arg_value(argc, argv, "--metrics-out",
                proof_out_path.empty() ? "" : proof_out_path + ".metrics.jsonl");
        const std::string branch_ledger_path =
            arg_value(argc, argv, "--branch-ledger-out",
                proof_out_path.empty() ? "" : proof_out_path + ".branches.jsonl");
        const bool no_resume_checkpoint = has_arg(argc, argv, "--no-resume-checkpoint");
        const int gpu_prefix_depth = int_arg(argc, argv, "--gpu-prefix-depth", 0);
        const int gpu_prefix_batch_arg = int_arg(argc, argv, "--gpu-prefix-batch", 262144);
        const bool gpu_recursive_ida = has_arg(argc, argv, "--gpu-recursive-ida");
        const int gpu_recursive_depth = int_arg(argc, argv, "--gpu-recursive-depth", 12);
        const int gpu_recursive_batch_arg = int_arg(argc, argv, "--gpu-recursive-batch", 262144);
        const bool gpu_legacy_heuristic = has_arg(argc, argv, "--gpu-legacy-heuristic");
        const bool no_gpu_child_pruning = has_arg(argc, argv, "--no-gpu-child-pruning");
        const int gpu_child_prune_max_remaining =
            int_arg(argc, argv, "--gpu-child-prune-max-remaining", -1);
        const uint64_t checkpoint_survivors_arg =
            uint64_arg(argc, argv, "--checkpoint-survivors", 0);
        const uint64_t max_active_survivors_arg =
            uint64_arg(argc, argv, "--max-active-survivors", 0);
        const int start_depth = int_arg(argc, argv, "--start-depth", 0);
        const int assumed_no_solution_through =
            int_arg(argc, argv, "--assume-no-solution-through", -1);
        const int case_batch_count = int_arg(argc, argv, "--case-batch-count", 1);
        const int case_batch_index = int_arg(argc, argv, "--case-batch-index", 0);
        if (gpu_prefix_depth < 0 || gpu_prefix_depth > 6) {
            throw std::runtime_error("--gpu-prefix-depth must be between 0 and 6");
        }
        if (start_depth < 0) {
            throw std::runtime_error("--start-depth must be nonnegative");
        }
        if (start_depth > 0 && assumed_no_solution_through < start_depth - 1) {
            throw std::runtime_error(
                "--start-depth N requires --assume-no-solution-through at least N-1");
        }
        if (case_batch_count < 1) {
            throw std::runtime_error("--case-batch-count must be >= 1");
        }
        if (case_batch_index < 0 || case_batch_index >= case_batch_count) {
            throw std::runtime_error(
                "--case-batch-index must satisfy 0 <= index < case-batch-count");
        }
        if (gpu_prefix_batch_arg <= 0) {
            throw std::runtime_error("--gpu-prefix-batch must be positive");
        }
        if (gpu_recursive_ida && gpu_prefix_depth <= 0) {
            throw std::runtime_error("--gpu-recursive-ida requires --gpu-prefix-depth N");
        }
        if (gpu_recursive_depth < 1 || gpu_recursive_depth > kCandidateGpuIdaMaxSuffixDepth) {
            throw std::runtime_error("--gpu-recursive-depth must be between 1 and 14");
        }
        if (gpu_recursive_batch_arg <= 0) {
            throw std::runtime_error("--gpu-recursive-batch must be positive");
        }
        if (gpu_child_prune_max_remaining < -1 ||
            gpu_child_prune_max_remaining > kCandidateGpuIdaMaxSuffixDepth) {
            throw std::runtime_error(
                "--gpu-child-prune-max-remaining must be -1 or between 0 and 14");
        }
        if (max_active_survivors_arg > 0 &&
            (!gpu_recursive_ida || gpu_prefix_depth <= 0)) {
            throw std::runtime_error(
                "--max-active-survivors requires --gpu-prefix-depth N and --gpu-recursive-ida");
        }
        HeuristicSet heuristics;
        heuristics.vertex_pdb = !has_arg(argc, argv, "--no-vertex-pdb");
        heuristics.center_pdb = !has_arg(argc, argv, "--no-center-pdb");
        heuristics.center_pair_pdb = !has_arg(argc, argv, "--no-center-pair-pdb");

        IdaOptions options;
        options.move_ordering = !has_arg(argc, argv, "--no-move-ordering");
        options.commutation_pruning = !has_arg(argc, argv, "--no-commutation-pruning");

        const bool jsonl = has_arg(argc, argv, "--jsonl");
        const bool use_default_pdbs = !has_arg(argc, argv, "--no-default-pdbs");
        std::unique_ptr<EdgePdb> loaded;
        std::string pdb_path = arg_value(argc, argv, "--edge-pdb");
        bool edge_pdb_from_default = false;
        if (pdb_path.empty() && use_default_pdbs) {
            const std::string default_path = default_edge_pdb_path();
            if (std::filesystem::exists(default_path)) {
                pdb_path = default_path;
                edge_pdb_from_default = true;
            }
        }
        uint64_t pdb_checksum = 0;
        if (!pdb_path.empty()) {
            loaded = std::make_unique<EdgePdb>(edge_pdb_load_auto(pdb_path));
            heuristics.edge_pdb = loaded.get();
            pdb_checksum = edge_pdb_checksum64(*loaded);
        }
        std::vector<std::unique_ptr<CenterBridgePdb>> center_bridges;
        std::vector<std::string> center_bridge_paths = arg_values(argc, argv, "--center-bridge-pdb");
        bool center_bridge_pdbs_from_default = false;
        if (center_bridge_paths.empty() && use_default_pdbs) {
            std::vector<std::string> default_paths = default_center_bridge_pdb_paths();
            if (all_files_exist(default_paths)) {
                center_bridge_paths = std::move(default_paths);
                center_bridge_pdbs_from_default = true;
            }
        }
        std::vector<uint64_t> center_bridge_checksums;
        center_bridges.reserve(center_bridge_paths.size());
        center_bridge_checksums.reserve(center_bridge_paths.size());
        for (const std::string& path : center_bridge_paths) {
            center_bridges.push_back(std::make_unique<CenterBridgePdb>(
                center_bridge_pdb_load_auto(path)));
            center_bridge_checksums.push_back(center_bridge_pdb_checksum64(*center_bridges.back()));
            heuristics.center_bridge_pdbs.push_back(center_bridges.back().get());
        }
        CenterBridgePdb* center_bridge = center_bridges.empty() ? nullptr : center_bridges.front().get();
        const std::string center_bridge_path = center_bridge_paths.empty() ? "" : center_bridge_paths.front();
        const uint64_t center_bridge_checksum =
            center_bridge_checksums.empty() ? 0 : center_bridge_checksums.front();
        if (center_bridge != nullptr) {
            heuristics.center_bridge_pdb = center_bridge;
        }

        CandidateGpuProjectionConfig gpu_projection_config;
        if (!gpu_legacy_heuristic) {
            gpu_projection_config.vertex_pdb = heuristics.vertex_pdb;
            gpu_projection_config.center_pdb = heuristics.center_pdb;
            gpu_projection_config.center_pair_pdb = heuristics.center_pair_pdb;
            gpu_projection_config.child_pruning = !no_gpu_child_pruning;
            gpu_projection_config.child_prune_max_remaining = gpu_child_prune_max_remaining;
        }
        const std::string gpu_heuristic_stack = gpu_heuristic_stack_name(
            gpu_projection_config,
            heuristics.edge_pdb != nullptr,
            center_bridge_paths.size());
        const bool gpu_full_projection_enabled =
            gpu_projection_config.vertex_pdb ||
            gpu_projection_config.center_pdb ||
            gpu_projection_config.center_pair_pdb;

        std::unique_ptr<CandidateGpuScorer> gpu_prefix_scorer;
        std::vector<const CenterBridgePdb*> gpu_bridge_pdbs;
        if (gpu_prefix_depth > 0) {
            if (heuristics.edge_pdb == nullptr) {
                throw std::runtime_error("--gpu-prefix-depth requires --edge-pdb");
            }
            for (const auto& pdb : center_bridges) {
                gpu_bridge_pdbs.push_back(pdb.get());
            }
            gpu_prefix_scorer = std::make_unique<CandidateGpuScorer>(
                loaded.get(),
                gpu_bridge_pdbs,
                gpu_projection_config);
            if (!gpu_prefix_scorer->available()) {
                throw std::runtime_error("CUDA scorer is not available for --gpu-prefix-depth");
            }
        }

        const std::vector<VerificationCase> all_cases = load_cases(cases_path);
        const std::vector<VerificationCase> cases =
            filter_cases_for_batch(all_cases, case_batch_count, case_batch_index);
        if (cases.empty()) throw std::runtime_error("selected case batch is empty");
        std::cerr
            << "verifier_start timestamp=" << current_time_iso()
            << " cases=" << text_quote(cases_path)
            << " case_count=" << cases.size()
            << " all_case_count=" << all_cases.size()
            << " case_batch_count=" << case_batch_count
            << " case_batch_index=" << case_batch_index
            << " proof_out=" << text_quote(proof_out_path)
            << "\n"
            << "verifier_outputs checkpoint=" << text_quote(checkpoint_path)
            << " metrics=" << text_quote(metrics_path)
            << " branch_ledger=" << text_quote(branch_ledger_path)
            << " resume_checkpoint=" << (!no_resume_checkpoint ? "on" : "off")
            << "\n"
            << "verifier_pdbs edge="
            << (heuristics.edge_pdb != nullptr ? text_quote(pdb_path) : "none")
            << " edge_source="
            << (edge_pdb_from_default ? "default" : (!pdb_path.empty() ? "explicit" : "none"))
            << " center_bridge_count=" << center_bridge_paths.size()
            << " center_bridge_source="
            << (center_bridge_pdbs_from_default
                ? "default"
                : (!center_bridge_paths.empty() ? "explicit" : "none"))
            << "\n"
            << "verifier_gpu prefix_depth=" << gpu_prefix_depth
            << " prefix_batch=" << gpu_prefix_batch_arg
            << " recursive_ida=" << (gpu_recursive_ida ? "on" : "off")
            << " recursive_depth=" << gpu_recursive_depth
            << " recursive_batch=" << gpu_recursive_batch_arg
            << " legacy_heuristic=" << (gpu_legacy_heuristic ? "on" : "off")
            << " heuristic_stack=" << text_quote(gpu_heuristic_stack)
            << " full_projection=" << (gpu_full_projection_enabled ? "on" : "off")
            << " child_pruning=" << (gpu_projection_config.child_pruning ? "on" : "off")
            << " child_prune_max_remaining="
            << (gpu_projection_config.child_prune_max_remaining < 0
                ? "all"
                : std::to_string(gpu_projection_config.child_prune_max_remaining))
            << " checkpoint_survivors="
            << (checkpoint_survivors_arg == 0 ? "auto" : std::to_string(checkpoint_survivors_arg))
            << " max_active_survivors="
            << (max_active_survivors_arg == 0 ? "off" : std::to_string(max_active_survivors_arg))
            << std::endl;
        std::ostringstream report;
        if (jsonl) {
            report
                << "{\"proof_report\":{\"version\":1"
                << ",\"cases_path\":\"" << json_escape(cases_path) << "\""
                << ",\"command\":\"" << json_escape(command_line(argc, argv)) << "\""
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"center_pair_pdb\":" << (heuristics.center_pair_pdb ? "true" : "false")
                << ",\"center_bridge_pdb\":" << (heuristics.center_bridge_pdb != nullptr ? "true" : "false")
                << ",\"center_bridge_pdb_count\":" << center_bridge_paths.size()
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false")
                << ",\"default_pdbs\":" << (use_default_pdbs ? "true" : "false")
                << ",\"edge_pdb_from_default\":" << (edge_pdb_from_default ? "true" : "false")
                << ",\"center_bridge_pdbs_from_default\":"
                << (center_bridge_pdbs_from_default ? "true" : "false")
                << ",\"gpu_prefix_depth\":" << gpu_prefix_depth
                << ",\"gpu_prefix_batch\":" << gpu_prefix_batch_arg
                << ",\"gpu_prefix_enabled\":" << (gpu_prefix_depth > 0 ? "true" : "false")
                << ",\"gpu_recursive_ida\":" << (gpu_recursive_ida ? "true" : "false")
                << ",\"gpu_recursive_depth\":" << gpu_recursive_depth
                << ",\"gpu_recursive_batch\":" << gpu_recursive_batch_arg
                << ",\"gpu_legacy_heuristic\":" << (gpu_legacy_heuristic ? "true" : "false")
                << ",\"gpu_heuristic_stack\":\"" << json_escape(gpu_heuristic_stack) << "\""
                << ",\"gpu_full_projection_enabled\":"
                << (gpu_full_projection_enabled ? "true" : "false")
                << ",\"gpu_child_pruning_enabled\":"
                << (gpu_projection_config.child_pruning ? "true" : "false")
                << ",\"gpu_child_prune_max_remaining\":"
                << gpu_projection_config.child_prune_max_remaining
                << ",\"checkpoint_survivors\":" << checkpoint_survivors_arg
                << ",\"checkpoint_survivors_auto\":"
                << (checkpoint_survivors_arg == 0 ? "true" : "false")
                << ",\"max_active_survivors\":" << max_active_survivors_arg
                << ",\"bounded_benchmark\":"
                << (max_active_survivors_arg > 0 ? "true" : "false")
                << ",\"search_start_depth\":" << start_depth
                << ",\"assumed_no_solution_through\":" << assumed_no_solution_through
                << ",\"all_case_count\":" << all_cases.size()
                << ",\"case_count\":" << cases.size()
                << ",\"case_batch_count\":" << case_batch_count
                << ",\"case_batch_index\":" << case_batch_index
                << ",\"checkpoint_path\":\"" << json_escape(checkpoint_path) << "\""
                << ",\"metrics_path\":\"" << json_escape(metrics_path) << "\""
                << ",\"branch_ledger_path\":\"" << json_escape(branch_ledger_path) << "\""
                << ",\"resume_checkpoint\":" << (!no_resume_checkpoint ? "true" : "false");
            if (heuristics.center_bridge_pdb != nullptr) {
                report
                    << ",\"center_bridge_pdb_path\":\"" << json_escape(center_bridge_path) << "\""
                    << ",\"center_bridge_pdb_checksum64\":\""
                    << center_bridge_pdb_checksum64_hex(center_bridge_checksum) << "\""
                    << ",\"center_bridge_full_orbit\":" << center_bridge->spec().full_orbit
                    << ",\"center_bridge_mask_orbit\":" << center_bridge->spec().mask_orbit
                    << ",\"center_bridge_mask_color\":" << center_bridge->spec().mask_color;
                report << ",\"center_bridge_pdb_paths\":[";
                for (size_t i = 0; i < center_bridge_paths.size(); ++i) {
                    if (i != 0) report << ",";
                    report << "\"" << json_escape(center_bridge_paths[i]) << "\"";
                }
                report << "],\"center_bridge_pdb_checksums64\":[";
                for (size_t i = 0; i < center_bridge_checksums.size(); ++i) {
                    if (i != 0) report << ",";
                    report << "\"" << center_bridge_pdb_checksum64_hex(center_bridge_checksums[i]) << "\"";
                }
                report << "]";
            }
            if (heuristics.edge_pdb != nullptr) {
                report
                    << ",\"edge_pdb_path\":\"" << json_escape(pdb_path) << "\""
                    << ",\"edge_pdb_format\":\"" << pdb_format_name(loaded->format()) << "\""
                    << ",\"edge_pdb_checksum64\":\"" << edge_pdb_checksum64_hex(pdb_checksum) << "\"";
            }
            report
                << ",\"move_ordering\":" << (options.move_ordering ? "true" : "false")
                << ",\"commutation_pruning\":"
                << (options.commutation_pruning ? "true" : "false")
                << "}}\n";
        } else {
            report
                << "fto_proof_report_version=1\n"
                << "cases_path=" << text_quote(cases_path) << "\n"
                << "command=" << text_quote(command_line(argc, argv)) << "\n"
                << "vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off") << "\n"
                << "center_pdb=" << (heuristics.center_pdb ? "on" : "off") << "\n"
                << "center_pair_pdb=" << (heuristics.center_pair_pdb ? "on" : "off") << "\n"
                << "center_bridge_pdb=" << (heuristics.center_bridge_pdb != nullptr ? "on" : "off") << "\n"
                << "center_bridge_pdb_count=" << center_bridge_paths.size() << "\n"
                << "edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off") << "\n"
                << "default_pdbs=" << (use_default_pdbs ? "on" : "off") << "\n"
                << "edge_pdb_from_default=" << (edge_pdb_from_default ? "yes" : "no") << "\n"
                << "center_bridge_pdbs_from_default="
                << (center_bridge_pdbs_from_default ? "yes" : "no") << "\n"
                << "gpu_prefix_depth=" << gpu_prefix_depth << "\n"
                << "gpu_prefix_batch=" << gpu_prefix_batch_arg << "\n"
                << "gpu_prefix_enabled=" << (gpu_prefix_depth > 0 ? "on" : "off") << "\n"
                << "gpu_recursive_ida=" << (gpu_recursive_ida ? "on" : "off") << "\n"
                << "gpu_recursive_depth=" << gpu_recursive_depth << "\n"
                << "gpu_recursive_batch=" << gpu_recursive_batch_arg << "\n"
                << "gpu_legacy_heuristic=" << (gpu_legacy_heuristic ? "on" : "off") << "\n"
                << "gpu_heuristic_stack=" << text_quote(gpu_heuristic_stack) << "\n"
                << "gpu_full_projection_enabled="
                << (gpu_full_projection_enabled ? "on" : "off") << "\n"
                << "gpu_child_pruning_enabled="
                << (gpu_projection_config.child_pruning ? "on" : "off") << "\n"
                << "gpu_child_prune_max_remaining="
                << gpu_projection_config.child_prune_max_remaining << "\n"
                << "checkpoint_survivors=" << checkpoint_survivors_arg << "\n"
                << "checkpoint_survivors_auto="
                << (checkpoint_survivors_arg == 0 ? "on" : "off") << "\n"
                << "max_active_survivors=" << max_active_survivors_arg << "\n"
                << "bounded_benchmark="
                << (max_active_survivors_arg > 0 ? "on" : "off") << "\n"
                << "search_start_depth=" << start_depth << "\n"
                << "assumed_no_solution_through=" << assumed_no_solution_through << "\n"
                << "all_case_count=" << all_cases.size() << "\n"
                << "case_count=" << cases.size() << "\n"
                << "case_batch_count=" << case_batch_count << "\n"
                << "case_batch_index=" << case_batch_index << "\n"
                << "checkpoint_path=" << text_quote(checkpoint_path) << "\n"
                << "metrics_path=" << text_quote(metrics_path) << "\n"
                << "branch_ledger_path=" << text_quote(branch_ledger_path) << "\n"
                << "resume_checkpoint=" << (!no_resume_checkpoint ? "on" : "off") << "\n";
            if (heuristics.center_bridge_pdb != nullptr) {
                report
                    << "center_bridge_pdb_path=" << text_quote(center_bridge_path) << "\n"
                    << "center_bridge_pdb_checksum64="
                    << center_bridge_pdb_checksum64_hex(center_bridge_checksum) << "\n"
                    << "center_bridge_full_orbit=" << center_bridge->spec().full_orbit << "\n"
                    << "center_bridge_mask_orbit=" << center_bridge->spec().mask_orbit << "\n"
                    << "center_bridge_mask_color=" << center_bridge->spec().mask_color << "\n";
                for (size_t i = 0; i < center_bridge_paths.size(); ++i) {
                    report
                        << "center_bridge_pdb_path_" << i << "=" << text_quote(center_bridge_paths[i]) << "\n"
                        << "center_bridge_pdb_checksum64_" << i << "="
                        << center_bridge_pdb_checksum64_hex(center_bridge_checksums[i]) << "\n";
                }
            }
            if (heuristics.edge_pdb != nullptr) {
                report
                    << "edge_pdb_path=" << text_quote(pdb_path) << "\n"
                    << "edge_pdb_format=" << pdb_format_name(loaded->format()) << "\n"
                    << "edge_pdb_checksum64=" << edge_pdb_checksum64_hex(pdb_checksum) << "\n";
            }
            report
                << "move_ordering=" << (options.move_ordering ? "on" : "off") << "\n"
                << "commutation_pruning="
                << (options.commutation_pruning ? "on" : "off") << "\n";
        }

        int passed = 0;
        int failed = 0;
        int partial_cases = 0;
        for (VerificationCase c : cases) {
            if (start_depth > c.max_depth) {
                throw std::runtime_error("--start-depth skips entire case: " + c.name);
            }
            c.search_start_depth = start_depth;
            FtoState state = state_from_scramble(c.scramble);
            const StateSignature sig = signature_for(state);
            const int initial_h = admissible_heuristic(state, heuristics);
            const VerifyCheckpoint checkpoint = no_resume_checkpoint
                ? VerifyCheckpoint{}
                : load_verify_checkpoint(checkpoint_path, c);
            c.resumed = checkpoint.reusable;
            const int resumed_completed = checkpoint.completed_no_solution_through;
            const int case_start_depth = std::max(start_depth, resumed_completed + 1);
            const int case_assumed_no_solution_through =
                std::max(assumed_no_solution_through, resumed_completed);
            const std::vector<uint64_t> resumed_nodes_by_depth =
                resumed_completed >= start_depth ? checkpoint.nodes_by_depth : std::vector<uint64_t>{};
            const int resume_active_depth = checkpoint.reusable ? checkpoint.active_depth : -1;
            const uint64_t resume_completed_survivors =
                resume_active_depth == case_start_depth &&
                    checkpoint.active_prefix_depth == gpu_prefix_depth
                    ? checkpoint.completed_survivors
                    : 0;
            const uint64_t resume_active_survivor_count =
                resume_active_depth == case_start_depth &&
                    checkpoint.active_prefix_depth == gpu_prefix_depth
                    ? checkpoint.active_survivor_count
                    : 0;
            const uint64_t resume_active_depth_nodes =
                resume_active_depth == case_start_depth &&
                    checkpoint.active_prefix_depth == gpu_prefix_depth
                    ? checkpoint.active_depth_nodes
                    : 0;
            std::cerr
                << "verifier_case_start name=" << text_quote(c.name)
                << " line=" << c.line_number
                << " max_depth=" << c.max_depth
                << " initial_h=" << initial_h
                << " start_depth=" << case_start_depth
                << " assumed_no_solution_through=" << case_assumed_no_solution_through
                << " resume_checkpoint=" << (checkpoint.reusable ? "yes" : "no")
                << " resume_active_depth=" << resume_active_depth
                << " resume_survivors=" << resume_completed_survivors
                << "/" << resume_active_survivor_count
                << " resume_nodes=" << resume_active_depth_nodes
                << std::endl;
            VerifyMetricsSink metrics_sink;
            metrics_sink.path = metrics_path;
            metrics_sink.last_completed_survivors = resume_completed_survivors;
            metrics_sink.last_active_depth_nodes = resume_active_depth_nodes;
            metrics_sink.has_last = true;
            uint64_t last_ledger_completed_survivors = resume_completed_survivors;
            uint64_t last_ledger_active_depth_nodes = resume_active_depth_nodes;
            int last_ledger_active_depth = resume_active_depth;
            uint64_t last_ledger_checksum = checkpoint.survivor_checksum;
            const auto checkpoint_complete_depth =
                [&](int completed_depth, const std::vector<uint64_t>& nodes_by_depth) {
                    write_verify_checkpoint(
                        checkpoint_path,
                        c,
                        completed_depth,
                        -1,
                        -1,
                        0,
                        0,
                        0,
                        nodes_by_depth);
                };
            const auto checkpoint_active_depth =
                [&](int active_depth,
                    uint64_t completed_survivors,
                    uint64_t active_survivor_count,
                    uint64_t active_depth_nodes,
                    uint64_t checksum,
                    const std::vector<uint64_t>& nodes_by_depth,
                    const GpuIdaDepthRun* gpu_run) {
                    write_verify_checkpoint(
                        checkpoint_path,
                        c,
                        active_depth - 1,
                        active_depth,
                        gpu_prefix_depth,
                        completed_survivors,
                        active_survivor_count,
                        active_depth_nodes,
                        nodes_by_depth,
                        max_active_survivors_arg,
                        max_active_survivors_arg > 0 &&
                            completed_survivors < active_survivor_count,
                        checksum);
                    if (active_depth != last_ledger_active_depth || checksum != last_ledger_checksum) {
                        last_ledger_checksum = checksum;
                        last_ledger_active_depth = active_depth;
                        last_ledger_completed_survivors = 0;
                        last_ledger_active_depth_nodes = 0;
                    }
                    if (completed_survivors > last_ledger_completed_survivors) {
                        const uint64_t chunk_nodes =
                            active_depth_nodes >= last_ledger_active_depth_nodes
                                ? active_depth_nodes - last_ledger_active_depth_nodes
                                : active_depth_nodes;
                        append_verify_branch_ledger(
                            branch_ledger_path,
                            c,
                            active_depth,
                            gpu_prefix_depth,
                            last_ledger_completed_survivors,
                            completed_survivors,
                            active_survivor_count,
                            active_depth_nodes,
                            chunk_nodes,
                            gpu_run);
                        last_ledger_completed_survivors = completed_survivors;
                        last_ledger_active_depth_nodes = active_depth_nodes;
                    }
                    write_verify_metrics_snapshot(
                        metrics_sink,
                        c,
                        "active_depth_progress",
                        active_depth,
                        gpu_prefix_depth,
                        completed_survivors,
                        active_survivor_count,
                        active_depth_nodes,
                        gpu_run,
                        max_active_survivors_arg);
                };

            const auto start = std::chrono::steady_clock::now();
            GpuPrefixProofStats gpu_stats;
            IdaProof proof;
            if (c.max_depth < case_start_depth) {
                proof.max_depth_searched = resumed_completed;
                proof.nodes_by_depth = resumed_nodes_by_depth;
                for (const uint64_t nodes : proof.nodes_by_depth) {
                    proof.nodes += nodes;
                }
            } else if (gpu_prefix_depth > 0) {
                gpu_stats.enabled = true;
                gpu_stats.prefix_depth = gpu_prefix_depth;
                gpu_stats.gpu_ida_enabled = gpu_recursive_ida;
                gpu_stats.gpu_ida_depth = gpu_recursive_depth;
                gpu_stats.gpu_ida_batch = static_cast<size_t>(gpu_recursive_batch_arg);
                gpu_stats.gpu_heuristic_stack = gpu_heuristic_stack;
                gpu_stats.gpu_full_projection_enabled = gpu_full_projection_enabled;
                gpu_stats.gpu_child_pruning_enabled = gpu_projection_config.child_pruning;
                gpu_stats.gpu_child_prune_max_remaining =
                    gpu_projection_config.child_prune_max_remaining;
                gpu_stats.max_active_survivors = max_active_survivors_arg;
                std::vector<GpuPrefixNode> prefixes =
                    generate_gpu_prefixes(state, gpu_prefix_depth, options);
                gpu_stats.prefixes = static_cast<uint64_t>(prefixes.size());
                score_gpu_prefixes(
                    prefixes,
                    heuristics,
                    gpu_bridge_pdbs,
                    *gpu_prefix_scorer,
                    static_cast<size_t>(gpu_prefix_batch_arg),
                    c.max_depth - gpu_prefix_depth,
                    gpu_stats);
                proof = ida_search_gpu_prefix_filtered(
                    state,
                    case_start_depth,
                    c.max_depth,
                    heuristics,
                    options,
                    prefixes,
                    gpu_prefix_depth,
                    gpu_prefix_scorer.get(),
                    gpu_bridge_pdbs,
                    gpu_recursive_ida,
                    gpu_recursive_depth,
                    static_cast<size_t>(gpu_recursive_batch_arg),
                    checkpoint_survivors_arg,
                    max_active_survivors_arg,
                    gpu_stats,
                    resumed_nodes_by_depth,
                    resume_active_depth,
                    resume_completed_survivors,
                    resume_active_survivor_count,
                    resume_active_depth_nodes,
                    checkpoint.survivor_checksum,
                    checkpoint_complete_depth,
                    checkpoint_active_depth);
            } else {
                proof = ida_search_depth_range_checkpointed(
                    state,
                    case_start_depth,
                    c.max_depth,
                    heuristics,
                    options,
                    resumed_nodes_by_depth,
                    checkpoint_complete_depth);
            }
            const auto end = std::chrono::steady_clock::now();
            const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count();

            bool ok = expectation_ok_with_assumption(
                c,
                proof,
                case_start_depth,
                case_assumed_no_solution_through);
            if (proof.found && (!solution_solves(state, proof.solution) ||
                proof.depth != static_cast<int>(proof.solution.size()) ||
                proof.depth != proof.max_depth_searched)) {
                // An earlier solution contradicts an assumption or a completed iteration.
                ok = false;
            }
            if (!proof.found && !gpu_stats.bounded_partial &&
                parse_alg(c.scramble).size() <= static_cast<size_t>(proof.max_depth_searched)) {
                throw std::runtime_error("exclusion contradicts inverse scramble: " + c.name);
            }
            const bool case_partial = gpu_stats.bounded_partial;

            if (case_partial) {
                ++partial_cases;
                // Bounded verifier runs are benchmark samples, not proof results.
            } else if (ok) {
                ++passed;
            } else {
                ++failed;
            }

            if (jsonl) {
                print_case_jsonl(report, c, proof, sig, initial_h, ms, ok, case_partial, &gpu_stats);
            } else {
                print_case_text(report, c, proof, sig, initial_h, ms, ok, case_partial, &gpu_stats);
            }
            std::cerr
                << "verifier_case_done name=" << text_quote(c.name)
                << " status=" << (case_partial ? "partial" : (ok ? "ok" : "failed"))
                << " found_solution=" << (proof.found ? "yes" : "no")
                << " max_depth_searched=" << proof.max_depth_searched
                << " nodes=" << proof.nodes
                << " elapsed_ms=" << ms;
            if (case_partial) {
                std::cerr
                    << " benchmark_partial=yes"
                    << " active_depth=" << gpu_stats.bounded_partial_active_depth
                    << " completed_survivors="
                    << gpu_stats.bounded_completed_survivors
                    << "/" << gpu_stats.bounded_active_survivor_count;
            } else if (!proof.found) {
                std::cerr << (start_depth ? " conditional_no_solution_through=" : " proved_no_solution_through=")
                    << proof.max_depth_searched;
            }
            std::cerr << std::endl;
        }

        if (jsonl) {
            report
                << "{\"summary\":{\"total\":" << cases.size()
                << ",\"passed\":" << passed
                << ",\"failed\":" << failed
                << ",\"partial\":" << partial_cases
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"center_pair_pdb\":" << (heuristics.center_pair_pdb ? "true" : "false")
                << ",\"center_bridge_pdb\":" << (heuristics.center_bridge_pdb != nullptr ? "true" : "false")
                << ",\"center_bridge_pdb_count\":" << center_bridge_paths.size()
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false")
                << ",\"default_pdbs\":" << (use_default_pdbs ? "true" : "false")
                << ",\"edge_pdb_from_default\":" << (edge_pdb_from_default ? "true" : "false")
                << ",\"center_bridge_pdbs_from_default\":"
                << (center_bridge_pdbs_from_default ? "true" : "false")
                << ",\"gpu_prefix_depth\":" << gpu_prefix_depth
                << ",\"gpu_prefix_batch\":" << gpu_prefix_batch_arg
                << ",\"gpu_prefix_enabled\":" << (gpu_prefix_depth > 0 ? "true" : "false")
                << ",\"gpu_recursive_ida\":" << (gpu_recursive_ida ? "true" : "false")
                << ",\"gpu_recursive_depth\":" << gpu_recursive_depth
                << ",\"gpu_recursive_batch\":" << gpu_recursive_batch_arg
                << ",\"gpu_legacy_heuristic\":" << (gpu_legacy_heuristic ? "true" : "false")
                << ",\"gpu_heuristic_stack\":\"" << json_escape(gpu_heuristic_stack) << "\""
                << ",\"gpu_full_projection_enabled\":"
                << (gpu_full_projection_enabled ? "true" : "false")
                << ",\"gpu_child_pruning_enabled\":"
                << (gpu_projection_config.child_pruning ? "true" : "false")
                << ",\"gpu_child_prune_max_remaining\":"
                << gpu_projection_config.child_prune_max_remaining
                << ",\"checkpoint_survivors\":" << checkpoint_survivors_arg
                << ",\"checkpoint_survivors_auto\":"
                << (checkpoint_survivors_arg == 0 ? "true" : "false")
                << ",\"max_active_survivors\":" << max_active_survivors_arg
                << ",\"bounded_benchmark\":"
                << (max_active_survivors_arg > 0 ? "true" : "false")
                << ",\"search_start_depth\":" << start_depth
                << ",\"assumed_no_solution_through\":" << assumed_no_solution_through
                << ",\"checkpoint_path\":\"" << json_escape(checkpoint_path) << "\""
                << ",\"metrics_path\":\"" << json_escape(metrics_path) << "\""
                << ",\"branch_ledger_path\":\"" << json_escape(branch_ledger_path) << "\""
                << ",\"resume_checkpoint\":" << (!no_resume_checkpoint ? "true" : "false");
            if (heuristics.center_bridge_pdb != nullptr) {
                report
                    << ",\"center_bridge_pdb_path\":\"" << json_escape(center_bridge_path) << "\""
                    << ",\"center_bridge_pdb_checksum64\":\""
                    << center_bridge_pdb_checksum64_hex(center_bridge_checksum) << "\"";
                report << ",\"center_bridge_pdb_paths\":[";
                for (size_t i = 0; i < center_bridge_paths.size(); ++i) {
                    if (i != 0) report << ",";
                    report << "\"" << json_escape(center_bridge_paths[i]) << "\"";
                }
                report << "],\"center_bridge_pdb_checksums64\":[";
                for (size_t i = 0; i < center_bridge_checksums.size(); ++i) {
                    if (i != 0) report << ",";
                    report << "\"" << center_bridge_pdb_checksum64_hex(center_bridge_checksums[i]) << "\"";
                }
                report << "]";
            }
            if (heuristics.edge_pdb != nullptr) {
                report
                    << ",\"edge_pdb_path\":\"" << json_escape(pdb_path) << "\""
                    << ",\"edge_pdb_format\":\"" << pdb_format_name(loaded->format()) << "\""
                    << ",\"edge_pdb_checksum64\":\"" << edge_pdb_checksum64_hex(pdb_checksum) << "\"";
            }
            report
                << ",\"move_ordering\":" << (options.move_ordering ? "true" : "false")
                << ",\"commutation_pruning\":"
                << (options.commutation_pruning ? "true" : "false")
                << "}}\n";
        } else {
            report
                << "summary total=" << cases.size()
                << " passed=" << passed
                << " failed=" << failed
                << " partial=" << partial_cases
                << " vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off")
                << " center_pdb=" << (heuristics.center_pdb ? "on" : "off")
                << " center_pair_pdb=" << (heuristics.center_pair_pdb ? "on" : "off")
                << " center_bridge_pdb=" << (heuristics.center_bridge_pdb != nullptr ? "on" : "off")
                << " center_bridge_pdb_count=" << center_bridge_paths.size()
                << " edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off")
                << " default_pdbs=" << (use_default_pdbs ? "on" : "off")
                << " edge_pdb_from_default=" << (edge_pdb_from_default ? "yes" : "no")
                << " center_bridge_pdbs_from_default="
                << (center_bridge_pdbs_from_default ? "yes" : "no")
                << " gpu_prefix_depth=" << gpu_prefix_depth
                << " gpu_prefix_batch=" << gpu_prefix_batch_arg
                << " gpu_prefix_enabled=" << (gpu_prefix_depth > 0 ? "on" : "off")
                << " gpu_recursive_ida=" << (gpu_recursive_ida ? "on" : "off")
                << " gpu_recursive_depth=" << gpu_recursive_depth
                << " gpu_recursive_batch=" << gpu_recursive_batch_arg
                << " gpu_legacy_heuristic=" << (gpu_legacy_heuristic ? "on" : "off")
                << " gpu_heuristic_stack=" << text_quote(gpu_heuristic_stack)
                << " gpu_full_projection_enabled="
                << (gpu_full_projection_enabled ? "on" : "off")
                << " gpu_child_pruning_enabled="
                << (gpu_projection_config.child_pruning ? "on" : "off")
                << " gpu_child_prune_max_remaining="
                << gpu_projection_config.child_prune_max_remaining
                << " checkpoint_survivors=" << checkpoint_survivors_arg
                << " checkpoint_survivors_auto="
                << (checkpoint_survivors_arg == 0 ? "on" : "off")
                << " max_active_survivors=" << max_active_survivors_arg
                << " bounded_benchmark="
                << (max_active_survivors_arg > 0 ? "on" : "off")
                << " search_start_depth=" << start_depth
                << " assumed_no_solution_through=" << assumed_no_solution_through
                << " checkpoint_path=" << text_quote(checkpoint_path)
                << " metrics_path=" << text_quote(metrics_path)
                << " branch_ledger_path=" << text_quote(branch_ledger_path)
                << " resume_checkpoint=" << (!no_resume_checkpoint ? "on" : "off")
                << " center_bridge_pdb_checksum64="
                << (heuristics.center_bridge_pdb != nullptr
                    ? center_bridge_pdb_checksum64_hex(center_bridge_checksum)
                    : "none")
                << " edge_pdb_checksum64="
                << (heuristics.edge_pdb != nullptr ? edge_pdb_checksum64_hex(pdb_checksum) : "none")
                << " move_ordering=" << (options.move_ordering ? "on" : "off")
                << " commutation_pruning="
                << (options.commutation_pruning ? "on" : "off")
                << "\n";
        }

        const std::string report_text = report.str();
        std::cerr
            << "verifier_done total=" << cases.size()
            << " passed=" << passed
            << " failed=" << failed
            << " partial=" << partial_cases
            << " proof_out=" << text_quote(proof_out_path)
            << std::endl;
        if (!proof_out_path.empty()) {
            const std::filesystem::path out_path(proof_out_path);
            if (out_path.has_parent_path()) {
                std::filesystem::create_directories(out_path.parent_path());
            }
            std::ofstream out(proof_out_path, std::ios::binary);
            if (!out) throw std::runtime_error("could not write proof report: " + proof_out_path);
            out.write(report_text.data(), static_cast<std::streamsize>(report_text.size()));
            out.close();
            if (!out) throw std::runtime_error("incomplete proof report: " + proof_out_path);
        }
        std::cout << report_text;

        return failed == 0 ? 0 : 5;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
