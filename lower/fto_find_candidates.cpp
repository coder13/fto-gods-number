#include <algorithm>
#include <array>
#include <chrono>
#include <climits>
#include <cstdint>
#include <filesystem>
#include <fstream>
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
#include "fto/candidate_score.h"
#include "fto/center_bridge.h"
#include "fto/ida.h"
#include "fto/pdb.h"
#include "fto/rank.h"

using namespace fto;

namespace {

struct StateSignature {
    uint64_t edge_rank = 0;
    uint64_t center_bridge_rank = UINT64_MAX;
    std::vector<uint32_t> center_bridge_ranks;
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
    int center0_h = -1;
    int center1_h = -1;
    int center_pair_h = -1;
    int center_bridge_h = -1;
    int center_bridge_pressure = -1;
    std::vector<uint8_t> center_bridge_distances;
    int orbit_conflict_score = -1;
    int orbit_best_child_h = -1;
    int orbit_escape_moves = -1;
    int orbit_stagnating_moves = -1;
    int orbit_conflict_moves = -1;
    int orbit_multi_improve_moves = -1;
    int orbit_legal_moves = -1;
    bool macro_applied = false;
    std::string macro_source;
    int macro_length = 0;
    int sample_index = 0;
    IdaProof proof;
    bool proof_ran = false;
    long long proof_time_ms = 0;
};

struct CandidateDraft {
    Candidate candidate;
    FtoState state;
};

struct ActiveWalk {
    Candidate candidate;
    FtoState state;
};

struct RankWalkCpuScore {
    int sample_index = 0;
    uint32_t vertex_raw_rank = 0;
    std::array<uint32_t, 2> center_ranks{};
    int initial_h = 0;
    int vertex_h = -1;
    int center_h = -1;
    int center0_h = -1;
    int center1_h = -1;
    int center_pair_h = -1;
};

struct GpuProjectionCandidate {
    int index = 0;
    int initial_h = 0;
    int bridge_h = -1;
    int bridge_pressure = -1;
    int edge_h = -1;
};

struct BeamMoveSequence {
    std::array<uint8_t, 3> moves{};
    int length = 0;
};

struct SearchMacro {
    std::vector<Move> sequence;
    std::string source;
};

struct ScoringStats {
    uint64_t bridge_lookups_cpu = 0;
    uint64_t bridge_lookups_gpu = 0;
    uint64_t bridge_skipped_by_stage = 0;
    uint64_t gpu_batches = 0;
    uint64_t gpu_rank_mutation_candidates = 0;
    uint64_t gpu_rank_prefix_mutations = 0;
    uint64_t gpu_rank_mutation_window_ms = 0;
    uint64_t gpu_rank_mutation_wait_ms = 0;
    uint64_t beam_requested_children = 0;
    uint64_t beam_duplicate_children_skipped = 0;
    uint64_t orbit_conflict_scored = 0;
    uint64_t orbit_conflict_child_scores = 0;
    uint64_t macro_mutation_attempts = 0;
    uint64_t macro_mutation_candidates = 0;
    uint64_t macro_mutation_skipped_boundary = 0;
};

constexpr int kMaxUniqueAppendMoves = (kNumFaces - 1) * 2;
constexpr int kMaxBeamExpandDepth = 3;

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

int competitive_floor(const std::vector<Candidate>& top, int keep) {
    if (static_cast<int>(top.size()) < keep || top.empty()) return INT_MIN;
    return top.back().initial_h;
}

void print_usage() {
    std::cout
        << "fto_find_candidates [--samples N] [--scramble-length N] [--keep N] [--seed N]\n"
        << "                    [--mode random|hill-climb|gpu-rank-walk|gpu-rank-beam|edge-frontier|center-bridge-frontier]\n"
        << "                    [--restarts N] [--active-walks N] [--steps N] [--neighbors-per-step N]\n"
        << "                    [--gpu-target-batch N] [--gpu-prefilter-factor N]\n"
        << "                    [--target-edge-depth N] [--target-center-bridge-depth N]\n"
        << "                    [--prove-max-depth N] [--edge-pdb path]\n"
        << "                    [--center-bridge-pdb path]... \n"
        << "                    [--diversity none|edge|center|bridge|edge-center|edge-bridge|center-bridge]\n"
        << "                    [--no-vertex-pdb] [--no-center-pdb] [--no-center-pair-pdb]\n"
        << "                    [--gpu-score-batch N] [--gpu-progress] [--beam-unique-moves]\n"
        << "                    [--beam-expand-depth 1|2|3]\n"
        << "                    [--orbit-conflict-scoring]\n"
        << "                    [--macro-file path]... [--macro-mutation-rate 0..100]\n"
        << "                    [--no-staged-scoring]\n"
        << "                    [--no-move-ordering] [--no-commutation-pruning]\n"
        << "                    [--jsonl] [--candidates-out path]\n"
        << "                    [--progress-every N] [--progress-log path]\n\n"
        << "Ranks states by admissible lower bound and prints verifier-ready case lines.\n";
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

std::optional<std::string> json_string_field(const std::string& line, const std::string& field) {
    const std::string needle = "\"" + field + "\"";
    const size_t key_pos = line.find(needle);
    if (key_pos == std::string::npos) return std::nullopt;
    const size_t colon_pos = line.find(':', key_pos + needle.size());
    if (colon_pos == std::string::npos) return std::nullopt;
    const size_t quote_pos = line.find('"', colon_pos + 1);
    if (quote_pos == std::string::npos) return std::nullopt;

    std::string out;
    bool escaping = false;
    for (size_t i = quote_pos + 1; i < line.size(); ++i) {
        const char ch = line[i];
        if (escaping) {
            switch (ch) {
            case '"': out.push_back('"'); break;
            case '\\': out.push_back('\\'); break;
            case 'n': out.push_back('\n'); break;
            case 'r': out.push_back('\r'); break;
            case 't': out.push_back('\t'); break;
            default: out.push_back(ch); break;
            }
            escaping = false;
            continue;
        }
        if (ch == '\\') {
            escaping = true;
            continue;
        }
        if (ch == '"') return out;
        out.push_back(ch);
    }
    return std::nullopt;
}

std::vector<SearchMacro> load_search_macros(const std::vector<std::string>& paths) {
    std::vector<SearchMacro> macros;
    std::unordered_set<std::string> seen;
    for (const std::string& path : paths) {
        std::ifstream in(path);
        if (!in) throw std::runtime_error("could not read macro file: " + path);
        std::string line;
        int line_number = 0;
        while (std::getline(in, line)) {
            ++line_number;
            const std::optional<std::string> sequence_text = json_string_field(line, "sequence");
            if (!sequence_text || sequence_text->empty()) continue;
            std::vector<Move> sequence = parse_alg(*sequence_text);
            if (sequence.empty()) continue;
            const std::string key = format_alg(sequence);
            if (!seen.insert(key).second) continue;
            macros.push_back(SearchMacro{
                std::move(sequence),
                path + ":" + std::to_string(line_number)});
        }
    }
    return macros;
}

StateSignature signature_for(const FtoState& state, const HeuristicSet& heuristics) {
    StateSignature sig;
    sig.edge_rank = rank_edges_even_12(state.edge_perm);
    sig.vertex_raw_rank = rank_vertices_raw(state);
    sig.center_ranks = rank_regular_centers(state);
    if (heuristics.center_bridge_pdb != nullptr) {
        const uint32_t rank = static_cast<uint32_t>(
            rank_center_bridge_projection(state, heuristics.center_bridge_pdb->spec()));
        sig.center_bridge_rank = rank;
        sig.center_bridge_ranks.push_back(rank);
    }
    return sig;
}

int center_bridge_stack_distance_and_signature(
    const FtoState& state,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs,
    StateSignature& sig,
    std::vector<uint8_t>& distances,
    int& pressure) {
    int h = -1;
    pressure = 0;
    sig.center_bridge_ranks.clear();
    distances.clear();
    for (const CenterBridgePdb* pdb : bridge_pdbs) {
        if (pdb == nullptr) continue;
        const uint64_t rank64 = rank_center_bridge_projection(state, pdb->spec());
        sig.center_bridge_ranks.push_back(static_cast<uint32_t>(rank64));
        if (pdb->is_set(rank64)) {
            const uint8_t distance = pdb->get(rank64);
            distances.push_back(distance);
            pressure += static_cast<int>(distance);
            h = std::max(h, static_cast<int>(distance));
        } else {
            distances.push_back(0xFFu);
        }
    }
    if (!sig.center_bridge_ranks.empty()) {
        sig.center_bridge_rank = sig.center_bridge_ranks.front();
    }
    if (distances.empty()) pressure = -1;
    return h;
}

struct OrbitScoreFields {
    int h = 0;
    int edge_h = -1;
    int vertex_h = -1;
    int center_h = -1;
    int center0_h = -1;
    int center1_h = -1;
    int center_pair_h = -1;
    int center_bridge_h = -1;
    int center_bridge_pressure = -1;
};

struct OrbitConflictMetrics {
    int score = -1;
    int best_child_h = -1;
    int escape_moves = 0;
    int stagnating_moves = 0;
    int conflict_moves = 0;
    int multi_improve_moves = 0;
    int legal_moves = 0;
};

OrbitScoreFields orbit_score_fields(
    const FtoState& state,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs) {
    OrbitScoreFields out;
    if (heuristics.edge_pdb != nullptr) {
        const uint64_t edge_rank = rank_edges_even_12(state.edge_perm);
        if (heuristics.edge_pdb->is_set(edge_rank)) {
            out.edge_h = static_cast<int>(heuristics.edge_pdb->get(edge_rank));
            out.h = std::max(out.h, out.edge_h);
        }
    }
    if (heuristics.vertex_pdb) {
        out.vertex_h = vertex_pdb_distance(state);
        out.h = std::max(out.h, out.vertex_h);
    }
    if (heuristics.center_pdb) {
        const auto center_distances = center_orbit_pdb_distances(state);
        out.center0_h = center_distances[0];
        out.center1_h = center_distances[1];
        out.center_h = std::max(out.center0_h, out.center1_h);
        out.h = std::max(out.h, out.center_h);
    }
    if (heuristics.center_pair_pdb) {
        out.center_pair_h = center_pair_pdb_distance(state);
        out.h = std::max(out.h, out.center_pair_h);
    }
    if (heuristics.center_bridge_pdb != nullptr || !bridge_pdbs.empty()) {
        StateSignature sig;
        std::vector<uint8_t> distances;
        out.center_bridge_h = center_bridge_stack_distance_and_signature(
            state,
            bridge_pdbs,
            sig,
            distances,
            out.center_bridge_pressure);
        out.h = std::max(out.h, out.center_bridge_h);
    }
    return out;
}

bool improves(int parent, int child) {
    return parent >= 0 && child >= 0 && child < parent;
}

bool worsens(int parent, int child) {
    return parent >= 0 && child >= 0 && child > parent;
}

OrbitConflictMetrics compute_orbit_conflict(
    const FtoState& state,
    const std::vector<Move>& scramble,
    const OrbitScoreFields& parent,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs) {
    OrbitConflictMetrics metrics;
    int best_child_h = INT_MAX;
    const int last_face = scramble.empty() ? -1 : move_face(scramble.back());

    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        if (move_face(move) == last_face) continue;

        FtoState child = state;
        apply_move(child, move);
        const OrbitScoreFields child_score = orbit_score_fields(child, heuristics, bridge_pdbs);
        ++metrics.legal_moves;
        best_child_h = std::min(best_child_h, child_score.h);

        if (child_score.h < parent.h) {
            ++metrics.escape_moves;
        } else {
            ++metrics.stagnating_moves;
        }

        const bool edge_improves = improves(parent.edge_h, child_score.edge_h);
        const bool edge_worsens = worsens(parent.edge_h, child_score.edge_h);
        const bool center_improves =
            improves(parent.center0_h, child_score.center0_h) ||
            improves(parent.center1_h, child_score.center1_h) ||
            improves(parent.center_pair_h, child_score.center_pair_h) ||
            improves(parent.center_bridge_h, child_score.center_bridge_h);
        const bool center_worsens =
            worsens(parent.center0_h, child_score.center0_h) ||
            worsens(parent.center1_h, child_score.center1_h) ||
            worsens(parent.center_pair_h, child_score.center_pair_h) ||
            worsens(parent.center_bridge_h, child_score.center_bridge_h);

        if ((edge_improves && center_worsens) || (center_improves && edge_worsens)) {
            ++metrics.conflict_moves;
        }

        int improved_fields = 0;
        if (edge_improves) ++improved_fields;
        if (improves(parent.vertex_h, child_score.vertex_h)) ++improved_fields;
        if (improves(parent.center0_h, child_score.center0_h)) ++improved_fields;
        if (improves(parent.center1_h, child_score.center1_h)) ++improved_fields;
        if (improves(parent.center_pair_h, child_score.center_pair_h)) ++improved_fields;
        if (improves(parent.center_bridge_h, child_score.center_bridge_h)) ++improved_fields;
        if (improved_fields >= 2) ++metrics.multi_improve_moves;
    }

    if (metrics.legal_moves > 0) {
        metrics.best_child_h = best_child_h;
        metrics.score =
            metrics.best_child_h * 32 +
            metrics.stagnating_moves * 4 +
            metrics.conflict_moves * 6 -
            metrics.escape_moves * 8 -
            metrics.multi_improve_moves * 3;
    }
    return metrics;
}

void apply_orbit_conflict_metrics(
    Candidate& candidate,
    const FtoState& state,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs,
    ScoringStats& scoring_stats) {
    OrbitScoreFields parent;
    parent.h = candidate.initial_h;
    parent.edge_h = candidate.edge_h;
    parent.vertex_h = candidate.vertex_h;
    parent.center_h = candidate.center_h;
    parent.center0_h = candidate.center0_h;
    parent.center1_h = candidate.center1_h;
    parent.center_pair_h = candidate.center_pair_h;
    parent.center_bridge_h = candidate.center_bridge_h;
    parent.center_bridge_pressure = candidate.center_bridge_pressure;

    const OrbitConflictMetrics metrics = compute_orbit_conflict(
        state,
        candidate.scramble,
        parent,
        heuristics,
        bridge_pdbs);
    candidate.orbit_conflict_score = metrics.score;
    candidate.orbit_best_child_h = metrics.best_child_h;
    candidate.orbit_escape_moves = metrics.escape_moves;
    candidate.orbit_stagnating_moves = metrics.stagnating_moves;
    candidate.orbit_conflict_moves = metrics.conflict_moves;
    candidate.orbit_multi_improve_moves = metrics.multi_improve_moves;
    candidate.orbit_legal_moves = metrics.legal_moves;
    ++scoring_stats.orbit_conflict_scored;
    scoring_stats.orbit_conflict_child_scores += static_cast<uint64_t>(metrics.legal_moves);
}

std::string signature_key(const StateSignature& sig) {
    std::ostringstream out;
    out << sig.edge_rank << '|'
        << sig.vertex_raw_rank << '|'
        << sig.center_ranks[0] << '|'
        << sig.center_ranks[1];
    return out.str();
}

std::string diversity_key(const Candidate& c, const std::string& mode) {
    if (mode == "none") return "";
    std::ostringstream out;
    auto write_bridge_key = [&]() {
        if (!c.signature.center_bridge_ranks.empty()) {
            for (size_t i = 0; i < c.signature.center_bridge_ranks.size(); ++i) {
                if (i != 0) out << ',';
                out << c.signature.center_bridge_ranks[i];
            }
        } else {
            out << c.signature.center_bridge_rank;
        }
    };
    if (mode == "edge") {
        out << c.signature.edge_rank;
    } else if (mode == "center") {
        out << c.signature.center_ranks[0] << '|' << c.signature.center_ranks[1];
    } else if (mode == "bridge") {
        write_bridge_key();
    } else if (mode == "edge-center") {
        out << c.signature.edge_rank << '|'
            << c.signature.center_ranks[0] << '|'
            << c.signature.center_ranks[1];
    } else if (mode == "edge-bridge") {
        out << c.signature.edge_rank << '|';
        write_bridge_key();
    } else if (mode == "center-bridge") {
        out << c.signature.center_ranks[0] << '|'
            << c.signature.center_ranks[1] << '|';
        write_bridge_key();
    } else {
        throw std::runtime_error("unknown diversity mode");
    }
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

Move random_move_avoiding_neighbors(
    std::mt19937_64& rng,
    int prev_face,
    int next_face,
    Move current) {
    std::uniform_int_distribution<int> face_dist(0, kNumFaces - 1);
    std::uniform_int_distribution<int> dir_dist(0, 1);
    while (true) {
        const int face = face_dist(rng);
        if (face == prev_face || face == next_face) continue;
        const Move move = make_move(face, dir_dist(rng) != 0);
        if (move == current) continue;
        return move;
    }
}

std::vector<Move> mutated_scramble(std::mt19937_64& rng, const std::vector<Move>& scramble) {
    if (scramble.empty()) return scramble;
    std::vector<Move> out = scramble;
    std::uniform_int_distribution<int> pos_dist(0, static_cast<int>(out.size()) - 1);
    const int pos = pos_dist(rng);
    const int prev_face = pos > 0 ? move_face(out[static_cast<size_t>(pos - 1)]) : -1;
    const int next_face = pos + 1 < static_cast<int>(out.size())
        ? move_face(out[static_cast<size_t>(pos + 1)])
        : -1;
    out[static_cast<size_t>(pos)] = random_move_avoiding_neighbors(
        rng,
        prev_face,
        next_face,
        out[static_cast<size_t>(pos)]);
    return out;
}

bool macro_boundary_ok(const std::vector<Move>& scramble, const SearchMacro& macro) {
    if (macro.sequence.empty()) return false;
    if (scramble.empty()) return true;
    return move_face(scramble.back()) != move_face(macro.sequence.front());
}

const SearchMacro* choose_macro(
    std::mt19937_64& rng,
    const std::vector<SearchMacro>& macros,
    const std::vector<Move>& scramble,
    ScoringStats& scoring_stats) {
    if (macros.empty()) return nullptr;
    std::uniform_int_distribution<size_t> dist(0, macros.size() - 1);
    const int attempts = std::min<int>(32, static_cast<int>(macros.size()));
    for (int attempt = 0; attempt < attempts; ++attempt) {
        const SearchMacro& macro = macros[dist(rng)];
        if (macro_boundary_ok(scramble, macro)) return &macro;
    }
    ++scoring_stats.macro_mutation_skipped_boundary;
    return nullptr;
}

bool should_use_macro(
    std::mt19937_64& rng,
    int macro_mutation_rate,
    const std::vector<SearchMacro>& macros) {
    if (macro_mutation_rate <= 0 || macros.empty()) return false;
    std::uniform_int_distribution<int> dist(1, 100);
    return dist(rng) <= macro_mutation_rate;
}

std::vector<Move> append_macro_scramble(
    const std::vector<Move>& scramble,
    const SearchMacro& macro) {
    std::vector<Move> out = scramble;
    out.insert(out.end(), macro.sequence.begin(), macro.sequence.end());
    return out;
}

std::vector<Move> mutated_scramble_or_macro(
    std::mt19937_64& rng,
    const std::vector<Move>& scramble,
    const std::vector<SearchMacro>& macros,
    int macro_mutation_rate,
    ScoringStats& scoring_stats,
    const SearchMacro*& applied_macro) {
    applied_macro = nullptr;
    if (should_use_macro(rng, macro_mutation_rate, macros)) {
        ++scoring_stats.macro_mutation_attempts;
        if (const SearchMacro* macro = choose_macro(rng, macros, scramble, scoring_stats)) {
            applied_macro = macro;
            ++scoring_stats.macro_mutation_candidates;
            return append_macro_scramble(scramble, *macro);
        }
    }
    return mutated_scramble(rng, scramble);
}

void tag_macro_candidate(Candidate& candidate, const SearchMacro& macro) {
    candidate.macro_applied = true;
    candidate.macro_source = macro.source;
    candidate.macro_length = static_cast<int>(macro.sequence.size());
}

Move random_walk_append_move(std::mt19937_64& rng, const std::vector<Move>& scramble) {
    std::uniform_int_distribution<int> face_dist(0, kNumFaces - 1);
    std::uniform_int_distribution<int> dir_dist(0, 1);
    const int last_face = scramble.empty() ? -1 : move_face(scramble.back());
    int face = face_dist(rng);
    while (face == last_face) {
        face = face_dist(rng);
    }
    return make_move(face, dir_dist(rng) != 0);
}

int legal_append_moves(
    int last_face,
    std::array<uint8_t, kNumMoves>& moves) {
    int count = 0;
    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        if (move_face(move) == last_face) continue;
        moves[static_cast<size_t>(count++)] = static_cast<uint8_t>(mi);
    }
    return count;
}

std::vector<BeamMoveSequence> unique_append_move_sequences(
    std::mt19937_64& rng,
    int last_face,
    int depth,
    int limit) {
    std::vector<BeamMoveSequence> out;
    if (depth <= 0 || limit <= 0) return out;

    std::array<uint8_t, kNumMoves> first_moves{};
    const int first_count = legal_append_moves(last_face, first_moves);
    for (int first = 0; first < first_count; ++first) {
        BeamMoveSequence seq;
        seq.moves[0] = first_moves[static_cast<size_t>(first)];
        seq.length = 1;
        if (depth == 1) {
            out.push_back(seq);
            continue;
        }

        std::array<uint8_t, kNumMoves> second_moves{};
        const int second_count = legal_append_moves(
            move_face(static_cast<Move>(seq.moves[0])),
            second_moves);
        for (int second = 0; second < second_count; ++second) {
            BeamMoveSequence seq2 = seq;
            seq2.moves[1] = second_moves[static_cast<size_t>(second)];
            seq2.length = 2;
            if (depth == 2) {
                out.push_back(seq2);
                continue;
            }

            std::array<uint8_t, kNumMoves> third_moves{};
            const int third_count = legal_append_moves(
                move_face(static_cast<Move>(seq2.moves[1])),
                third_moves);
            for (int third = 0; third < third_count; ++third) {
                BeamMoveSequence seq3 = seq2;
                seq3.moves[2] = third_moves[static_cast<size_t>(third)];
                seq3.length = 3;
                out.push_back(seq3);
            }
        }
    }

    std::shuffle(out.begin(), out.end(), rng);
    if (static_cast<int>(out.size()) > limit) {
        out.resize(static_cast<size_t>(limit));
    }
    return out;
}

int max_unique_append_sequences(int depth) {
    int count = 1;
    for (int i = 0; i < depth; ++i) {
        count *= kMaxUniqueAppendMoves;
    }
    return count;
}

FtoState state_from_scramble(const std::vector<Move>& scramble) {
    FtoState state = FtoState::solved();
    for (Move move : scramble) apply_move(state, move);
    return state;
}

bool candidate_better(const Candidate& a, const Candidate& b) {
    if (a.initial_h != b.initial_h) return a.initial_h > b.initial_h;
    if (a.center_bridge_h != b.center_bridge_h) return a.center_bridge_h > b.center_bridge_h;
    if (a.center_bridge_pressure != b.center_bridge_pressure) {
        return a.center_bridge_pressure > b.center_bridge_pressure;
    }
    if (a.orbit_conflict_score != b.orbit_conflict_score) {
        return a.orbit_conflict_score > b.orbit_conflict_score;
    }
    if (a.orbit_best_child_h != b.orbit_best_child_h) {
        return a.orbit_best_child_h > b.orbit_best_child_h;
    }
    if (a.orbit_escape_moves != b.orbit_escape_moves) {
        return a.orbit_escape_moves < b.orbit_escape_moves;
    }
    if (a.edge_h != b.edge_h) return a.edge_h > b.edge_h;
    if (a.center_h != b.center_h) return a.center_h > b.center_h;
    if (a.center0_h != b.center0_h) return a.center0_h > b.center0_h;
    if (a.center1_h != b.center1_h) return a.center1_h > b.center1_h;
    if (a.center_pair_h != b.center_pair_h) return a.center_pair_h > b.center_pair_h;
    if (a.vertex_h != b.vertex_h) return a.vertex_h > b.vertex_h;
    return a.sample_index < b.sample_index;
}

bool gpu_projection_better(const GpuProjectionCandidate& a, const GpuProjectionCandidate& b) {
    if (a.initial_h != b.initial_h) return a.initial_h > b.initial_h;
    if (a.bridge_h != b.bridge_h) return a.bridge_h > b.bridge_h;
    if (a.bridge_pressure != b.bridge_pressure) return a.bridge_pressure > b.bridge_pressure;
    if (a.edge_h != b.edge_h) return a.edge_h > b.edge_h;
    return a.index < b.index;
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

std::string uint32_csv(const std::vector<uint32_t>& values) {
    std::ostringstream out;
    for (size_t i = 0; i < values.size(); ++i) {
        if (i != 0) out << ",";
        out << values[i];
    }
    return out.str();
}

std::string uint8_csv(const std::vector<uint8_t>& values) {
    std::ostringstream out;
    for (size_t i = 0; i < values.size(); ++i) {
        if (i != 0) out << ",";
        out << static_cast<int>(values[i]);
    }
    return out.str();
}

bool solution_solves(const FtoState& start, const std::vector<Move>& solution) {
    FtoState state = start;
    for (Move move : solution) apply_move(state, move);
    return state.is_solved();
}

Candidate make_candidate(
    std::vector<Move> scramble,
    int sample_index,
    const HeuristicSet& heuristics) {
    FtoState state = state_from_scramble(scramble);
    Candidate c;
    c.name = "candidate_" + std::to_string(sample_index);
    c.scramble = std::move(scramble);
    c.signature = signature_for(state, heuristics);
    c.sample_index = sample_index;
    c.initial_h = admissible_heuristic(state, heuristics);
    if (heuristics.vertex_pdb) c.vertex_h = vertex_pdb_distance(state);
    if (heuristics.center_pdb) {
        const auto center_distances = center_orbit_pdb_distances(state);
        c.center0_h = center_distances[0];
        c.center1_h = center_distances[1];
        c.center_h = std::max(c.center0_h, c.center1_h);
    }
    if (heuristics.center_pair_pdb) c.center_pair_h = center_pair_pdb_distance(state);
    if (heuristics.center_bridge_pdb != nullptr || !heuristics.center_bridge_pdbs.empty()) {
        c.center_bridge_h = center_bridge_stack_distance_and_signature(
            state,
            heuristics.center_bridge_pdbs,
            c.signature,
            c.center_bridge_distances,
            c.center_bridge_pressure);
    }
    if (heuristics.edge_pdb != nullptr && heuristics.edge_pdb->is_set(c.signature.edge_rank)) {
        c.edge_h = static_cast<int>(heuristics.edge_pdb->get(c.signature.edge_rank));
    }
    return c;
}

CandidateDraft make_candidate_draft(
    std::vector<Move> scramble,
    int sample_index,
    const HeuristicSet& heuristics,
    bool include_edge_score) {
    CandidateDraft draft;
    draft.state = state_from_scramble(scramble);
    Candidate& c = draft.candidate;
    c.name = "candidate_" + std::to_string(sample_index);
    c.scramble = std::move(scramble);
    c.signature = signature_for(draft.state, heuristics);
    c.sample_index = sample_index;
    c.initial_h = 0;
    if (heuristics.vertex_pdb) {
        c.vertex_h = vertex_pdb_distance(draft.state);
        c.initial_h = std::max(c.initial_h, c.vertex_h);
    }
    if (heuristics.center_pdb) {
        const auto center_distances = center_orbit_pdb_distances(draft.state);
        c.center0_h = center_distances[0];
        c.center1_h = center_distances[1];
        c.center_h = std::max(c.center0_h, c.center1_h);
        c.initial_h = std::max(c.initial_h, c.center_h);
    }
    if (heuristics.center_pair_pdb) {
        c.center_pair_h = center_pair_pdb_distance(draft.state);
        c.initial_h = std::max(c.initial_h, c.center_pair_h);
    }
    if (include_edge_score &&
        heuristics.edge_pdb != nullptr &&
        heuristics.edge_pdb->is_set(c.signature.edge_rank)) {
        c.edge_h = static_cast<int>(heuristics.edge_pdb->get(c.signature.edge_rank));
        c.initial_h = std::max(c.initial_h, c.edge_h);
    }
    return draft;
}

int center_bridge_stack_max_depth(const std::vector<const CenterBridgePdb*>& bridge_pdbs) {
    int max_depth = -1;
    for (const CenterBridgePdb* pdb : bridge_pdbs) {
        if (pdb == nullptr) continue;
        for (uint8_t distance : pdb->bytes_view()) {
            if (distance != 0xFFu) {
                max_depth = std::max(max_depth, static_cast<int>(distance));
            }
        }
    }
    return max_depth;
}

void fill_center_bridge_ranks(
    const FtoState& state,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs,
    std::vector<uint32_t>& ranks) {
    for (const CenterBridgePdb* pdb : bridge_pdbs) {
        ranks.push_back(static_cast<uint32_t>(rank_center_bridge_projection(state, pdb->spec())));
    }
}

void score_candidate_bridge_cpu(
    Candidate& candidate,
    const FtoState& state,
    const HeuristicSet& heuristics,
    ScoringStats& scoring_stats) {
    if (heuristics.center_bridge_pdb == nullptr && heuristics.center_bridge_pdbs.empty()) return;
    candidate.center_bridge_h = center_bridge_stack_distance_and_signature(
        state,
        heuristics.center_bridge_pdbs,
        candidate.signature,
        candidate.center_bridge_distances,
        candidate.center_bridge_pressure);
    candidate.initial_h = std::max(candidate.initial_h, candidate.center_bridge_h);
    ++scoring_stats.bridge_lookups_cpu;
}

void score_candidate_batch_gpu(
    std::vector<CandidateDraft>& batch,
    const CandidateGpuScorer& gpu_scorer,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs_for_scoring,
    ScoringStats& scoring_stats) {
    if (batch.empty()) return;
    std::vector<uint64_t> edge_ranks;
    std::vector<uint32_t> bridge_ranks;
    edge_ranks.reserve(batch.size());
    bridge_ranks.reserve(batch.size() * bridge_pdbs_for_scoring.size());
    for (const CandidateDraft& draft : batch) {
        edge_ranks.push_back(draft.candidate.signature.edge_rank);
        fill_center_bridge_ranks(draft.state, bridge_pdbs_for_scoring, bridge_ranks);
    }

    CandidateGpuScores scores = gpu_scorer.score(edge_ranks, bridge_ranks);
    ++scoring_stats.gpu_batches;
    scoring_stats.bridge_lookups_gpu += batch.size();
    for (size_t i = 0; i < batch.size(); ++i) {
        Candidate& c = batch[i].candidate;
        c.edge_h = scores.edge_h[i];
        c.center_bridge_h = scores.center_bridge_h[i];
        c.center_bridge_pressure = scores.center_bridge_pressure[i];
        c.signature.center_bridge_ranks.clear();
        c.center_bridge_distances.clear();
        for (size_t j = 0; j < bridge_pdbs_for_scoring.size(); ++j) {
            const size_t flat_index = i * bridge_pdbs_for_scoring.size() + j;
            c.signature.center_bridge_ranks.push_back(bridge_ranks[flat_index]);
            if (flat_index < scores.center_bridge_distances_flat.size()) {
                c.center_bridge_distances.push_back(scores.center_bridge_distances_flat[flat_index]);
            }
        }
        if (!c.signature.center_bridge_ranks.empty()) {
            c.signature.center_bridge_rank = c.signature.center_bridge_ranks.front();
        }
        c.initial_h = std::max(c.initial_h, c.edge_h);
        c.initial_h = std::max(c.initial_h, c.center_bridge_h);
    }
}

Candidate make_rank_walk_cpu_candidate(
    const std::vector<Move>& scramble,
    const FtoState& state,
    int sample_index,
    const HeuristicSet& heuristics) {
    Candidate c;
    c.name = "candidate_" + std::to_string(sample_index);
    c.scramble = scramble;
    c.sample_index = sample_index;
    c.signature.vertex_raw_rank = rank_vertices_raw(state);
    c.signature.center_ranks = rank_regular_centers(state);
    if (heuristics.vertex_pdb) {
        c.vertex_h = vertex_pdb_distance(state);
        c.initial_h = std::max(c.initial_h, c.vertex_h);
    }
    if (heuristics.center_pdb) {
        const auto center_distances = center_orbit_pdb_distances(state);
        c.center0_h = center_distances[0];
        c.center1_h = center_distances[1];
        c.center_h = std::max(c.center0_h, c.center1_h);
        c.initial_h = std::max(c.initial_h, c.center_h);
    }
    if (heuristics.center_pair_pdb) {
        c.center_pair_h = center_pair_pdb_distance(state);
        c.initial_h = std::max(c.initial_h, c.center_pair_h);
    }
    return c;
}

RankWalkCpuScore make_rank_walk_cpu_score(
    const FtoState& state,
    int sample_index,
    const HeuristicSet& heuristics) {
    RankWalkCpuScore score;
    score.sample_index = sample_index;
    score.vertex_raw_rank = rank_vertices_raw(state);
    score.center_ranks = rank_regular_centers(state);
    if (heuristics.vertex_pdb) {
        score.vertex_h = vertex_pdb_distance(state);
        score.initial_h = std::max(score.initial_h, score.vertex_h);
    }
    if (heuristics.center_pdb) {
        const auto center_distances = center_orbit_pdb_distances(state);
        score.center0_h = center_distances[0];
        score.center1_h = center_distances[1];
        score.center_h = std::max(score.center0_h, score.center1_h);
        score.initial_h = std::max(score.initial_h, score.center_h);
    }
    if (heuristics.center_pair_pdb) {
        score.center_pair_h = center_pair_pdb_distance(state);
        score.initial_h = std::max(score.initial_h, score.center_pair_h);
    }
    return score;
}

Candidate make_rank_walk_candidate_from_cpu_score(
    std::vector<Move> scramble,
    const RankWalkCpuScore& score) {
    Candidate c;
    c.name = "candidate_" + std::to_string(score.sample_index);
    c.scramble = std::move(scramble);
    c.sample_index = score.sample_index;
    c.signature.vertex_raw_rank = score.vertex_raw_rank;
    c.signature.center_ranks = score.center_ranks;
    c.initial_h = score.initial_h;
    c.vertex_h = score.vertex_h;
    c.center_h = score.center_h;
    c.center0_h = score.center0_h;
    c.center1_h = score.center1_h;
    c.center_pair_h = score.center_pair_h;
    return c;
}

void apply_rank_walk_gpu_scores(
    Candidate& c,
    const CandidateGpuRankMutationScores& scores,
    size_t score_index,
    size_t bridge_count) {
    c.signature.edge_rank = scores.edge.edge_rank[score_index];
    c.edge_h = scores.edge.edge_h[score_index];
    c.initial_h = std::max(c.initial_h, c.edge_h);
    if (scores.has_bridge && bridge_count > 0) {
        c.center_bridge_h = scores.bridge.center_bridge_h[score_index];
        c.center_bridge_pressure = scores.bridge.center_bridge_pressure[score_index];
        c.signature.center_bridge_ranks.reserve(bridge_count);
        c.center_bridge_distances.reserve(bridge_count);
        for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
            const size_t flat_index = score_index * bridge_count + bridge;
            c.signature.center_bridge_ranks.push_back(
                scores.bridge.center_bridge_ranks_flat[flat_index]);
            c.center_bridge_distances.push_back(
                scores.bridge.center_bridge_distances_flat[flat_index]);
        }
        c.signature.center_bridge_rank = c.signature.center_bridge_ranks.front();
        c.initial_h = std::max(c.initial_h, c.center_bridge_h);
    }
}

Candidate make_candidate_staged(
    std::vector<Move> scramble,
    int sample_index,
    const HeuristicSet& heuristics,
    const std::vector<const CenterBridgePdb*>& bridge_pdbs,
    int floor_h,
    int max_bridge_h,
    bool staged_scoring,
    bool force_bridge,
    bool orbit_conflict_scoring,
    ScoringStats& scoring_stats) {
    CandidateDraft draft = make_candidate_draft(
        std::move(scramble),
        sample_index,
        heuristics,
        true);
    const bool has_bridge =
        heuristics.center_bridge_pdb != nullptr || !heuristics.center_bridge_pdbs.empty();
    const int possible_h = has_bridge ? std::max(draft.candidate.initial_h, max_bridge_h)
                                      : draft.candidate.initial_h;
    if (has_bridge && (!staged_scoring || force_bridge || possible_h >= floor_h)) {
        score_candidate_bridge_cpu(draft.candidate, draft.state, heuristics, scoring_stats);
    } else if (has_bridge) {
        ++scoring_stats.bridge_skipped_by_stage;
    }
    if (orbit_conflict_scoring) {
        apply_orbit_conflict_metrics(
            draft.candidate,
            draft.state,
            heuristics,
            bridge_pdbs,
            scoring_stats);
    }
    return std::move(draft.candidate);
}

void consider_candidate(
    Candidate c,
    std::unordered_set<std::string>& seen,
    std::vector<Candidate>& top,
    int keep,
    const std::string& diversity_mode,
    int& unique_states) {
    const std::string key = signature_key(c.signature);
    if (!seen.insert(key).second) return;
    ++unique_states;

    top.push_back(std::move(c));
    std::sort(top.begin(), top.end(), candidate_better);

    std::vector<Candidate> pruned;
    pruned.reserve(static_cast<size_t>(keep));
    std::unordered_set<std::string> diversity_seen;
    for (Candidate& candidate : top) {
        if (diversity_mode != "none") {
            const std::string dkey = diversity_key(candidate, diversity_mode);
            if (!diversity_seen.insert(dkey).second) continue;
        }
        pruned.push_back(std::move(candidate));
        if (static_cast<int>(pruned.size()) >= keep) break;
    }
    top = std::move(pruned);
}

std::string command_line(int argc, char** argv) {
    std::ostringstream out;
    for (int i = 0; i < argc; ++i) {
        if (i != 0) out << ' ';
        out << argv[i];
    }
    return out.str();
}

class ProgressLog {
public:
    explicit ProgressLog(std::string path) : path_(std::move(path)) {
        if (path_.empty()) return;
        const std::filesystem::path out_path(path_);
        if (out_path.has_parent_path()) {
            std::filesystem::create_directories(out_path.parent_path());
        }
        stream_.open(path_, std::ios::binary | std::ios::app);
        if (!stream_) throw std::runtime_error("could not write progress log: " + path_);
    }

