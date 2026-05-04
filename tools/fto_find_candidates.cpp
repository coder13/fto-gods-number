#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <optional>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

#include "fto/alg.h"
#include "fto/ida.h"
#include "fto/pdb.h"
#include "fto/rank.h"

using namespace fto;

namespace {

struct StateSignature {
    uint64_t edge_rank = 0;
    uint32_t vertex_raw_rank = 0;
    std::array<uint32_t, 2> center_ranks{};
};

struct Candidate {
    std::string name;
    std::vector<Move> scramble;
    StateSignature signature;
    int initial_h = 0;
    int edge_h = -1;
    int vertex_h = -1;
    int center_h = -1;
    int sample_index = 0;
    IdaProof proof;
    bool proof_ran = false;
    long long proof_time_ms = 0;
};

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

int int_arg(int argc, char** argv, const std::string& key, int fallback) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return fallback;
    return std::stoi(value);
}

uint64_t uint64_arg(int argc, char** argv, const std::string& key, uint64_t fallback) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return fallback;
    return static_cast<uint64_t>(std::stoull(value));
}

void print_usage() {
    std::cout
        << "fto_find_candidates [--samples N] [--scramble-length N] [--keep N] [--seed N]\n"
        << "                    [--prove-max-depth N] [--edge-pdb path]\n"
        << "                    [--no-vertex-pdb] [--no-center-pdb]\n"
        << "                    [--no-move-ordering] [--jsonl]\n\n"
        << "Ranks random states by admissible lower bound and prints verifier-ready case lines.\n";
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

std::string quote(const std::string& value) {
    return "\"" + json_escape(value) + "\"";
}

StateSignature signature_for(const FtoState& state) {
    StateSignature sig;
    sig.edge_rank = rank_edges_even_12(state.edge_perm);
    sig.vertex_raw_rank = rank_vertices_raw(state);
    sig.center_ranks = rank_regular_centers(state);
    return sig;
}

std::string signature_key(const StateSignature& sig) {
    std::ostringstream out;
    out << sig.edge_rank << '|'
        << sig.vertex_raw_rank << '|'
        << sig.center_ranks[0] << '|'
        << sig.center_ranks[1];
    return out.str();
}

std::vector<Move> random_scramble(std::mt19937_64& rng, int length) {
    std::vector<Move> out;
    out.reserve(static_cast<size_t>(length));
    std::uniform_int_distribution<int> face_dist(0, kNumFaces - 1);
    std::uniform_int_distribution<int> dir_dist(0, 1);
    int last_face = -1;

    for (int i = 0; i < length; ++i) {
        int face = face_dist(rng);
        while (face == last_face) {
            face = face_dist(rng);
        }
        const bool prime = dir_dist(rng) != 0;
        out.push_back(make_move(face, prime));
        last_face = face;
    }
    return out;
}

FtoState state_from_scramble(const std::vector<Move>& scramble) {
    FtoState state = FtoState::solved();
    for (Move move : scramble) apply_move(state, move);
    return state;
}

bool candidate_better(const Candidate& a, const Candidate& b) {
    if (a.initial_h != b.initial_h) return a.initial_h > b.initial_h;
    if (a.center_h != b.center_h) return a.center_h > b.center_h;
    if (a.vertex_h != b.vertex_h) return a.vertex_h > b.vertex_h;
    if (a.edge_h != b.edge_h) return a.edge_h > b.edge_h;
    return a.sample_index < b.sample_index;
}

std::string lower_bound_case_line(const Candidate& c, int bound_depth) {
    if (bound_depth < 0) return "";
    std::ostringstream out;
    out << c.name << '|' << bound_depth << "||" << bound_depth << '|'
        << format_alg(c.scramble);
    return out.str();
}

std::string exact_case_line(const Candidate& c) {
    if (!c.proof_ran || !c.proof.found) return "";
    std::ostringstream out;
    out << c.name << '|' << c.proof.depth << '|' << c.proof.depth << "||"
        << format_alg(c.scramble);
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

bool solution_solves(const FtoState& start, const std::vector<Move>& solution) {
    FtoState state = start;
    for (Move move : solution) apply_move(state, move);
    return state.is_solved();
}

void print_candidate_text(const Candidate& c, int rank, int prove_max_depth) {
    const std::string scramble = format_alg(c.scramble);
    const int heuristic_bound = c.initial_h > 0 ? c.initial_h - 1 : -1;
    const int proved_bound = c.proof_ran && !c.proof.found ?
        std::max(heuristic_bound, prove_max_depth) : heuristic_bound;
    const std::string lower_case = lower_bound_case_line(c, proved_bound);
    const std::string exact_case = exact_case_line(c);

    std::cout
        << "candidate rank=" << rank
        << " name=" << quote(c.name)
        << " sample=" << c.sample_index
        << " initial_h=" << c.initial_h
        << " vertex_h=" << c.vertex_h
        << " center_h=" << c.center_h
        << " edge_h=" << c.edge_h
        << " heuristic_no_solution_through=" << heuristic_bound
        << " edge_rank=" << c.signature.edge_rank
        << " vertex_raw_rank=" << c.signature.vertex_raw_rank
        << " center_ranks=" << c.signature.center_ranks[0] << "," << c.signature.center_ranks[1]
        << " scramble=" << quote(scramble);

    if (c.proof_ran) {
        std::cout
            << " proof_found=" << (c.proof.found ? "yes" : "no")
            << " proof_nodes=" << c.proof.nodes
            << " proof_time_ms=" << c.proof_time_ms
            << " proof_nodes_by_depth=" << quote(nodes_by_depth_csv(c.proof.nodes_by_depth));
        if (c.proof.found) {
            std::cout
                << " proof_depth=" << c.proof.depth
                << " proof_solution=" << quote(format_alg(c.proof.solution));
        } else {
            std::cout << " proved_no_solution_through=" << prove_max_depth;
        }
    }

    if (!lower_case.empty()) std::cout << " lower_bound_case=" << quote(lower_case);
    if (!exact_case.empty()) std::cout << " exact_case=" << quote(exact_case);
    std::cout << "\n";
}

void print_candidate_jsonl(const Candidate& c, int rank, int prove_max_depth) {
    const std::string scramble = format_alg(c.scramble);
    const int heuristic_bound = c.initial_h > 0 ? c.initial_h - 1 : -1;
    const int proved_bound = c.proof_ran && !c.proof.found ?
        std::max(heuristic_bound, prove_max_depth) : heuristic_bound;
    const std::string lower_case = lower_bound_case_line(c, proved_bound);
    const std::string exact_case = exact_case_line(c);

    std::cout
        << "{\"rank\":" << rank
        << ",\"name\":\"" << json_escape(c.name) << "\""
        << ",\"sample\":" << c.sample_index
        << ",\"scramble\":\"" << json_escape(scramble) << "\""
        << ",\"initial_h\":" << c.initial_h
        << ",\"vertex_h\":" << c.vertex_h
        << ",\"center_h\":" << c.center_h
        << ",\"edge_h\":" << c.edge_h
        << ",\"heuristic_no_solution_through\":" << heuristic_bound
        << ",\"edge_rank\":" << c.signature.edge_rank
        << ",\"vertex_raw_rank\":" << c.signature.vertex_raw_rank
        << ",\"center_ranks\":[" << c.signature.center_ranks[0] << "," << c.signature.center_ranks[1] << "]";

    if (c.proof_ran) {
        std::cout
            << ",\"proof_found\":" << (c.proof.found ? "true" : "false")
            << ",\"proof_nodes\":" << c.proof.nodes
            << ",\"proof_time_ms\":" << c.proof_time_ms
            << ",\"proof_nodes_by_depth\":[";
        for (size_t i = 0; i < c.proof.nodes_by_depth.size(); ++i) {
            if (i != 0) std::cout << ",";
            std::cout << c.proof.nodes_by_depth[i];
        }
        std::cout << "]";
        if (c.proof.found) {
            std::cout
                << ",\"proof_depth\":" << c.proof.depth
                << ",\"proof_solution\":\"" << json_escape(format_alg(c.proof.solution)) << "\"";
        } else {
            std::cout << ",\"proved_no_solution_through\":" << prove_max_depth;
        }
    }

    if (!lower_case.empty()) {
        std::cout << ",\"lower_bound_case\":\"" << json_escape(lower_case) << "\"";
    }
    if (!exact_case.empty()) {
        std::cout << ",\"exact_case\":\"" << json_escape(exact_case) << "\"";
    }
    std::cout << "}\n";
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const int samples = int_arg(argc, argv, "--samples", 1000);
        const int scramble_length = int_arg(argc, argv, "--scramble-length", 30);
        const int keep = int_arg(argc, argv, "--keep", 10);
        const int prove_max_depth = int_arg(argc, argv, "--prove-max-depth", -1);
        const uint64_t seed = uint64_arg(argc, argv, "--seed", 20260504ull);
        const bool jsonl = has_arg(argc, argv, "--jsonl");

        if (samples <= 0) throw std::runtime_error("--samples must be positive");
        if (scramble_length < 0) throw std::runtime_error("--scramble-length must be nonnegative");
        if (keep <= 0) throw std::runtime_error("--keep must be positive");
        if (prove_max_depth < -1) throw std::runtime_error("--prove-max-depth must be -1 or nonnegative");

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

        std::mt19937_64 rng(seed);
        std::unordered_set<std::string> seen;
        seen.reserve(static_cast<size_t>(samples * 2));
        std::vector<Candidate> top;
        top.reserve(static_cast<size_t>(keep));
        int unique_states = 0;

        for (int sample = 0; sample < samples; ++sample) {
            std::vector<Move> scramble = random_scramble(rng, scramble_length);
            FtoState state = state_from_scramble(scramble);
            StateSignature sig = signature_for(state);
            const std::string key = signature_key(sig);
            if (!seen.insert(key).second) continue;
            ++unique_states;

            Candidate c;
            c.name = "candidate_" + std::to_string(sample);
            c.scramble = std::move(scramble);
            c.signature = sig;
            c.sample_index = sample;
            c.initial_h = admissible_heuristic(state, heuristics);
            if (heuristics.vertex_pdb) c.vertex_h = vertex_pdb_distance(state);
            if (heuristics.center_pdb) c.center_h = center_pdb_distance(state);
            if (heuristics.edge_pdb != nullptr && heuristics.edge_pdb->is_set(sig.edge_rank)) {
                c.edge_h = static_cast<int>(heuristics.edge_pdb->get(sig.edge_rank));
            }

            top.push_back(std::move(c));
            std::sort(top.begin(), top.end(), candidate_better);
            if (static_cast<int>(top.size()) > keep) {
                top.pop_back();
            }
        }

        std::sort(top.begin(), top.end(), candidate_better);

        if (prove_max_depth >= 0) {
            for (Candidate& c : top) {
                const FtoState state = state_from_scramble(c.scramble);
                const auto start = std::chrono::steady_clock::now();
                c.proof = ida_search(state, prove_max_depth, heuristics, options);
                const auto end = std::chrono::steady_clock::now();
                c.proof_time_ms = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count();
                c.proof_ran = true;
                if (c.proof.found && !solution_solves(state, c.proof.solution)) {
                    throw std::runtime_error("IDA* returned a non-solving candidate solution");
                }
            }
            std::sort(top.begin(), top.end(), [](const Candidate& a, const Candidate& b) {
                const int a_score = a.proof_ran && !a.proof.found ? 1000000 + a.initial_h :
                                    (a.proof.found ? a.proof.depth : a.initial_h);
                const int b_score = b.proof_ran && !b.proof.found ? 1000000 + b.initial_h :
                                    (b.proof.found ? b.proof.depth : b.initial_h);
                if (a_score != b_score) return a_score > b_score;
                return candidate_better(a, b);
            });
        }

        for (size_t i = 0; i < top.size(); ++i) {
            if (jsonl) {
                print_candidate_jsonl(top[i], static_cast<int>(i + 1), prove_max_depth);
            } else {
                print_candidate_text(top[i], static_cast<int>(i + 1), prove_max_depth);
            }
        }

        if (jsonl) {
            std::cout
                << "{\"summary\":{\"samples\":" << samples
                << ",\"unique_states\":" << unique_states
                << ",\"kept\":" << top.size()
                << ",\"scramble_length\":" << scramble_length
                << ",\"seed\":" << seed
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false")
                << ",\"move_ordering\":" << (options.move_ordering ? "true" : "false")
                << "}}\n";
        } else {
            std::cout
                << "summary samples=" << samples
                << " unique_states=" << unique_states
                << " kept=" << top.size()
                << " scramble_length=" << scramble_length
                << " seed=" << seed
                << " vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off")
                << " center_pdb=" << (heuristics.center_pdb ? "on" : "off")
                << " edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off")
                << " move_ordering=" << (options.move_ordering ? "on" : "off")
                << "\n";
        }

        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
