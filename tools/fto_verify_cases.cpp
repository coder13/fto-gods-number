#include <chrono>
#include <fstream>
#include <iostream>
#include <memory>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include "fto/alg.h"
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

bool has_arg(int argc, char** argv, const std::string& key) {
    for (int i = 1; i < argc; ++i) {
        if (argv[i] == key) return true;
    }
    return false;
}

void print_usage() {
    std::cout
        << "fto_verify_cases --cases tests\\cases\\shallow_cases.txt [--edge-pdb path]\n"
        << "                 [--no-vertex-pdb] [--no-center-pdb] [--no-move-ordering] [--jsonl]\n\n"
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

void print_case_text(
    const VerificationCase& c,
    const IdaProof& proof,
    const StateSignature& sig,
    int initial_h,
    long long time_ms,
    bool ok) {

    std::cout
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
        std::cout << " expect_depth=" << *c.expect_depth;
    }
    if (c.expect_no_solution_through.has_value()) {
        std::cout << " expect_no_solution_through=" << *c.expect_no_solution_through;
    }
    if (proof.found) {
        std::cout
            << " depth=" << proof.depth
            << " solution=" << text_quote(format_alg(proof.solution));
    } else {
        std::cout << " proved_no_solution_through=" << c.max_depth;
    }

    std::cout
        << " nodes_by_depth=" << text_quote(nodes_by_depth_csv(proof.nodes_by_depth))
        << " scramble=" << text_quote(c.scramble)
        << "\n";
}

void print_case_jsonl(
    const VerificationCase& c,
    const IdaProof& proof,
    const StateSignature& sig,
    int initial_h,
    long long time_ms,
    bool ok) {

    std::cout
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
        std::cout << ",\"expect_depth\":" << *c.expect_depth;
    }
    if (c.expect_no_solution_through.has_value()) {
        std::cout << ",\"expect_no_solution_through\":" << *c.expect_no_solution_through;
    }
    if (proof.found) {
        std::cout
            << ",\"depth\":" << proof.depth
            << ",\"solution\":\"" << json_escape(format_alg(proof.solution)) << "\"";
    } else {
        std::cout << ",\"proved_no_solution_through\":" << c.max_depth;
    }
    std::cout << ",\"nodes_by_depth\":[";
    for (size_t i = 0; i < proof.nodes_by_depth.size(); ++i) {
        if (i != 0) std::cout << ",";
        std::cout << proof.nodes_by_depth[i];
    }
    std::cout << "]}\n";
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

        HeuristicSet heuristics;
        heuristics.vertex_pdb = !has_arg(argc, argv, "--no-vertex-pdb");
        heuristics.center_pdb = !has_arg(argc, argv, "--no-center-pdb");

        IdaOptions options;
        options.move_ordering = !has_arg(argc, argv, "--no-move-ordering");

        std::unique_ptr<EdgePdb> loaded;
        const std::string pdb_path = arg_value(argc, argv, "--edge-pdb");
        if (!pdb_path.empty()) {
            loaded = std::make_unique<EdgePdb>(edge_pdb_load_auto(pdb_path));
            heuristics.edge_pdb = loaded.get();
        }

        const bool jsonl = has_arg(argc, argv, "--jsonl");
        const std::vector<VerificationCase> cases = load_cases(cases_path);

        int passed = 0;
        int failed = 0;
        for (const VerificationCase& c : cases) {
            FtoState state = state_from_scramble(c.scramble);
            const StateSignature sig = signature_for(state);
            const int initial_h = admissible_heuristic(state, heuristics);

            const auto start = std::chrono::steady_clock::now();
            IdaProof proof = ida_search(state, c.max_depth, heuristics, options);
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
                print_case_jsonl(c, proof, sig, initial_h, ms, ok);
            } else {
                print_case_text(c, proof, sig, initial_h, ms, ok);
            }
        }

        if (jsonl) {
            std::cout
                << "{\"summary\":{\"total\":" << cases.size()
                << ",\"passed\":" << passed
                << ",\"failed\":" << failed
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false")
                << ",\"move_ordering\":" << (options.move_ordering ? "true" : "false")
                << "}}\n";
        } else {
            std::cout
                << "summary total=" << cases.size()
                << " passed=" << passed
                << " failed=" << failed
                << " vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off")
                << " center_pdb=" << (heuristics.center_pdb ? "on" : "off")
                << " edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off")
                << " move_ordering=" << (options.move_ordering ? "on" : "off")
                << "\n";
        }

        return failed == 0 ? 0 : 5;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