    void write(
        const std::string& phase,
        const std::string& mode,
        int evaluated,
        int total,
        int unique_states,
        const std::vector<Candidate>& top,
        long long elapsed_ms) {
        if (!stream_) return;
        const Candidate* best = top.empty() ? nullptr : &top.front();
        stream_
            << "candidate_progress phase=" << phase
            << " mode=" << mode
            << " evaluated=" << evaluated
            << " total=" << total
            << " unique_states=" << unique_states
            << " kept=" << top.size()
            << " elapsed_ms=" << elapsed_ms;
        if (best != nullptr) {
            stream_
                << " best_h=" << best->initial_h
                << " best_edge_h=" << best->edge_h
                << " best_vertex_h=" << best->vertex_h
                << " best_center_h=" << best->center_h
                << " best_center0_h=" << best->center0_h
                << " best_center1_h=" << best->center1_h
                << " best_center_pair_h=" << best->center_pair_h
                << " best_center_bridge_h=" << best->center_bridge_h
                << " best_bridge_h=" << best->center_bridge_h
                << " best_orbit_conflict_score=" << best->orbit_conflict_score
                << " best_orbit_best_child_h=" << best->orbit_best_child_h
                << " best_orbit_escape_moves=" << best->orbit_escape_moves
                << " best_orbit_conflict_moves=" << best->orbit_conflict_moves
                << " best_macro_applied=" << (best->macro_applied ? 1 : 0)
                << " best_sample=" << best->sample_index;
        }
        stream_ << "\n";
        stream_.flush();
    }

