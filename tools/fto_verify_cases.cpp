#include <chrono>
#include <algorithm>
#include <array>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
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
};

struct GpuPrefixNode {
    FtoState state;
    std::array<uint8_t, 8> moves{};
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
    uint64_t gpu_ms = 0;
    uint64_t batches = 0;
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
    uint64_t gpu_ida_ms = 0;
    uint64_t gpu_ida_batches = 0;
    uint64_t gpu_ida_fallback_depths = 0;
    std::vector<GpuPrefixDepthStats> depths;
    std::vector<GpuIdaDepthStats> gpu_ida_depths;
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
        return std::stoi(cleaned);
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
        if (c.max_depth < 0) {
            std::ostringstream msg;
            msg << "line " << line_number << ": max_depth must be nonnegative";
            throw std::runtime_error(msg.str());
        }
        if (c.expect_depth.has_value() == c.expect_no_solution_through.has_value()) {
            std::ostringstream msg;
            msg << "line " << line_number
                << ": provide exactly one of expect_depth or expect_no_solution_through";
            throw std::runtime_error(msg.str());
        }
        if (c.expect_depth.has_value() && *c.expect_depth < 0) {
            std::ostringstream msg;
            msg << "line " << line_number << ": expect_depth must be nonnegative";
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
    return std::stoi(value);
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
        << "                 [--center-bridge-pdb path]...\n"
        << "                 [--gpu-prefix-depth N] [--gpu-prefix-batch N]\n"
        << "                 [--gpu-recursive-ida] [--gpu-recursive-depth N]\n"
        << "                 [--gpu-recursive-batch N]\n"
        << "                 [--no-vertex-pdb] [--no-center-pdb] [--no-center-pair-pdb]\n"
        << "                 [--no-move-ordering] [--jsonl] [--proof-out path]\n\n"
        << "Case file format:\n"
        << "  name|max_depth|expect_depth|expect_no_solution_through|scramble\n";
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

std::string nodes_by_depth_csv(const std::vector<uint64_t>& nodes_by_depth) {
    std::ostringstream out;
    for (size_t i = 0; i < nodes_by_depth.size(); ++i) {
        if (i != 0) out << ",";
        out << nodes_by_depth[i];
    }
    return out.str();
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
            << "/gpu_ms=" << depths[i].gpu_ms
            << "/batches=" << depths[i].batches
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

int cpu_projection_heuristic(const FtoState& state, const HeuristicSet& heuristics) {
    int h = 0;
    if (heuristics.vertex_pdb) {
        h = std::max(h, vertex_pdb_distance(state));
    }
    if (heuristics.center_pdb) {
        h = std::max(h, center_pdb_distance(state));
    }
    if (heuristics.center_pair_pdb) {
        h = std::max(h, center_pair_pdb_distance(state));
    }
    return h;
}

void generate_gpu_prefixes_rec(
    const FtoState& state,
    int remaining,
    Move last,
    bool has_last,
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
        if (has_last && move_face(move) == move_face(last)) {
            continue;
        }
        FtoState child = state;
        apply_move(child, move);
        moves[static_cast<size_t>(length)] = static_cast<uint8_t>(mi);
        generate_gpu_prefixes_rec(child, remaining - 1, move, true, moves, length + 1, out);
    }
}

std::vector<GpuPrefixNode> generate_gpu_prefixes(const FtoState& start, int prefix_depth) {
    std::vector<GpuPrefixNode> prefixes;
    if (prefix_depth <= 0) return prefixes;
    uint64_t expected = 1;
    for (int depth = 0; depth < prefix_depth; ++depth) {
        expected *= static_cast<uint64_t>(depth == 0 ? kNumMoves : kNumMoves - 2);
    }
    if (expected <= static_cast<uint64_t>(std::numeric_limits<size_t>::max())) {
        prefixes.reserve(static_cast<size_t>(expected));
    }
    std::array<uint8_t, 8> moves{};
    generate_gpu_prefixes_rec(start, prefix_depth, Move::R, false, moves, 0, prefixes);
    return prefixes;
}

void score_gpu_prefixes(
    std::vector<GpuPrefixNode>& prefixes,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    const CandidateGpuScorer& scorer,
    size_t score_batch,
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
            node.edge_h = i < scores.edge_h.size() ? scores.edge_h[i] : 0;
            node.bridge_h = i < scores.center_bridge_h.size() ? scores.center_bridge_h[i] : 0;
            node.cpu_h = cpu_projection_heuristic(node.state, heuristics);
            node.h = std::max(node.cpu_h, std::max(node.edge_h, node.bridge_h));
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

struct SplitMoveCandidate {
    Move move = Move::R;
    int heuristic = 0;
    int order = 0;
};

struct GpuIdaDepthRun {
    IdaProof proof;
    uint64_t leaves = 0;
    uint64_t split_nodes = 0;
    uint64_t gpu_nodes = 0;
    uint64_t gpu_ms = 0;
    uint64_t batches = 0;
};

CandidateGpuIdaInput make_gpu_ida_input(
    const FtoState& state,
    const std::vector<Move>& path,
    Move last,
    bool has_last) {

    if (path.size() > kCandidateGpuIdaMaxPrefixMoves) {
        throw std::runtime_error("GPU IDA split path exceeds fixed prefix storage");
    }

    CandidateGpuIdaInput input;
    input.state = state;
    input.prefix_length = static_cast<uint8_t>(path.size());
    input.last_move = last;
    input.has_last_move = has_last;
    for (size_t i = 0; i < path.size(); ++i) {
        input.prefix_moves[i] = static_cast<uint8_t>(move_index(path[i]));
    }
    return input;
}

bool flush_gpu_ida_batch(
    std::vector<CandidateGpuIdaInput>& batch,
    const CandidateGpuScorer& scorer,
    int suffix_depth,
    GpuIdaDepthRun& run) {

    if (batch.empty()) return false;
    const CandidateGpuIdaResult result = scorer.search_ida_suffixes(batch, suffix_depth);
    run.leaves += static_cast<uint64_t>(batch.size());
    run.gpu_nodes += result.nodes;
    run.gpu_ms += result.elapsed_ms;
    ++run.batches;
    batch.clear();

    if (result.found) {
        run.proof.found = true;
        run.proof.solution = result.solution;
        run.proof.depth = static_cast<int>(result.solution.size());
        return true;
    }
    if (!result.complete) {
        throw std::runtime_error("GPU IDA suffix search reported incomplete work");
    }
    return false;
}

bool generate_gpu_ida_leaves_rec(
    const FtoState& state,
    int split_remaining,
    int total_remaining,
    Move last,
    bool has_last,
    std::vector<Move>& path,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const CandidateGpuScorer& scorer,
    int suffix_depth,
    size_t batch_size,
    std::vector<CandidateGpuIdaInput>& batch,
    GpuIdaDepthRun& run) {

    if (split_remaining == 0) {
        if (state.is_solved()) {
            ++run.split_nodes;
            run.proof.found = true;
            run.proof.solution = path;
            run.proof.depth = static_cast<int>(path.size());
            return true;
        }
        if (admissible_heuristic(state, heuristics) > total_remaining) {
            ++run.split_nodes;
            return false;
        }

        batch.push_back(make_gpu_ida_input(state, path, last, has_last));
        if (batch.size() >= batch_size) {
            return flush_gpu_ida_batch(batch, scorer, suffix_depth, run);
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
    if (admissible_heuristic(state, heuristics) > total_remaining) {
        return false;
    }

    std::array<SplitMoveCandidate, kNumMoves> ordered{};
    int candidate_count = 0;
    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        if (has_last && move_face(move) == move_face(last)) {
            continue;
        }

        int child_h = 0;
        if (options.move_ordering) {
            FtoState child = state;
            apply_move(child, move);
            child_h = child.is_solved() ? 0 : admissible_heuristic(child, heuristics);
        }
        ordered[candidate_count++] = SplitMoveCandidate{move, child_h, mi};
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
        FtoState child = state;
        apply_move(child, move);
        path.push_back(move);
        if (generate_gpu_ida_leaves_rec(
                child,
                split_remaining - 1,
                total_remaining - 1,
                move,
                true,
                path,
                heuristics,
                options,
                scorer,
                suffix_depth,
                batch_size,
                batch,
                run)) {
            return true;
        }
        path.pop_back();
    }
    return false;
}

GpuIdaDepthRun ida_search_gpu_suffix_at_depth(
    const std::vector<IdaSearchPrefix>& survivors,
    int total_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const CandidateGpuScorer& scorer,
    int max_suffix_depth,
    size_t batch_size) {

    GpuIdaDepthRun run;
    run.proof.max_depth_searched = total_depth;
    if (batch_size == 0) batch_size = 65536;

    std::vector<CandidateGpuIdaInput> batch;
    batch.reserve(std::min<size_t>(batch_size, 65536));
    int pending_suffix_depth = 0;
    for (const IdaSearchPrefix& prefix : survivors) {
        const int prefix_depth = static_cast<int>(prefix.moves.size());
        if (prefix_depth > total_depth) continue;

        const int remaining = total_depth - prefix_depth;
        const int suffix_depth = std::min(max_suffix_depth, remaining);
        pending_suffix_depth = suffix_depth;
        const int split_remaining = remaining - suffix_depth;
        std::vector<Move> path = prefix.moves;
        if (generate_gpu_ida_leaves_rec(
                prefix.state,
                split_remaining,
                remaining,
                prefix.last_move,
                prefix.has_last_move,
                path,
                heuristics,
                options,
                scorer,
                suffix_depth,
                batch_size,
                batch,
                run)) {
            batch.clear();
            break;
        }
    }

    if (!run.proof.found) {
        flush_gpu_ida_batch(batch, scorer, pending_suffix_depth, run);
    }

    run.proof.nodes = run.split_nodes + run.gpu_nodes;
    run.proof.nodes_by_depth.push_back(run.proof.nodes);
    return run;
}

IdaProof ida_search_gpu_prefix_filtered(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options,
    const std::vector<GpuPrefixNode>& prefixes,
    int prefix_depth,
    const CandidateGpuScorer* gpu_ida_scorer,
    bool gpu_ida_enabled,
    int gpu_ida_depth,
    size_t gpu_ida_batch,
    GpuPrefixProofStats& stats) {

    IdaProof proof;
    uint64_t total_nodes = 0;

    for (int depth = 0; depth <= max_depth; ++depth) {
        proof.max_depth_searched = depth;

        if (depth < prefix_depth) {
            const IdaProof depth_proof = ida_search(start, depth, heuristics, options);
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
            continue;
        }

        std::vector<IdaSearchPrefix> survivors;
        survivors.reserve(prefixes.size());
        const int remaining_after_prefix = depth - prefix_depth;
        uint64_t pruned = 0;
        for (const GpuPrefixNode& prefix : prefixes) {
            if (prefix.h > remaining_after_prefix) {
                ++pruned;
                continue;
            }
            survivors.push_back(to_ida_prefix(prefix));
        }

        stats.depths.push_back(GpuPrefixDepthStats{
            depth,
            static_cast<uint64_t>(survivors.size()),
            pruned,
        });

        if (survivors.empty()) {
            proof.nodes_by_depth.push_back(0);
            continue;
        }

        IdaProof depth_proof;
        bool used_gpu_ida = false;
        bool gpu_ida_fallback = false;
        GpuIdaDepthRun gpu_run;
        if (gpu_ida_enabled && gpu_ida_scorer != nullptr) {
            try {
                gpu_run = ida_search_gpu_suffix_at_depth(
                    survivors,
                    depth,
                    heuristics,
                    options,
                    *gpu_ida_scorer,
                    gpu_ida_depth,
                    gpu_ida_batch);
                depth_proof = gpu_run.proof;
                used_gpu_ida = true;
            } catch (const std::exception&) {
                gpu_ida_fallback = true;
                ++stats.gpu_ida_fallback_depths;
                depth_proof = ida_search_prefixes_at_depth(survivors, depth, heuristics, options);
            }
        } else {
            depth_proof = ida_search_prefixes_at_depth(survivors, depth, heuristics, options);
        }
        if (used_gpu_ida || gpu_ida_fallback) {
            stats.gpu_ida_depths.push_back(GpuIdaDepthStats{
                depth,
                gpu_run.leaves,
                gpu_run.split_nodes,
                gpu_run.gpu_nodes,
                gpu_run.gpu_ms,
                gpu_run.batches,
                gpu_ida_fallback,
            });
            stats.gpu_ida_leaves += gpu_run.leaves;
            stats.gpu_ida_split_nodes += gpu_run.split_nodes;
            stats.gpu_ida_nodes += gpu_run.gpu_nodes;
            stats.gpu_ida_ms += gpu_run.gpu_ms;
            stats.gpu_ida_batches += gpu_run.batches;
        }
        total_nodes += depth_proof.nodes;
        proof.nodes_by_depth.push_back(depth_proof.nodes);
        if (depth_proof.found) {
            proof.found = true;
            proof.solution = depth_proof.solution;
            proof.depth = depth_proof.depth;
            proof.nodes = total_nodes;
            return proof;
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
    const GpuPrefixProofStats* gpu_stats) {

    out
        << "case name=" << text_quote(c.name)
        << " status=" << (ok ? "ok" : "failed")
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
    if (proof.found) {
        out
            << " depth=" << proof.depth
            << " solution=" << text_quote(format_alg(proof.solution));
    } else {
        out << " proved_no_solution_through=" << c.max_depth;
    }

    out
        << " nodes_by_depth=" << text_quote(nodes_by_depth_csv(proof.nodes_by_depth))
        << " scramble=" << text_quote(c.scramble);
    if (gpu_stats != nullptr && gpu_stats->enabled) {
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
            << " gpu_ida_ms=" << gpu_stats->gpu_ida_ms
            << " gpu_ida_batches=" << gpu_stats->gpu_ida_batches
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
    const GpuPrefixProofStats* gpu_stats) {

    out
        << "{\"name\":\"" << json_escape(c.name) << "\""
        << ",\"status\":\"" << (ok ? "ok" : "failed") << "\""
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
    if (proof.found) {
        out
            << ",\"depth\":" << proof.depth
            << ",\"solution\":\"" << json_escape(format_alg(proof.solution)) << "\"";
    } else {
        out << ",\"proved_no_solution_through\":" << c.max_depth;
    }
    out << ",\"nodes_by_depth\":[";
    for (size_t i = 0; i < proof.nodes_by_depth.size(); ++i) {
        if (i != 0) out << ",";
        out << proof.nodes_by_depth[i];
    }
    out << "]";
    if (gpu_stats != nullptr && gpu_stats->enabled) {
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
            << ",\"gpu_ida_ms\":" << gpu_stats->gpu_ida_ms
            << ",\"gpu_ida_batches\":" << gpu_stats->gpu_ida_batches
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
                << ",\"gpu_ms\":" << depth.gpu_ms
                << ",\"batches\":" << depth.batches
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
        const int gpu_prefix_depth = int_arg(argc, argv, "--gpu-prefix-depth", 0);
        const int gpu_prefix_batch_arg = int_arg(argc, argv, "--gpu-prefix-batch", 262144);
        const bool gpu_recursive_ida = has_arg(argc, argv, "--gpu-recursive-ida");
        const int gpu_recursive_depth = int_arg(argc, argv, "--gpu-recursive-depth", 6);
        const int gpu_recursive_batch_arg = int_arg(argc, argv, "--gpu-recursive-batch", 65536);
        if (gpu_prefix_depth < 0 || gpu_prefix_depth > 6) {
            throw std::runtime_error("--gpu-prefix-depth must be between 0 and 6");
        }
        if (gpu_prefix_batch_arg <= 0) {
            throw std::runtime_error("--gpu-prefix-batch must be positive");
        }
        if (gpu_recursive_ida && gpu_prefix_depth <= 0) {
            throw std::runtime_error("--gpu-recursive-ida requires --gpu-prefix-depth N");
        }
        if (gpu_recursive_depth < 1 || gpu_recursive_depth > kCandidateGpuIdaMaxSuffixDepth) {
            throw std::runtime_error("--gpu-recursive-depth must be between 1 and 12");
        }
        if (gpu_recursive_batch_arg <= 0) {
            throw std::runtime_error("--gpu-recursive-batch must be positive");
        }

        HeuristicSet heuristics;
        heuristics.vertex_pdb = !has_arg(argc, argv, "--no-vertex-pdb");
        heuristics.center_pdb = !has_arg(argc, argv, "--no-center-pdb");
        heuristics.center_pair_pdb = !has_arg(argc, argv, "--no-center-pair-pdb");

        IdaOptions options;
        options.move_ordering = !has_arg(argc, argv, "--no-move-ordering");

        const bool jsonl = has_arg(argc, argv, "--jsonl");
        std::unique_ptr<EdgePdb> loaded;
        const std::string pdb_path = arg_value(argc, argv, "--edge-pdb");
        uint64_t pdb_checksum = 0;
        if (!pdb_path.empty()) {
            loaded = std::make_unique<EdgePdb>(edge_pdb_load_auto(pdb_path));
            heuristics.edge_pdb = loaded.get();
            pdb_checksum = edge_pdb_checksum64(*loaded);
        }
        std::vector<std::unique_ptr<CenterBridgePdb>> center_bridges;
        const std::vector<std::string> center_bridge_paths = arg_values(argc, argv, "--center-bridge-pdb");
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

        std::unique_ptr<CandidateGpuScorer> gpu_prefix_scorer;
        std::vector<const CenterBridgePdb*> gpu_bridge_pdbs;
        if (gpu_prefix_depth > 0) {
            if (heuristics.edge_pdb == nullptr) {
                throw std::runtime_error("--gpu-prefix-depth requires --edge-pdb");
            }
            for (const auto& pdb : center_bridges) {
                gpu_bridge_pdbs.push_back(pdb.get());
            }
            gpu_prefix_scorer = std::make_unique<CandidateGpuScorer>(loaded.get(), gpu_bridge_pdbs);
            if (!gpu_prefix_scorer->available()) {
                throw std::runtime_error("CUDA scorer is not available for --gpu-prefix-depth");
            }
        }

        const std::vector<VerificationCase> cases = load_cases(cases_path);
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
                << ",\"gpu_prefix_depth\":" << gpu_prefix_depth
                << ",\"gpu_prefix_batch\":" << gpu_prefix_batch_arg
                << ",\"gpu_prefix_enabled\":" << (gpu_prefix_depth > 0 ? "true" : "false")
                << ",\"gpu_recursive_ida\":" << (gpu_recursive_ida ? "true" : "false")
                << ",\"gpu_recursive_depth\":" << gpu_recursive_depth
                << ",\"gpu_recursive_batch\":" << gpu_recursive_batch_arg;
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
            report << ",\"move_ordering\":" << (options.move_ordering ? "true" : "false") << "}}\n";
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
                << "gpu_prefix_depth=" << gpu_prefix_depth << "\n"
                << "gpu_prefix_batch=" << gpu_prefix_batch_arg << "\n"
                << "gpu_prefix_enabled=" << (gpu_prefix_depth > 0 ? "on" : "off") << "\n"
                << "gpu_recursive_ida=" << (gpu_recursive_ida ? "on" : "off") << "\n"
                << "gpu_recursive_depth=" << gpu_recursive_depth << "\n"
                << "gpu_recursive_batch=" << gpu_recursive_batch_arg << "\n";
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
            report << "move_ordering=" << (options.move_ordering ? "on" : "off") << "\n";
        }

        int passed = 0;
        int failed = 0;
        for (const VerificationCase& c : cases) {
            FtoState state = state_from_scramble(c.scramble);
            const StateSignature sig = signature_for(state);
            const int initial_h = admissible_heuristic(state, heuristics);

            const auto start = std::chrono::steady_clock::now();
            GpuPrefixProofStats gpu_stats;
            IdaProof proof;
            if (gpu_prefix_depth > 0) {
                gpu_stats.enabled = true;
                gpu_stats.prefix_depth = gpu_prefix_depth;
                gpu_stats.gpu_ida_enabled = gpu_recursive_ida;
                gpu_stats.gpu_ida_depth = gpu_recursive_depth;
                gpu_stats.gpu_ida_batch = static_cast<size_t>(gpu_recursive_batch_arg);
                std::vector<GpuPrefixNode> prefixes = generate_gpu_prefixes(state, gpu_prefix_depth);
                gpu_stats.prefixes = static_cast<uint64_t>(prefixes.size());
                score_gpu_prefixes(
                    prefixes,
                    heuristics,
                    gpu_bridge_pdbs,
                    *gpu_prefix_scorer,
                    static_cast<size_t>(gpu_prefix_batch_arg),
                    gpu_stats);
                proof = ida_search_gpu_prefix_filtered(
                    state,
                    c.max_depth,
                    heuristics,
                    options,
                    prefixes,
                    gpu_prefix_depth,
                    gpu_prefix_scorer.get(),
                    gpu_recursive_ida,
                    gpu_recursive_depth,
                    static_cast<size_t>(gpu_recursive_batch_arg),
                    gpu_stats);
            } else {
                proof = ida_search(state, c.max_depth, heuristics, options);
            }
            const auto end = std::chrono::steady_clock::now();
            const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count();

            bool ok = expectation_ok(c, proof);
            if (proof.found && !solution_solves(state, proof.solution)) ok = false;

            if (ok) {
                ++passed;
            } else {
                ++failed;
            }

            if (jsonl) {
                print_case_jsonl(report, c, proof, sig, initial_h, ms, ok, &gpu_stats);
            } else {
                print_case_text(report, c, proof, sig, initial_h, ms, ok, &gpu_stats);
            }
        }

        if (jsonl) {
            report
                << "{\"summary\":{\"total\":" << cases.size()
                << ",\"passed\":" << passed
                << ",\"failed\":" << failed
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"center_pair_pdb\":" << (heuristics.center_pair_pdb ? "true" : "false")
                << ",\"center_bridge_pdb\":" << (heuristics.center_bridge_pdb != nullptr ? "true" : "false")
                << ",\"center_bridge_pdb_count\":" << center_bridge_paths.size()
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false")
                << ",\"gpu_prefix_depth\":" << gpu_prefix_depth
                << ",\"gpu_prefix_batch\":" << gpu_prefix_batch_arg
                << ",\"gpu_prefix_enabled\":" << (gpu_prefix_depth > 0 ? "true" : "false")
                << ",\"gpu_recursive_ida\":" << (gpu_recursive_ida ? "true" : "false")
                << ",\"gpu_recursive_depth\":" << gpu_recursive_depth
                << ",\"gpu_recursive_batch\":" << gpu_recursive_batch_arg;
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
                << "}}\n";
        } else {
            report
                << "summary total=" << cases.size()
                << " passed=" << passed
                << " failed=" << failed
                << " vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off")
                << " center_pdb=" << (heuristics.center_pdb ? "on" : "off")
                << " center_pair_pdb=" << (heuristics.center_pair_pdb ? "on" : "off")
                << " center_bridge_pdb=" << (heuristics.center_bridge_pdb != nullptr ? "on" : "off")
                << " center_bridge_pdb_count=" << center_bridge_paths.size()
                << " edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off")
                << " gpu_prefix_depth=" << gpu_prefix_depth
                << " gpu_prefix_batch=" << gpu_prefix_batch_arg
                << " gpu_prefix_enabled=" << (gpu_prefix_depth > 0 ? "on" : "off")
                << " gpu_recursive_ida=" << (gpu_recursive_ida ? "on" : "off")
                << " gpu_recursive_depth=" << gpu_recursive_depth
                << " gpu_recursive_batch=" << gpu_recursive_batch_arg
                << " center_bridge_pdb_checksum64="
                << (heuristics.center_bridge_pdb != nullptr
                    ? center_bridge_pdb_checksum64_hex(center_bridge_checksum)
                    : "none")
                << " edge_pdb_checksum64="
                << (heuristics.edge_pdb != nullptr ? edge_pdb_checksum64_hex(pdb_checksum) : "none")
                << " move_ordering=" << (options.move_ordering ? "on" : "off")
                << "\n";
        }

        const std::string report_text = report.str();
        if (!proof_out_path.empty()) {
            const std::filesystem::path out_path(proof_out_path);
            if (out_path.has_parent_path()) {
                std::filesystem::create_directories(out_path.parent_path());
            }
            std::ofstream out(proof_out_path, std::ios::binary);
            if (!out) throw std::runtime_error("could not write proof report: " + proof_out_path);
            out.write(report_text.data(), static_cast<std::streamsize>(report_text.size()));
        }
        std::cout << report_text;

        return failed == 0 ? 0 : 5;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