    void write_gpu(
        const std::string& event,
        const std::string& mode,
        int step,
        int batch,
        int evaluated,
        int total,
        long long elapsed_ms,
        long long gpu_window_ms = -1,
        long long cpu_overlap_ms = -1,
        long long cpu_wait_ms = -1) {
        if (!stream_) return;
        stream_
            << "candidate_gpu event=" << event
            << " mode=" << mode
            << " step=" << step
            << " batch=" << batch
            << " evaluated=" << evaluated
            << " total=" << total
            << " elapsed_ms=" << elapsed_ms;
        if (gpu_window_ms >= 0) stream_ << " gpu_window_ms=" << gpu_window_ms;
        if (cpu_overlap_ms >= 0) stream_ << " cpu_overlap_ms=" << cpu_overlap_ms;
        if (cpu_wait_ms >= 0) stream_ << " cpu_wait_ms=" << cpu_wait_ms;
        stream_ << "\n";
        stream_.flush();
    }

private:
    std::string path_;
    std::ofstream stream_;
};

std::vector<Move> shortest_edge_scramble_from_pdb(const EdgePdb& pdb, uint32_t edge_rank) {
    if (!pdb.is_set(edge_rank)) {
        throw std::runtime_error("cannot reconstruct an unset edge PDB rank");
    }

    std::vector<Move> solution;
    uint32_t current_rank = edge_rank;
    uint8_t distance = pdb.get(current_rank);
    while (distance > 0) {
        FtoState state = FtoState::solved();
        state.edge_perm = unrank_edges_even_12(current_rank);

        bool found_parent = false;
        for (int mi = 0; mi < kNumMoves; ++mi) {
            FtoState child = state;
            const Move move = static_cast<Move>(mi);
            apply_move(child, move);
            const uint32_t child_rank = static_cast<uint32_t>(rank_edges_even_12(child.edge_perm));
            if (pdb.is_set(child_rank) && pdb.get(child_rank) + 1 == distance) {
                solution.push_back(move);
                current_rank = child_rank;
                distance = pdb.get(child_rank);
                found_parent = true;
                break;
            }
        }
        if (!found_parent) {
            throw std::runtime_error("edge PDB path reconstruction failed");
        }
    }

    return invert_alg(solution);
}

std::vector<uint32_t> sample_edge_frontier_ranks(
    const EdgePdb& pdb,
    int target_depth,
    int samples,
    std::mt19937_64& rng,
    uint64_t& matching_ranks) {
    std::vector<uint32_t> selected;
    selected.reserve(static_cast<size_t>(samples));
    matching_ranks = 0;

    for (uint64_t rank = 0; rank < kEvenEdgeCount; ++rank) {
        if (!pdb.is_set(rank) || pdb.get(rank) != target_depth) continue;
        ++matching_ranks;
        if (static_cast<int>(selected.size()) < samples) {
            selected.push_back(static_cast<uint32_t>(rank));
            continue;
        }
        std::uniform_int_distribution<uint64_t> replace_dist(0, matching_ranks - 1);
        const uint64_t pos = replace_dist(rng);
        if (pos < static_cast<uint64_t>(samples)) {
            selected[static_cast<size_t>(pos)] = static_cast<uint32_t>(rank);
        }
    }

    return selected;
}

std::vector<uint32_t> sample_center_bridge_frontier_ranks(
    const CenterBridgePdb& pdb,
    int target_depth,
    int samples,
    std::mt19937_64& rng,
    uint64_t& matching_ranks) {
    std::vector<uint32_t> selected;
    selected.reserve(static_cast<size_t>(samples));
    matching_ranks = 0;

    for (uint64_t rank = 0; rank < kCenterBridgePdbStates; ++rank) {
        if (!pdb.is_set(rank) || pdb.get(rank) != target_depth) continue;
        ++matching_ranks;
        if (static_cast<int>(selected.size()) < samples) {
            selected.push_back(static_cast<uint32_t>(rank));
            continue;
        }
        std::uniform_int_distribution<uint64_t> replace_dist(0, matching_ranks - 1);
        const uint64_t pos = replace_dist(rng);
        if (pos < static_cast<uint64_t>(samples)) {
            selected[static_cast<size_t>(pos)] = static_cast<uint32_t>(rank);
        }
    }

    return selected;
}

void print_candidate_text(std::ostream& out, const Candidate& c, int rank, int prove_max_depth) {
    const std::string scramble = format_alg(c.scramble);
    const int heuristic_bound = c.initial_h > 0 ? c.initial_h - 1 : -1;
    const int proved_bound = c.proof_ran && !c.proof.found ?
        std::max(heuristic_bound, prove_max_depth) : heuristic_bound;
    const std::string lower_case = lower_bound_case_line(c, proved_bound);
    const std::string exact_case = exact_case_line(c);

    out
        << "candidate rank=" << rank
        << " name=" << quote(c.name)
        << " sample=" << c.sample_index
        << " initial_h=" << c.initial_h
        << " vertex_h=" << c.vertex_h
        << " center_h=" << c.center_h
        << " center0_h=" << c.center0_h
        << " center1_h=" << c.center1_h
        << " center_pair_h=" << c.center_pair_h
        << " center_bridge_h=" << c.center_bridge_h
        << " center_bridge_pressure=" << c.center_bridge_pressure
        << " orbit_conflict_score=" << c.orbit_conflict_score
        << " orbit_best_child_h=" << c.orbit_best_child_h
        << " orbit_escape_moves=" << c.orbit_escape_moves
        << " orbit_stagnating_moves=" << c.orbit_stagnating_moves
        << " orbit_conflict_moves=" << c.orbit_conflict_moves
        << " orbit_multi_improve_moves=" << c.orbit_multi_improve_moves
        << " orbit_legal_moves=" << c.orbit_legal_moves
        << " macro_applied=" << (c.macro_applied ? "yes" : "no")
        << " macro_length=" << c.macro_length
        << " macro_source=" << quote(c.macro_source)
        << " edge_h=" << c.edge_h
        << " heuristic_no_solution_through=" << heuristic_bound
        << " edge_rank=" << c.signature.edge_rank
        << " center_bridge_rank=" << c.signature.center_bridge_rank
        << " center_bridge_ranks=" << quote(uint32_csv(c.signature.center_bridge_ranks))
        << " center_bridge_distances=" << quote(uint8_csv(c.center_bridge_distances))
        << " vertex_raw_rank=" << c.signature.vertex_raw_rank
        << " center_ranks=" << c.signature.center_ranks[0] << "," << c.signature.center_ranks[1]
        << " scramble=" << quote(scramble);

    if (c.proof_ran) {
        out
            << " proof_found=" << (c.proof.found ? "yes" : "no")
            << " proof_nodes=" << c.proof.nodes
            << " proof_time_ms=" << c.proof_time_ms
            << " proof_nodes_by_depth=" << quote(nodes_by_depth_csv(c.proof.nodes_by_depth));
        if (c.proof.found) {
            out
                << " proof_depth=" << c.proof.depth
                << " proof_solution=" << quote(format_alg(c.proof.solution));
        } else {
            out << " proved_no_solution_through=" << prove_max_depth;
        }
    }

    if (!lower_case.empty()) out << " lower_bound_case=" << quote(lower_case);
    if (!exact_case.empty()) out << " exact_case=" << quote(exact_case);
    out << "\n";
}

void print_candidate_jsonl(std::ostream& out, const Candidate& c, int rank, int prove_max_depth) {
    const std::string scramble = format_alg(c.scramble);
    const int heuristic_bound = c.initial_h > 0 ? c.initial_h - 1 : -1;
    const int proved_bound = c.proof_ran && !c.proof.found ?
        std::max(heuristic_bound, prove_max_depth) : heuristic_bound;
    const std::string lower_case = lower_bound_case_line(c, proved_bound);
    const std::string exact_case = exact_case_line(c);

    out
        << "{\"rank\":" << rank
        << ",\"name\":\"" << json_escape(c.name) << "\""
        << ",\"sample\":" << c.sample_index
        << ",\"scramble\":\"" << json_escape(scramble) << "\""
        << ",\"initial_h\":" << c.initial_h
        << ",\"vertex_h\":" << c.vertex_h
        << ",\"center_h\":" << c.center_h
        << ",\"center0_h\":" << c.center0_h
        << ",\"center1_h\":" << c.center1_h
        << ",\"center_pair_h\":" << c.center_pair_h
        << ",\"center_bridge_h\":" << c.center_bridge_h
        << ",\"bridge_h\":" << c.center_bridge_h
        << ",\"center_bridge_pressure\":" << c.center_bridge_pressure
        << ",\"orbit_conflict_score\":" << c.orbit_conflict_score
        << ",\"orbit_best_child_h\":" << c.orbit_best_child_h
        << ",\"orbit_escape_moves\":" << c.orbit_escape_moves
        << ",\"orbit_stagnating_moves\":" << c.orbit_stagnating_moves
        << ",\"orbit_conflict_moves\":" << c.orbit_conflict_moves
        << ",\"orbit_multi_improve_moves\":" << c.orbit_multi_improve_moves
        << ",\"orbit_legal_moves\":" << c.orbit_legal_moves
        << ",\"macro_applied\":" << (c.macro_applied ? "true" : "false")
        << ",\"macro_length\":" << c.macro_length
        << ",\"macro_source\":\"" << json_escape(c.macro_source) << "\""
        << ",\"edge_h\":" << c.edge_h
        << ",\"heuristic_no_solution_through\":" << heuristic_bound
        << ",\"edge_rank\":" << c.signature.edge_rank
        << ",\"center_bridge_rank\":" << c.signature.center_bridge_rank
        << ",\"center_bridge_ranks\":[";
    for (size_t i = 0; i < c.signature.center_bridge_ranks.size(); ++i) {
        if (i != 0) out << ",";
        out << c.signature.center_bridge_ranks[i];
    }
    out
        << "]"
        << ",\"center_bridge_distances\":[";
    for (size_t i = 0; i < c.center_bridge_distances.size(); ++i) {
        if (i != 0) out << ",";
        out << static_cast<int>(c.center_bridge_distances[i]);
    }
    out
        << "]"
        << ",\"vertex_raw_rank\":" << c.signature.vertex_raw_rank
        << ",\"center_ranks\":[" << c.signature.center_ranks[0] << "," << c.signature.center_ranks[1] << "]";

    if (c.proof_ran) {
        out
            << ",\"proof_found\":" << (c.proof.found ? "true" : "false")
            << ",\"proof_nodes\":" << c.proof.nodes
            << ",\"proof_time_ms\":" << c.proof_time_ms
            << ",\"proof_nodes_by_depth\":[";
        for (size_t i = 0; i < c.proof.nodes_by_depth.size(); ++i) {
            if (i != 0) out << ",";
            out << c.proof.nodes_by_depth[i];
        }
        out << "]";
        if (c.proof.found) {
            out
                << ",\"proof_depth\":" << c.proof.depth
                << ",\"proof_solution\":\"" << json_escape(format_alg(c.proof.solution)) << "\"";
        } else {
            out << ",\"proved_no_solution_through\":" << prove_max_depth;
        }
    }

    if (!lower_case.empty()) {
        out << ",\"lower_bound_case\":\"" << json_escape(lower_case) << "\"";
    }
    if (!exact_case.empty()) {
        out << ",\"exact_case\":\"" << json_escape(exact_case) << "\"";
    }
    out << "}\n";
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
        const std::string mode = arg_value(argc, argv, "--mode", "random");
        const std::string diversity_mode = arg_value(argc, argv, "--diversity", "none");
        const int restarts = int_arg(argc, argv, "--restarts", keep);
        const int active_walks = int_arg(argc, argv, "--active-walks", restarts);
        const int steps = int_arg(argc, argv, "--steps", samples);
        const int neighbors_per_step = int_arg(argc, argv, "--neighbors-per-step", 1);
        const int gpu_target_batch = int_arg(argc, argv, "--gpu-target-batch", 0);
        const int gpu_prefilter_factor = int_arg(argc, argv, "--gpu-prefilter-factor", 0);
        const int beam_expand_depth = int_arg(argc, argv, "--beam-expand-depth", 1);
        const int target_edge_depth_arg = int_arg(argc, argv, "--target-edge-depth", -1);
        const int target_center_bridge_depth_arg = int_arg(argc, argv, "--target-center-bridge-depth", -1);
        const int progress_every = int_arg(argc, argv, "--progress-every", 0);
        const int gpu_score_batch = int_arg(argc, argv, "--gpu-score-batch", 0);
        const bool staged_scoring = !has_arg(argc, argv, "--no-staged-scoring");
        const bool gpu_progress = has_arg(argc, argv, "--gpu-progress");
        const bool beam_unique_moves = has_arg(argc, argv, "--beam-unique-moves");
        const bool orbit_conflict_scoring = has_arg(argc, argv, "--orbit-conflict-scoring");
        const bool jsonl = has_arg(argc, argv, "--jsonl");
        const std::string candidates_out_path = arg_value(argc, argv, "--candidates-out");
        const std::string progress_log_path = arg_value(argc, argv, "--progress-log");
        const std::vector<std::string> macro_paths = arg_values(argc, argv, "--macro-file");
        const int macro_mutation_rate = int_arg(argc, argv, "--macro-mutation-rate", 0);

        if (samples <= 0) throw std::runtime_error("--samples must be positive");
        if (scramble_length < 0) throw std::runtime_error("--scramble-length must be nonnegative");
        if (keep <= 0) throw std::runtime_error("--keep must be positive");
        if (prove_max_depth < -1) throw std::runtime_error("--prove-max-depth must be -1 or nonnegative");
        if (mode != "random" && mode != "hill-climb" && mode != "gpu-rank-walk" &&
            mode != "gpu-rank-beam" &&
            mode != "edge-frontier" && mode != "center-bridge-frontier") {
            throw std::runtime_error("--mode must be random, hill-climb, gpu-rank-walk, gpu-rank-beam, edge-frontier, or center-bridge-frontier");
        }
        if (diversity_mode != "none" && diversity_mode != "edge" &&
            diversity_mode != "center" && diversity_mode != "bridge" &&
            diversity_mode != "edge-center" && diversity_mode != "edge-bridge" &&
            diversity_mode != "center-bridge") {
            throw std::runtime_error("--diversity must be none, edge, center, bridge, edge-center, edge-bridge, or center-bridge");
        }
        if (restarts <= 0) throw std::runtime_error("--restarts must be positive");
        if (active_walks <= 0) throw std::runtime_error("--active-walks must be positive");
        if (steps <= 0) throw std::runtime_error("--steps must be positive");
        if (neighbors_per_step <= 0) throw std::runtime_error("--neighbors-per-step must be positive");
        if (gpu_target_batch < 0) throw std::runtime_error("--gpu-target-batch must be nonnegative");
        if (gpu_prefilter_factor < 0) throw std::runtime_error("--gpu-prefilter-factor must be nonnegative");
        if (beam_expand_depth < 1 || beam_expand_depth > kMaxBeamExpandDepth) {
            throw std::runtime_error("--beam-expand-depth must be between 1 and 3");
        }
        if (progress_every < 0) throw std::runtime_error("--progress-every must be nonnegative");
        if (gpu_score_batch < 0) throw std::runtime_error("--gpu-score-batch must be nonnegative");
        if (macro_mutation_rate < 0 || macro_mutation_rate > 100) {
            throw std::runtime_error("--macro-mutation-rate must be between 0 and 100");
        }
        const int beam_neighbors_per_step =
            gpu_target_batch > 0
                ? std::max(
                    neighbors_per_step,
                    static_cast<int>(
                        (static_cast<int64_t>(gpu_target_batch) + active_walks - 1) / active_walks))
                : neighbors_per_step;
        const int effective_beam_neighbors_per_step =
            beam_unique_moves
                ? std::min(beam_neighbors_per_step, max_unique_append_sequences(beam_expand_depth))
                : beam_neighbors_per_step;
        const int64_t hill_climb_evaluations =
            static_cast<int64_t>(restarts) *
            (1 + static_cast<int64_t>(steps) * static_cast<int64_t>(neighbors_per_step));
        const int64_t beam_evaluations =
            static_cast<int64_t>(active_walks) +
            static_cast<int64_t>(steps) *
                static_cast<int64_t>(active_walks) *
                static_cast<int64_t>(effective_beam_neighbors_per_step);
        if (std::max(hill_climb_evaluations, beam_evaluations) > INT_MAX) {
            throw std::runtime_error("candidate evaluation count exceeds supported progress counter range");
        }

        HeuristicSet heuristics;
        heuristics.vertex_pdb = !has_arg(argc, argv, "--no-vertex-pdb");
        heuristics.center_pdb = !has_arg(argc, argv, "--no-center-pdb");
        heuristics.center_pair_pdb = !has_arg(argc, argv, "--no-center-pair-pdb");

        IdaOptions options;
        options.move_ordering = !has_arg(argc, argv, "--no-move-ordering");
        options.commutation_pruning = !has_arg(argc, argv, "--no-commutation-pruning");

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
        if (mode == "edge-frontier" && loaded == nullptr) {
            throw std::runtime_error("--mode edge-frontier requires --edge-pdb");
        }
        if ((mode == "gpu-rank-walk" || mode == "gpu-rank-beam") && loaded == nullptr) {
            throw std::runtime_error("--mode gpu-rank-walk/gpu-rank-beam requires --edge-pdb");
        }
        if (mode == "center-bridge-frontier" && center_bridge == nullptr) {
            throw std::runtime_error("--mode center-bridge-frontier requires --center-bridge-pdb");
        }
        if (diversity_mode.find("bridge") != std::string::npos && center_bridge == nullptr) {
            throw std::runtime_error("--diversity bridge modes require --center-bridge-pdb");
        }
        std::vector<const CenterBridgePdb*> bridge_pdbs_for_scoring;
        bridge_pdbs_for_scoring.reserve(center_bridges.size());
        for (const auto& pdb : center_bridges) {
            bridge_pdbs_for_scoring.push_back(pdb.get());
        }
        const int max_bridge_h = center_bridge_stack_max_depth(bridge_pdbs_for_scoring);
        std::unique_ptr<CandidateGpuScorer> gpu_scorer;
        bool gpu_scoring_enabled = false;
        if (gpu_score_batch > 0) {
            try {
                gpu_scorer = std::make_unique<CandidateGpuScorer>(loaded.get(), bridge_pdbs_for_scoring);
                gpu_scoring_enabled = gpu_scorer->available();
            } catch (const std::exception& e) {
                throw std::runtime_error(std::string("could not initialize --gpu-score-batch scorer: ") + e.what());
            }
        }
        if ((mode == "gpu-rank-walk" || mode == "gpu-rank-beam") && !gpu_scoring_enabled) {
            throw std::runtime_error("--mode gpu-rank-walk/gpu-rank-beam requires --gpu-score-batch N and an available CUDA scorer");
        }
        std::vector<SearchMacro> search_macros = load_search_macros(macro_paths);
        if (macro_mutation_rate > 0 && search_macros.empty()) {
            throw std::runtime_error("--macro-mutation-rate requires at least one loaded --macro-file sequence");
        }

        std::mt19937_64 rng(seed);
        std::unordered_set<std::string> seen;
        seen.reserve(static_cast<size_t>(samples * 2));
        std::vector<Candidate> top;
        top.reserve(static_cast<size_t>(keep));
        int unique_states = 0;
        ScoringStats scoring_stats;

        int target_edge_depth = target_edge_depth_arg;
        int target_center_bridge_depth = target_center_bridge_depth_arg;
        uint64_t edge_frontier_matches = 0;
        uint64_t center_bridge_frontier_matches = 0;
        ProgressLog progress_log(progress_log_path);
        const auto search_start = std::chrono::steady_clock::now();
        auto elapsed_ms = [&]() -> long long {
            const auto now = std::chrono::steady_clock::now();
            return std::chrono::duration_cast<std::chrono::milliseconds>(now - search_start).count();
        };
        auto maybe_progress = [&](const std::string& phase, int evaluated, int total, bool force = false) {
            if (progress_every <= 0 && !force) return;
            if (!force && evaluated % progress_every != 0) return;
            progress_log.write(phase, mode, evaluated, total, unique_states, top, elapsed_ms());
        };
        auto gpu_event = [&](
            const std::string& event,
            int step,
            int batch,
            int evaluated,
            int total,
            long long gpu_window_ms = -1,
            long long cpu_overlap_ms = -1,
            long long cpu_wait_ms = -1) {
            progress_log.write_gpu(
                event,
                mode,
                step,
                batch,
                evaluated,
                total,
                elapsed_ms(),
                gpu_window_ms,
                cpu_overlap_ms,
                cpu_wait_ms);
            if (gpu_progress) {
                std::cerr
                    << "candidate_gpu event=" << event
                    << " mode=" << mode
                    << " step=" << step
                    << " batch=" << batch
                    << " evaluated=" << evaluated
                    << " total=" << total
                    << " elapsed_ms=" << elapsed_ms();
                if (gpu_window_ms >= 0) std::cerr << " gpu_window_ms=" << gpu_window_ms;
                if (cpu_overlap_ms >= 0) std::cerr << " cpu_overlap_ms=" << cpu_overlap_ms;
                if (cpu_wait_ms >= 0) std::cerr << " cpu_wait_ms=" << cpu_wait_ms;
                std::cerr << "\n";
            }
        };

        if (mode == "random") {
            if (gpu_scoring_enabled) {
                std::vector<CandidateDraft> batch;
                batch.reserve(static_cast<size_t>(gpu_score_batch));
                auto flush_batch = [&](int evaluated_after_flush) {
                    if (batch.empty()) return;
                    score_candidate_batch_gpu(
                        batch,
                        *gpu_scorer,
                        bridge_pdbs_for_scoring,
                        scoring_stats);
                    for (size_t i = 0; i < batch.size(); ++i) {
                        Candidate& c = batch[i].candidate;
                        if (orbit_conflict_scoring) {
                            apply_orbit_conflict_metrics(
                                c,
                                batch[i].state,
                                heuristics,
                                bridge_pdbs_for_scoring,
                                scoring_stats);
                        }
                        consider_candidate(
                            std::move(c),
                            seen,
                            top,
                            keep,
                            diversity_mode,
                            unique_states);
                    }
                    batch.clear();
                    maybe_progress("search", evaluated_after_flush, samples);
                };

                for (int sample = 0; sample < samples; ++sample) {
                    batch.push_back(make_candidate_draft(
                        random_scramble(rng, scramble_length),
                        sample,
                        heuristics,
                        false));
                    if (static_cast<int>(batch.size()) >= gpu_score_batch) {
                        flush_batch(sample + 1);
                    }
                }
                flush_batch(samples);
            } else {
                for (int sample = 0; sample < samples; ++sample) {
                    consider_candidate(
                        make_candidate_staged(
                            random_scramble(rng, scramble_length),
                            sample,
                            heuristics,
                            bridge_pdbs_for_scoring,
                            competitive_floor(top, keep),
                            max_bridge_h,
                            staged_scoring,
                            false,
                            orbit_conflict_scoring,
                            scoring_stats),
                        seen,
                        top,
                        keep,
                        diversity_mode,
                        unique_states);
                    maybe_progress("search", sample + 1, samples);
                }
            }
            maybe_progress("search", samples, samples, true);
        } else if (mode == "hill-climb") {
            int sample_index = 0;
            const int total_evaluations = static_cast<int>(hill_climb_evaluations);
            for (int restart = 0; restart < restarts; ++restart) {
                Candidate current = make_candidate_staged(
                    random_scramble(rng, scramble_length),
                    sample_index++,
                    heuristics,
                    bridge_pdbs_for_scoring,
                    competitive_floor(top, keep),
                    max_bridge_h,
                    staged_scoring,
                    true,
                    orbit_conflict_scoring,
                    scoring_stats);
                consider_candidate(current, seen, top, keep, diversity_mode, unique_states);
                maybe_progress("search", sample_index, total_evaluations);

                for (int step = 0; step < steps; ++step) {
                    std::optional<Candidate> best_next;
                    if (gpu_scoring_enabled && neighbors_per_step > 1) {
                        std::vector<CandidateDraft> neighbor_batch;
                        neighbor_batch.reserve(static_cast<size_t>(neighbors_per_step));
                        for (int neighbor = 0; neighbor < neighbors_per_step; ++neighbor) {
                            const SearchMacro* applied_macro = nullptr;
                            CandidateDraft draft = make_candidate_draft(
                                mutated_scramble_or_macro(
                                    rng,
                                    current.scramble,
                                    search_macros,
                                    macro_mutation_rate,
                                    scoring_stats,
                                    applied_macro),
                                sample_index++,
                                heuristics,
                                false);
                            if (applied_macro != nullptr) {
                                tag_macro_candidate(draft.candidate, *applied_macro);
                            }
                            neighbor_batch.push_back(std::move(draft));
                        }
                        score_candidate_batch_gpu(
                            neighbor_batch,
                            *gpu_scorer,
                            bridge_pdbs_for_scoring,
                            scoring_stats);
                        for (CandidateDraft& draft : neighbor_batch) {
                            Candidate next = std::move(draft.candidate);
                            if (orbit_conflict_scoring) {
                                apply_orbit_conflict_metrics(
                                    next,
                                    draft.state,
                                    heuristics,
                                    bridge_pdbs_for_scoring,
                                    scoring_stats);
                            }
                            consider_candidate(next, seen, top, keep, diversity_mode, unique_states);
                            if (!best_next || candidate_better(next, *best_next)) {
                                best_next = std::move(next);
                            }
                            maybe_progress("search", sample_index, total_evaluations);
                        }
                    } else {
                        for (int neighbor = 0; neighbor < neighbors_per_step; ++neighbor) {
                            const SearchMacro* applied_macro = nullptr;
                            Candidate next = make_candidate_staged(
                                mutated_scramble_or_macro(
                                    rng,
                                    current.scramble,
                                    search_macros,
                                    macro_mutation_rate,
                                    scoring_stats,
                                    applied_macro),
                                sample_index++,
                                heuristics,
                                bridge_pdbs_for_scoring,
                                std::max(competitive_floor(top, keep), current.initial_h),
                                max_bridge_h,
                                staged_scoring,
                                false,
                                orbit_conflict_scoring,
                                scoring_stats);
                            if (applied_macro != nullptr) {
                                tag_macro_candidate(next, *applied_macro);
                            }
                            consider_candidate(next, seen, top, keep, diversity_mode, unique_states);
                            if (!best_next || candidate_better(next, *best_next)) {
                                best_next = std::move(next);
                            }
                            maybe_progress("search", sample_index, total_evaluations);
                        }
                    }
                    if (best_next && candidate_better(*best_next, current)) {
                        current = std::move(*best_next);
                    }
                }
            }
            maybe_progress("search", sample_index, total_evaluations, true);
        } else if (mode == "gpu-rank-walk") {
            int sample_index = 0;
            const int total_evaluations = static_cast<int>(hill_climb_evaluations);
            const size_t bridge_count = bridge_pdbs_for_scoring.size();
            CandidateGpuRankMutationWorker rank_worker(*gpu_scorer);
            for (int restart = 0; restart < restarts; ++restart) {
                Candidate current = make_candidate_staged(
                    random_scramble(rng, scramble_length),
                    sample_index++,
                    heuristics,
                    bridge_pdbs_for_scoring,
                    competitive_floor(top, keep),
                    max_bridge_h,
                    staged_scoring,
                    true,
                    orbit_conflict_scoring,
                    scoring_stats);
                FtoState current_state = state_from_scramble(current.scramble);
                consider_candidate(current, seen, top, keep, diversity_mode, unique_states);
                maybe_progress("search", sample_index, total_evaluations);

                for (int step = 0; step < steps; ++step) {
                    std::vector<uint64_t> base_edge_ranks;
                    std::vector<uint32_t> base_bridge_ranks;
                    std::vector<uint8_t> moves;
                    std::vector<FtoState> child_states;
                    std::vector<std::vector<Move>> child_scrambles;
                    base_edge_ranks.reserve(static_cast<size_t>(neighbors_per_step));
                    base_bridge_ranks.reserve(static_cast<size_t>(neighbors_per_step) * bridge_count);
                    moves.reserve(static_cast<size_t>(neighbors_per_step));
                    child_states.reserve(static_cast<size_t>(neighbors_per_step));
                    child_scrambles.reserve(static_cast<size_t>(neighbors_per_step));

                    for (int neighbor = 0; neighbor < neighbors_per_step; ++neighbor) {
                        const Move move = random_walk_append_move(rng, current.scramble);
                        FtoState child_state = current_state;
                        apply_move(child_state, move);
                        std::vector<Move> child_scramble = current.scramble;
                        child_scramble.push_back(move);

                        base_edge_ranks.push_back(current.signature.edge_rank);
                        for (uint32_t rank : current.signature.center_bridge_ranks) {
                            base_bridge_ranks.push_back(rank);
                        }
                        moves.push_back(static_cast<uint8_t>(move_index(move)));
                        child_states.push_back(std::move(child_state));
                        child_scrambles.push_back(std::move(child_scramble));
                    }

                    const auto gpu_submit_time = std::chrono::steady_clock::now();
                    rank_worker.submit(
                        std::move(base_edge_ranks),
                        std::move(base_bridge_ranks),
                        std::move(moves));
                    ++scoring_stats.gpu_batches;
                    scoring_stats.gpu_rank_mutation_candidates +=
                        static_cast<uint64_t>(neighbors_per_step);
                    gpu_event("submit", step, neighbors_per_step, sample_index, total_evaluations);

                    std::vector<Candidate> candidates;
                    candidates.reserve(static_cast<size_t>(neighbors_per_step));
                    for (int neighbor = 0; neighbor < neighbors_per_step; ++neighbor) {
                        candidates.push_back(make_rank_walk_cpu_candidate(
                            child_scrambles[static_cast<size_t>(neighbor)],
                            child_states[static_cast<size_t>(neighbor)],
                            sample_index++,
                            heuristics));
                    }
                    const auto gpu_wait_start = std::chrono::steady_clock::now();
                    CandidateGpuRankMutationScores gpu_scores = rank_worker.get();
                    const auto gpu_done_time = std::chrono::steady_clock::now();
                    const auto cpu_work_ms = static_cast<long long>(
                        std::chrono::duration_cast<std::chrono::milliseconds>(
                            gpu_wait_start - gpu_submit_time).count());
                    const auto cpu_wait_ms = static_cast<long long>(
                        std::chrono::duration_cast<std::chrono::milliseconds>(
                            gpu_done_time - gpu_wait_start).count());
                    const auto gpu_window_ms = static_cast<long long>(gpu_scores.worker_elapsed_ms);
                    const auto cpu_overlap_ms = std::min(cpu_work_ms, gpu_window_ms);
                    scoring_stats.gpu_rank_mutation_window_ms += static_cast<uint64_t>(gpu_window_ms);
                    scoring_stats.gpu_rank_mutation_wait_ms += static_cast<uint64_t>(cpu_wait_ms);
                    gpu_event(
                        "done",
                        step,
                        neighbors_per_step,
                        sample_index,
                        total_evaluations,
                        gpu_window_ms,
                        cpu_overlap_ms,
                        cpu_wait_ms);
                    if (gpu_scores.has_bridge) {
                        scoring_stats.bridge_lookups_gpu += static_cast<uint64_t>(neighbors_per_step);
                    }

                    std::optional<Candidate> best_next;
                    std::optional<FtoState> best_next_state;
                    for (int neighbor = 0; neighbor < neighbors_per_step; ++neighbor) {
                        Candidate next = std::move(candidates[static_cast<size_t>(neighbor)]);
                        apply_rank_walk_gpu_scores(
                            next,
                            gpu_scores,
                            static_cast<size_t>(neighbor),
                            bridge_count);
                        if (orbit_conflict_scoring) {
                            apply_orbit_conflict_metrics(
                                next,
                                child_states[static_cast<size_t>(neighbor)],
                                heuristics,
                                bridge_pdbs_for_scoring,
                                scoring_stats);
                        }
                        consider_candidate(next, seen, top, keep, diversity_mode, unique_states);
                        if (!best_next || candidate_better(next, *best_next)) {
                            best_next = std::move(next);
                            best_next_state = child_states[static_cast<size_t>(neighbor)];
                        }
                        maybe_progress("search", sample_index, total_evaluations);
                    }
                    if (best_next && best_next_state && candidate_better(*best_next, current)) {
                        current = std::move(*best_next);
                        current_state = std::move(*best_next_state);
                    }
                }
            }
            maybe_progress("search", sample_index, total_evaluations, true);
        } else if (mode == "gpu-rank-beam") {
            int sample_index = 0;
            const int total_evaluations = static_cast<int>(beam_evaluations);
            const size_t bridge_count = bridge_pdbs_for_scoring.size();
            CandidateGpuRankMutationWorker rank_worker(*gpu_scorer);
            std::vector<ActiveWalk> active;
            active.reserve(static_cast<size_t>(active_walks));

            for (int walk = 0; walk < active_walks; ++walk) {
                ActiveWalk active_walk;
                active_walk.candidate = make_candidate_staged(
                    random_scramble(rng, scramble_length),
                    sample_index++,
                    heuristics,
                    bridge_pdbs_for_scoring,
                    competitive_floor(top, keep),
                    max_bridge_h,
                    staged_scoring,
                    true,
                    orbit_conflict_scoring,
                    scoring_stats);
                active_walk.state = state_from_scramble(active_walk.candidate.scramble);
                consider_candidate(active_walk.candidate, seen, top, keep, diversity_mode, unique_states);
                active.push_back(std::move(active_walk));
                maybe_progress("search", sample_index, total_evaluations);
            }

            for (int step = 0; step < steps; ++step) {
                const int requested_batch_count =
                    static_cast<int>(active.size()) * beam_neighbors_per_step;
                std::vector<uint64_t> base_edge_ranks;
                std::vector<uint32_t> base_bridge_ranks;
                std::vector<uint8_t> moves;
                std::vector<FtoState> child_states;
                std::vector<uint32_t> parent_indices;
                std::vector<BeamMoveSequence> move_sequences;
                const int reserve_count = beam_unique_moves
                    ? static_cast<int>(active.size()) *
                        std::min(beam_neighbors_per_step, max_unique_append_sequences(beam_expand_depth))
                    : requested_batch_count;
                base_edge_ranks.reserve(static_cast<size_t>(reserve_count));
                base_bridge_ranks.reserve(static_cast<size_t>(reserve_count) * bridge_count);
                moves.reserve(static_cast<size_t>(reserve_count));
                child_states.reserve(static_cast<size_t>(reserve_count));
                parent_indices.reserve(static_cast<size_t>(reserve_count));
                move_sequences.reserve(static_cast<size_t>(reserve_count));

                for (size_t parent_index = 0; parent_index < active.size(); ++parent_index) {
                    const ActiveWalk& walk = active[parent_index];
                    std::vector<BeamMoveSequence> sequences;
                    if (beam_unique_moves) {
                        const int last_face = walk.candidate.scramble.empty()
                            ? -1
                            : move_face(walk.candidate.scramble.back());
                        sequences = unique_append_move_sequences(
                            rng,
                            last_face,
                            beam_expand_depth,
                            beam_neighbors_per_step);
                    } else {
                        sequences.reserve(static_cast<size_t>(beam_neighbors_per_step));
                        std::vector<Move> prefix = walk.candidate.scramble;
                        for (int neighbor = 0; neighbor < beam_neighbors_per_step; ++neighbor) {
                            BeamMoveSequence seq;
                            seq.length = beam_expand_depth;
                            prefix = walk.candidate.scramble;
                            for (int depth = 0; depth < beam_expand_depth; ++depth) {
                                const Move move = random_walk_append_move(rng, prefix);
                                seq.moves[static_cast<size_t>(depth)] =
                                    static_cast<uint8_t>(move_index(move));
                                prefix.push_back(move);
                            }
                            sequences.push_back(seq);
                        }
                    }
                    for (const BeamMoveSequence& sequence : sequences) {
                        FtoState child_state = walk.state;
                        for (int depth = 0; depth < sequence.length; ++depth) {
                            apply_move(
                                child_state,
                                static_cast<Move>(sequence.moves[static_cast<size_t>(depth)]));
                        }

                        base_edge_ranks.push_back(walk.candidate.signature.edge_rank);
                        for (uint32_t rank : walk.candidate.signature.center_bridge_ranks) {
                            base_bridge_ranks.push_back(rank);
                        }
                        moves.push_back(sequence.moves[0]);
                        child_states.push_back(std::move(child_state));
                        parent_indices.push_back(static_cast<uint32_t>(parent_index));
                        move_sequences.push_back(sequence);
                    }
                }
                const int batch_count = static_cast<int>(moves.size());
                scoring_stats.beam_requested_children +=
                    static_cast<uint64_t>(requested_batch_count);
                if (requested_batch_count > batch_count) {
                    scoring_stats.beam_duplicate_children_skipped +=
                        static_cast<uint64_t>(requested_batch_count - batch_count);
                }

                CandidateGpuRankMutationScores prefix_scores;
                for (int depth = 1; depth < beam_expand_depth; ++depth) {
                    const auto prefix_submit_time = std::chrono::steady_clock::now();
                    rank_worker.submit(
                        std::move(base_edge_ranks),
                        std::move(base_bridge_ranks),
                        moves);
                    ++scoring_stats.gpu_batches;
                    scoring_stats.gpu_rank_prefix_mutations += static_cast<uint64_t>(batch_count);
                    gpu_event(
                        "prefix_submit",
                        step,
                        batch_count,
                        sample_index,
                        total_evaluations);
                    prefix_scores = rank_worker.get();
                    const auto prefix_done_time = std::chrono::steady_clock::now();
                    const auto prefix_window_ms =
                        static_cast<long long>(prefix_scores.worker_elapsed_ms);
                    const auto prefix_wait_ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                        prefix_done_time - prefix_submit_time).count();
                    scoring_stats.gpu_rank_mutation_window_ms +=
                        static_cast<uint64_t>(prefix_window_ms);
                    scoring_stats.gpu_rank_mutation_wait_ms +=
                        static_cast<uint64_t>(prefix_wait_ms);
                    gpu_event(
                        "prefix_done",
                        step,
                        batch_count,
                        sample_index,
                        total_evaluations,
                        prefix_window_ms,
                        0,
                        prefix_wait_ms);

                    base_edge_ranks = std::move(prefix_scores.edge.edge_rank);
                    base_bridge_ranks = std::move(prefix_scores.bridge.center_bridge_ranks_flat);
                    moves.resize(static_cast<size_t>(batch_count));
                    for (int i = 0; i < batch_count; ++i) {
                        moves[static_cast<size_t>(i)] =
                            move_sequences[static_cast<size_t>(i)].moves[static_cast<size_t>(depth)];
                    }
                }

                const auto gpu_submit_time = std::chrono::steady_clock::now();
                rank_worker.submit(
                    std::move(base_edge_ranks),
                    std::move(base_bridge_ranks),
                    moves);
                ++scoring_stats.gpu_batches;
                scoring_stats.gpu_rank_mutation_candidates += static_cast<uint64_t>(batch_count);
                gpu_event("submit", step, batch_count, sample_index, total_evaluations);

                const bool use_gpu_prefilter = gpu_prefilter_factor > 0;
                const int batch_sample_start = sample_index;
                std::vector<RankWalkCpuScore> cpu_scores;
                if (!use_gpu_prefilter) {
                    cpu_scores.reserve(static_cast<size_t>(batch_count));
                    for (int i = 0; i < batch_count; ++i) {
                        cpu_scores.push_back(make_rank_walk_cpu_score(
                            child_states[static_cast<size_t>(i)],
                            sample_index++,
                            heuristics));
                    }
                }

                const auto gpu_wait_start = std::chrono::steady_clock::now();
                CandidateGpuRankMutationScores gpu_scores = rank_worker.get();
                const auto gpu_done_time = std::chrono::steady_clock::now();
                const auto cpu_work_ms = static_cast<long long>(
                    std::chrono::duration_cast<std::chrono::milliseconds>(
                        gpu_wait_start - gpu_submit_time).count());
                const auto cpu_wait_ms = static_cast<long long>(
                    std::chrono::duration_cast<std::chrono::milliseconds>(
                        gpu_done_time - gpu_wait_start).count());
                const auto gpu_window_ms = static_cast<long long>(gpu_scores.worker_elapsed_ms);
                const auto cpu_overlap_ms = std::min(cpu_work_ms, gpu_window_ms);
                scoring_stats.gpu_rank_mutation_window_ms += static_cast<uint64_t>(gpu_window_ms);
                scoring_stats.gpu_rank_mutation_wait_ms += static_cast<uint64_t>(cpu_wait_ms);
                gpu_event(
                    "done",
                    step,
                    batch_count,
                    use_gpu_prefilter ? (batch_sample_start + batch_count) : sample_index,
                    total_evaluations,
                    gpu_window_ms,
                    cpu_overlap_ms,
                    cpu_wait_ms);
                if (gpu_scores.has_bridge) {
                    scoring_stats.bridge_lookups_gpu += static_cast<uint64_t>(batch_count);
                }

                std::vector<int> selected_indices;
                if (use_gpu_prefilter) {
                    const int selected_count = std::min<int>(
                        batch_count,
                        std::max(active_walks, active_walks * gpu_prefilter_factor));
                    std::vector<GpuProjectionCandidate> projected;
                    projected.reserve(static_cast<size_t>(batch_count));
                    for (int i = 0; i < batch_count; ++i) {
                        const int edge_h = gpu_scores.edge.edge_h[static_cast<size_t>(i)];
                        const int bridge_h = gpu_scores.has_bridge
                            ? gpu_scores.bridge.center_bridge_h[static_cast<size_t>(i)]
                            : -1;
                        const int pressure = gpu_scores.has_bridge
                            ? gpu_scores.bridge.center_bridge_pressure[static_cast<size_t>(i)]
                            : -1;
                        projected.push_back(GpuProjectionCandidate{
                            i,
                            std::max(edge_h, bridge_h),
                            bridge_h,
                            pressure,
                            edge_h});
                    }
                    if (selected_count < batch_count) {
                        std::nth_element(
                            projected.begin(),
                            projected.begin() + selected_count,
                            projected.end(),
                            gpu_projection_better);
                        projected.resize(static_cast<size_t>(selected_count));
                    }
                    std::sort(projected.begin(), projected.end(), gpu_projection_better);
                    selected_indices.reserve(projected.size());
                    for (const GpuProjectionCandidate& candidate : projected) {
                        selected_indices.push_back(candidate.index);
                    }
                } else {
                    selected_indices.reserve(static_cast<size_t>(batch_count));
                    for (int i = 0; i < batch_count; ++i) {
                        selected_indices.push_back(i);
                    }
                }

                std::vector<ActiveWalk> next_pool;
                const size_t prune_limit = std::max<size_t>(
                    static_cast<size_t>(active_walks) * 4,
                    static_cast<size_t>(1024));
                next_pool.reserve(std::min(static_cast<size_t>(batch_count), prune_limit));
                auto prune_next_pool = [&]() {
                    if (static_cast<int>(next_pool.size()) <= active_walks) return;
                    std::sort(next_pool.begin(), next_pool.end(), [](const ActiveWalk& a, const ActiveWalk& b) {
                        return candidate_better(a.candidate, b.candidate);
                    });
                    next_pool.resize(static_cast<size_t>(active_walks));
                };
                for (int selected_pos = 0; selected_pos < static_cast<int>(selected_indices.size()); ++selected_pos) {
                    const int i = selected_indices[static_cast<size_t>(selected_pos)];
                    RankWalkCpuScore cpu_score = use_gpu_prefilter
                        ? make_rank_walk_cpu_score(
                            child_states[static_cast<size_t>(i)],
                            batch_sample_start + i,
                            heuristics)
                        : cpu_scores[static_cast<size_t>(i)];
                    std::vector<Move> child_scramble =
                        active[parent_indices[static_cast<size_t>(i)]].candidate.scramble;
                    const BeamMoveSequence& sequence = move_sequences[static_cast<size_t>(i)];
                    for (int depth = 0; depth < sequence.length; ++depth) {
                        child_scramble.push_back(
                            static_cast<Move>(sequence.moves[static_cast<size_t>(depth)]));
                    }
                    Candidate next = make_rank_walk_candidate_from_cpu_score(
                        std::move(child_scramble),
                        cpu_score);
                    apply_rank_walk_gpu_scores(
                        next,
                        gpu_scores,
                        static_cast<size_t>(i),
                        bridge_count);
                    if (orbit_conflict_scoring) {
                        apply_orbit_conflict_metrics(
                            next,
                            child_states[static_cast<size_t>(i)],
                            heuristics,
                            bridge_pdbs_for_scoring,
                            scoring_stats);
                    }
                    consider_candidate(next, seen, top, keep, diversity_mode, unique_states);
                    next_pool.push_back(ActiveWalk{
                        std::move(next),
                        child_states[static_cast<size_t>(i)]});
                    if (next_pool.size() >= prune_limit) {
                        prune_next_pool();
                    }
                }
                if (use_gpu_prefilter) {
                    sample_index = batch_sample_start + batch_count;
                }

                if (macro_mutation_rate > 0 && !search_macros.empty()) {
                    for (const ActiveWalk& walk : active) {
                        if (!should_use_macro(rng, macro_mutation_rate, search_macros)) continue;
                        ++scoring_stats.macro_mutation_attempts;
                        const SearchMacro* macro = choose_macro(
                            rng,
                            search_macros,
                            walk.candidate.scramble,
                            scoring_stats);
                        if (macro == nullptr) continue;

                        FtoState macro_state = walk.state;
                        for (Move move : macro->sequence) apply_move(macro_state, move);
                        Candidate next = make_candidate_staged(
                            append_macro_scramble(walk.candidate.scramble, *macro),
                            sample_index++,
                            heuristics,
                            bridge_pdbs_for_scoring,
                            competitive_floor(top, keep),
                            max_bridge_h,
                            staged_scoring,
                            true,
                            orbit_conflict_scoring,
                            scoring_stats);
                        tag_macro_candidate(next, *macro);
                        ++scoring_stats.macro_mutation_candidates;
                        consider_candidate(next, seen, top, keep, diversity_mode, unique_states);
                        next_pool.push_back(ActiveWalk{
                            std::move(next),
                            std::move(macro_state)});
                        if (next_pool.size() >= prune_limit) {
                            prune_next_pool();
                        }
                    }
                }
                maybe_progress("search", sample_index, total_evaluations);

                prune_next_pool();
                active = std::move(next_pool);
            }
            maybe_progress("search", sample_index, total_evaluations, true);
        } else if (mode == "edge-frontier") {
            if (target_edge_depth < 0) {
                target_edge_depth = static_cast<int>(edge_pdb_summarize(*loaded).max_distance);
            }
            std::vector<uint32_t> ranks = sample_edge_frontier_ranks(
                *loaded,
                target_edge_depth,
                samples,
                rng,
                edge_frontier_matches);
            if (ranks.empty()) {
                throw std::runtime_error("no edge PDB ranks found at target edge depth");
            }
            int sample_index = 0;
            for (uint32_t rank : ranks) {
                Candidate c = make_candidate_staged(
                    shortest_edge_scramble_from_pdb(*loaded, rank),
                    sample_index++,
                    heuristics,
                    bridge_pdbs_for_scoring,
                    competitive_floor(top, keep),
                    max_bridge_h,
                    staged_scoring,
                    false,
                    orbit_conflict_scoring,
                    scoring_stats);
                c.name = "edge_frontier_" + std::to_string(rank);
                consider_candidate(std::move(c), seen, top, keep, diversity_mode, unique_states);
                maybe_progress("search", sample_index, static_cast<int>(ranks.size()));
            }
            maybe_progress("search", sample_index, static_cast<int>(ranks.size()), true);
        } else if (mode == "center-bridge-frontier") {
            if (target_center_bridge_depth < 0) {
                for (uint8_t distance : center_bridge->bytes_view()) {
                    if (distance != 0xFF) {
                        target_center_bridge_depth = std::max(
                            target_center_bridge_depth,
                            static_cast<int>(distance));
                    }
                }
            }
            std::vector<uint32_t> ranks = sample_center_bridge_frontier_ranks(
                *center_bridge,
                target_center_bridge_depth,
                samples,
                rng,
                center_bridge_frontier_matches);
            if (ranks.empty()) {
                throw std::runtime_error("no center bridge PDB ranks found at target depth");
            }
            int sample_index = 0;
            for (uint32_t rank : ranks) {
                Candidate c = make_candidate_staged(
                    shortest_center_bridge_scramble_from_pdb(*center_bridge, rank),
                    sample_index++,
                    heuristics,
                    bridge_pdbs_for_scoring,
                    competitive_floor(top, keep),
                    max_bridge_h,
                    staged_scoring,
                    true,
                    orbit_conflict_scoring,
                    scoring_stats);
                c.name = "center_bridge_frontier_" + std::to_string(rank);
                consider_candidate(std::move(c), seen, top, keep, diversity_mode, unique_states);
                maybe_progress("search", sample_index, static_cast<int>(ranks.size()));
            }
            maybe_progress("search", sample_index, static_cast<int>(ranks.size()), true);
        }

        std::sort(top.begin(), top.end(), candidate_better);

        if (prove_max_depth >= 0) {
            int proved = 0;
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
                ++proved;
                maybe_progress("prove", proved, static_cast<int>(top.size()));
            }
            std::sort(top.begin(), top.end(), [](const Candidate& a, const Candidate& b) {
                const int a_score = a.proof_ran && !a.proof.found ? 1000000 + a.initial_h :
                                    (a.proof.found ? a.proof.depth : a.initial_h);
                const int b_score = b.proof_ran && !b.proof.found ? 1000000 + b.initial_h :
                                    (b.proof.found ? b.proof.depth : b.initial_h);
                if (a_score != b_score) return a_score > b_score;
                return candidate_better(a, b);
            });
            maybe_progress("prove", static_cast<int>(top.size()), static_cast<int>(top.size()), true);
        }

        std::ostringstream report;
        if (jsonl) {
            report
                << "{\"candidate_report\":{\"version\":1"
                << ",\"command\":\"" << json_escape(command_line(argc, argv)) << "\""
                << ",\"samples\":" << samples
                << ",\"scramble_length\":" << scramble_length
                << ",\"keep\":" << keep
                << ",\"mode\":\"" << json_escape(mode) << "\""
                << ",\"diversity\":\"" << json_escape(diversity_mode) << "\""
                << ",\"restarts\":" << restarts
                << ",\"active_walks\":" << active_walks
                << ",\"steps\":" << steps
                << ",\"neighbors_per_step\":" << neighbors_per_step
                << ",\"beam_neighbors_per_step\":" << beam_neighbors_per_step
                << ",\"beam_unique_moves\":" << (beam_unique_moves ? "true" : "false")
                << ",\"beam_expand_depth\":" << beam_expand_depth
                << ",\"effective_beam_neighbors_per_step\":" << effective_beam_neighbors_per_step
                << ",\"gpu_target_batch\":" << gpu_target_batch
                << ",\"gpu_prefilter_factor\":" << gpu_prefilter_factor
                << ",\"target_edge_depth\":" << target_edge_depth
                << ",\"edge_frontier_matches\":" << edge_frontier_matches
                << ",\"target_center_bridge_depth\":" << target_center_bridge_depth
                << ",\"center_bridge_frontier_matches\":" << center_bridge_frontier_matches
                << ",\"progress_every\":" << progress_every
                << ",\"staged_scoring\":" << (staged_scoring ? "true" : "false")
                << ",\"orbit_conflict_scoring\":" << (orbit_conflict_scoring ? "true" : "false")
                << ",\"macro_mutation_rate\":" << macro_mutation_rate
                << ",\"macro_count\":" << search_macros.size()
                << ",\"macro_files\":[";
            for (size_t i = 0; i < macro_paths.size(); ++i) {
                if (i != 0) report << ",";
                report << "\"" << json_escape(macro_paths[i]) << "\"";
            }
            report
                << "]"
                << ",\"gpu_score_batch\":" << gpu_score_batch
                << ",\"gpu_progress\":" << (gpu_progress ? "true" : "false")
                << ",\"gpu_scoring_enabled\":" << (gpu_scoring_enabled ? "true" : "false")
                << ",\"prove_max_depth\":" << prove_max_depth
                << ",\"seed\":" << seed
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"center_pair_pdb\":" << (heuristics.center_pair_pdb ? "true" : "false")
                << ",\"center_bridge_pdb\":" << (heuristics.center_bridge_pdb != nullptr ? "true" : "false")
                << ",\"center_bridge_pdb_count\":" << center_bridge_paths.size()
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false");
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
                << "fto_candidate_report_version=1\n"
                << "command=" << quote(command_line(argc, argv)) << "\n"
                << "samples=" << samples << "\n"
                << "scramble_length=" << scramble_length << "\n"
                << "keep=" << keep << "\n"
                << "mode=" << mode << "\n"
                << "diversity=" << diversity_mode << "\n"
                << "restarts=" << restarts << "\n"
                << "active_walks=" << active_walks << "\n"
                << "steps=" << steps << "\n"
                << "neighbors_per_step=" << neighbors_per_step << "\n"
                << "beam_neighbors_per_step=" << beam_neighbors_per_step << "\n"
                << "beam_unique_moves=" << (beam_unique_moves ? "on" : "off") << "\n"
                << "beam_expand_depth=" << beam_expand_depth << "\n"
                << "effective_beam_neighbors_per_step=" << effective_beam_neighbors_per_step << "\n"
                << "gpu_target_batch=" << gpu_target_batch << "\n"
                << "gpu_prefilter_factor=" << gpu_prefilter_factor << "\n"
                << "target_edge_depth=" << target_edge_depth << "\n"
                << "edge_frontier_matches=" << edge_frontier_matches << "\n"
                << "target_center_bridge_depth=" << target_center_bridge_depth << "\n"
                << "center_bridge_frontier_matches=" << center_bridge_frontier_matches << "\n"
                << "progress_every=" << progress_every << "\n"
                << "staged_scoring=" << (staged_scoring ? "on" : "off") << "\n"
                << "orbit_conflict_scoring=" << (orbit_conflict_scoring ? "on" : "off") << "\n"
                << "macro_mutation_rate=" << macro_mutation_rate << "\n"
                << "macro_count=" << search_macros.size() << "\n";
            for (size_t i = 0; i < macro_paths.size(); ++i) {
                report << "macro_file_" << i << "=" << quote(macro_paths[i]) << "\n";
            }
            report
                << "gpu_score_batch=" << gpu_score_batch << "\n"
                << "gpu_progress=" << (gpu_progress ? "on" : "off") << "\n"
                << "gpu_scoring_enabled=" << (gpu_scoring_enabled ? "on" : "off") << "\n"
                << "prove_max_depth=" << prove_max_depth << "\n"
                << "seed=" << seed << "\n"
                << "vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off") << "\n"
                << "center_pdb=" << (heuristics.center_pdb ? "on" : "off") << "\n"
                << "center_pair_pdb=" << (heuristics.center_pair_pdb ? "on" : "off") << "\n"
                << "center_bridge_pdb=" << (heuristics.center_bridge_pdb != nullptr ? "on" : "off") << "\n"
                << "center_bridge_pdb_count=" << center_bridge_paths.size() << "\n"
                << "edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off") << "\n";
            if (heuristics.center_bridge_pdb != nullptr) {
                report
                    << "center_bridge_pdb_path=" << quote(center_bridge_path) << "\n"
                    << "center_bridge_pdb_checksum64="
                    << center_bridge_pdb_checksum64_hex(center_bridge_checksum) << "\n"
                    << "center_bridge_full_orbit=" << center_bridge->spec().full_orbit << "\n"
                    << "center_bridge_mask_orbit=" << center_bridge->spec().mask_orbit << "\n"
                    << "center_bridge_mask_color=" << center_bridge->spec().mask_color << "\n";
                for (size_t i = 0; i < center_bridge_paths.size(); ++i) {
                    report
                        << "center_bridge_pdb_path_" << i << "=" << quote(center_bridge_paths[i]) << "\n"
                        << "center_bridge_pdb_checksum64_" << i << "="
                        << center_bridge_pdb_checksum64_hex(center_bridge_checksums[i]) << "\n";
                }
            }
            if (heuristics.edge_pdb != nullptr) {
                report
                    << "edge_pdb_path=" << quote(pdb_path) << "\n"
                    << "edge_pdb_format=" << pdb_format_name(loaded->format()) << "\n"
                    << "edge_pdb_checksum64=" << edge_pdb_checksum64_hex(pdb_checksum) << "\n";
            }
            report
                << "move_ordering=" << (options.move_ordering ? "on" : "off") << "\n"
                << "commutation_pruning="
                << (options.commutation_pruning ? "on" : "off") << "\n";
        }

        for (size_t i = 0; i < top.size(); ++i) {
            if (jsonl) {
                print_candidate_jsonl(report, top[i], static_cast<int>(i + 1), prove_max_depth);
            } else {
                print_candidate_text(report, top[i], static_cast<int>(i + 1), prove_max_depth);
            }
        }

        if (jsonl) {
            report
                << "{\"summary\":{\"samples\":" << samples
                << ",\"unique_states\":" << unique_states
                << ",\"kept\":" << top.size()
                << ",\"scramble_length\":" << scramble_length
                << ",\"seed\":" << seed
                << ",\"mode\":\"" << json_escape(mode) << "\""
                << ",\"diversity\":\"" << json_escape(diversity_mode) << "\""
                << ",\"restarts\":" << restarts
                << ",\"active_walks\":" << active_walks
                << ",\"steps\":" << steps
                << ",\"neighbors_per_step\":" << neighbors_per_step
                << ",\"beam_neighbors_per_step\":" << beam_neighbors_per_step
                << ",\"beam_unique_moves\":" << (beam_unique_moves ? "true" : "false")
                << ",\"beam_expand_depth\":" << beam_expand_depth
                << ",\"effective_beam_neighbors_per_step\":" << effective_beam_neighbors_per_step
                << ",\"gpu_target_batch\":" << gpu_target_batch
                << ",\"gpu_prefilter_factor\":" << gpu_prefilter_factor
                << ",\"target_edge_depth\":" << target_edge_depth
                << ",\"edge_frontier_matches\":" << edge_frontier_matches
                << ",\"target_center_bridge_depth\":" << target_center_bridge_depth
                << ",\"center_bridge_frontier_matches\":" << center_bridge_frontier_matches
                << ",\"progress_every\":" << progress_every
                << ",\"staged_scoring\":" << (staged_scoring ? "true" : "false")
                << ",\"orbit_conflict_scoring\":" << (orbit_conflict_scoring ? "true" : "false")
                << ",\"macro_mutation_rate\":" << macro_mutation_rate
                << ",\"macro_count\":" << search_macros.size()
                << ",\"gpu_score_batch\":" << gpu_score_batch
                << ",\"gpu_progress\":" << (gpu_progress ? "true" : "false")
                << ",\"gpu_scoring_enabled\":" << (gpu_scoring_enabled ? "true" : "false")
                << ",\"bridge_lookups_cpu\":" << scoring_stats.bridge_lookups_cpu
                << ",\"bridge_lookups_gpu\":" << scoring_stats.bridge_lookups_gpu
                << ",\"bridge_skipped_by_stage\":" << scoring_stats.bridge_skipped_by_stage
                << ",\"gpu_batches\":" << scoring_stats.gpu_batches
                << ",\"gpu_rank_mutation_candidates\":" << scoring_stats.gpu_rank_mutation_candidates
                << ",\"gpu_rank_prefix_mutations\":" << scoring_stats.gpu_rank_prefix_mutations
                << ",\"gpu_rank_mutation_avg_batch\":"
                << (scoring_stats.gpu_batches == 0
                    ? 0
                    : scoring_stats.gpu_rank_mutation_candidates / scoring_stats.gpu_batches)
                << ",\"gpu_rank_mutation_window_ms\":" << scoring_stats.gpu_rank_mutation_window_ms
                << ",\"gpu_rank_mutation_wait_ms\":" << scoring_stats.gpu_rank_mutation_wait_ms
                << ",\"beam_requested_children\":" << scoring_stats.beam_requested_children
                << ",\"beam_duplicate_children_skipped\":"
                << scoring_stats.beam_duplicate_children_skipped
                << ",\"orbit_conflict_scored\":" << scoring_stats.orbit_conflict_scored
                << ",\"orbit_conflict_child_scores\":" << scoring_stats.orbit_conflict_child_scores
                << ",\"macro_mutation_attempts\":" << scoring_stats.macro_mutation_attempts
                << ",\"macro_mutation_candidates\":" << scoring_stats.macro_mutation_candidates
                << ",\"macro_mutation_skipped_boundary\":"
                << scoring_stats.macro_mutation_skipped_boundary
                << ",\"vertex_pdb\":" << (heuristics.vertex_pdb ? "true" : "false")
                << ",\"center_pdb\":" << (heuristics.center_pdb ? "true" : "false")
                << ",\"center_pair_pdb\":" << (heuristics.center_pair_pdb ? "true" : "false")
                << ",\"center_bridge_pdb\":" << (heuristics.center_bridge_pdb != nullptr ? "true" : "false")
                << ",\"center_bridge_pdb_count\":" << center_bridge_paths.size()
                << ",\"edge_pdb\":" << (heuristics.edge_pdb != nullptr ? "true" : "false");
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
                << "summary samples=" << samples
                << " unique_states=" << unique_states
                << " kept=" << top.size()
                << " scramble_length=" << scramble_length
                << " seed=" << seed
                << " mode=" << mode
                << " diversity=" << diversity_mode
                << " restarts=" << restarts
                << " active_walks=" << active_walks
                << " steps=" << steps
                << " neighbors_per_step=" << neighbors_per_step
                << " beam_neighbors_per_step=" << beam_neighbors_per_step
                << " beam_unique_moves=" << (beam_unique_moves ? "on" : "off")
                << " beam_expand_depth=" << beam_expand_depth
                << " effective_beam_neighbors_per_step=" << effective_beam_neighbors_per_step
                << " gpu_target_batch=" << gpu_target_batch
                << " gpu_prefilter_factor=" << gpu_prefilter_factor
                << " target_edge_depth=" << target_edge_depth
                << " edge_frontier_matches=" << edge_frontier_matches
                << " target_center_bridge_depth=" << target_center_bridge_depth
                << " center_bridge_frontier_matches=" << center_bridge_frontier_matches
                << " progress_every=" << progress_every
                << " staged_scoring=" << (staged_scoring ? "on" : "off")
                << " orbit_conflict_scoring=" << (orbit_conflict_scoring ? "on" : "off")
                << " macro_mutation_rate=" << macro_mutation_rate
                << " macro_count=" << search_macros.size()
                << " gpu_score_batch=" << gpu_score_batch
                << " gpu_progress=" << (gpu_progress ? "on" : "off")
                << " gpu_scoring_enabled=" << (gpu_scoring_enabled ? "on" : "off")
                << " bridge_lookups_cpu=" << scoring_stats.bridge_lookups_cpu
                << " bridge_lookups_gpu=" << scoring_stats.bridge_lookups_gpu
                << " bridge_skipped_by_stage=" << scoring_stats.bridge_skipped_by_stage
                << " gpu_batches=" << scoring_stats.gpu_batches
                << " gpu_rank_mutation_candidates=" << scoring_stats.gpu_rank_mutation_candidates
                << " gpu_rank_prefix_mutations=" << scoring_stats.gpu_rank_prefix_mutations
                << " gpu_rank_mutation_avg_batch="
                << (scoring_stats.gpu_batches == 0
                    ? 0
                    : scoring_stats.gpu_rank_mutation_candidates / scoring_stats.gpu_batches)
                << " gpu_rank_mutation_window_ms=" << scoring_stats.gpu_rank_mutation_window_ms
                << " gpu_rank_mutation_wait_ms=" << scoring_stats.gpu_rank_mutation_wait_ms
                << " beam_requested_children=" << scoring_stats.beam_requested_children
                << " beam_duplicate_children_skipped=" << scoring_stats.beam_duplicate_children_skipped
                << " orbit_conflict_scored=" << scoring_stats.orbit_conflict_scored
                << " orbit_conflict_child_scores=" << scoring_stats.orbit_conflict_child_scores
                << " macro_mutation_attempts=" << scoring_stats.macro_mutation_attempts
                << " macro_mutation_candidates=" << scoring_stats.macro_mutation_candidates
                << " macro_mutation_skipped_boundary="
                << scoring_stats.macro_mutation_skipped_boundary
                << " vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off")
                << " center_pdb=" << (heuristics.center_pdb ? "on" : "off")
                << " center_pair_pdb=" << (heuristics.center_pair_pdb ? "on" : "off")
                << " center_bridge_pdb=" << (heuristics.center_bridge_pdb != nullptr ? "on" : "off")
                << " center_bridge_pdb_count=" << center_bridge_paths.size()
                << " edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off")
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
        if (!candidates_out_path.empty()) {
            const std::filesystem::path out_path(candidates_out_path);
            if (out_path.has_parent_path()) {
                std::filesystem::create_directories(out_path.parent_path());
            }
            std::ofstream out(candidates_out_path, std::ios::binary);
            if (!out) throw std::runtime_error("could not write candidate report: " + candidates_out_path);
            out.write(report_text.data(), static_cast<std::streamsize>(report_text.size()));
        }
        std::cout << report_text;

        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
