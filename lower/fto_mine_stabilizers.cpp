#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#include "fto/alg.h"
#include "fto/ida.h"
#include "fto/rank.h"
#include "fto/state.h"

using namespace fto;

namespace {

struct SequenceRecord {
    uint64_t packed = 0;
    uint8_t length = 0;
    uint64_t edge_rank = 0;
    uint32_t vertex_rank = 0;
    std::array<uint32_t, 2> center_ranks{};
};

struct MacroResult {
    std::vector<Move> sequence;
    std::vector<Move> source_a;
    std::vector<Move> source_b;
    int score = 0;
    int length = 0;
    int center_h = 0;
    int center0_h = 0;
    int center1_h = 0;
    int center_pair_h = 0;
    int vertex_h = 0;
    int center_moved_slots = 0;
    int vertex_moved_slots = 0;
    uint64_t edge_rank = 0;
    uint32_t vertex_rank = 0;
    std::array<uint32_t, 2> center_ranks{};
};

struct Stats {
    uint64_t generated_sequences = 0;
    uint64_t edge_buckets = 0;
    uint64_t pairs_considered = 0;
    uint64_t pairs_skipped_boundary = 0;
    uint64_t duplicate_macros = 0;
    uint64_t non_neutral_rejected = 0;
    uint64_t trivial_rejected = 0;
    uint64_t macros_scored = 0;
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

void print_usage() {
    std::cout
        << "fto_mine_stabilizers [--max-depth N] [--per-edge-limit N] [--keep N]\n"
        << "                     [--jsonl] [--out path] [--progress-every N]\n\n"
        << "Mines short edge-neutral macros by pairing reduced move sequences with\n"
        << "matching edge effects. Output macros are for candidate generation and\n"
        << "phase experiments, not verifier pruning rules.\n";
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

std::string command_line(int argc, char** argv) {
    std::ostringstream out;
    for (int i = 0; i < argc; ++i) {
        if (i != 0) out << ' ';
        out << argv[i];
    }
    return out.str();
}

uint64_t pack_sequence(const std::vector<Move>& sequence) {
    if (sequence.size() > 15) {
        throw std::runtime_error("sequence packing supports at most 15 moves");
    }
    uint64_t packed = 0;
    for (size_t i = 0; i < sequence.size(); ++i) {
        packed |= static_cast<uint64_t>(move_index(sequence[i])) << (i * 4);
    }
    return packed;
}

std::vector<Move> unpack_sequence(uint64_t packed, uint8_t length) {
    std::vector<Move> out;
    out.reserve(length);
    for (uint8_t i = 0; i < length; ++i) {
        out.push_back(static_cast<Move>((packed >> (i * 4)) & 0xFull));
    }
    return out;
}

bool reduced_boundary_ok(const std::vector<Move>& a, const std::vector<Move>& b) {
    if (a.empty() || b.empty()) return false;
    return move_face(a.back()) != move_face(b.back());
}

std::string macro_key(const std::vector<Move>& macro) {
    return format_alg(macro);
}

int count_center_moved_slots(const FtoState& state) {
    const FtoState solved = FtoState::solved();
    int count = 0;
    for (int i = 0; i < kNumCenters; ++i) {
        if (state.center_color[i] != solved.center_color[i]) ++count;
    }
    return count;
}

int count_vertex_moved_slots(const FtoState& state) {
    const FtoState solved = FtoState::solved();
    int count = 0;
    for (int i = 0; i < kNumVertices; ++i) {
        if (state.vertex_perm[i] != solved.vertex_perm[i] ||
            state.vertex_ori[i] != solved.vertex_ori[i]) {
            ++count;
        }
    }
    return count;
}

FtoState apply_alg_to_solved(const std::vector<Move>& sequence) {
    FtoState state = FtoState::solved();
    for (Move move : sequence) apply_move(state, move);
    return state;
}

bool macro_better(const MacroResult& a, const MacroResult& b) {
    if (a.score != b.score) return a.score > b.score;
    if (a.center_pair_h != b.center_pair_h) return a.center_pair_h > b.center_pair_h;
    if (a.center_h != b.center_h) return a.center_h > b.center_h;
    if (a.vertex_h != b.vertex_h) return a.vertex_h > b.vertex_h;
    if (a.length != b.length) return a.length < b.length;
    return format_alg(a.sequence) < format_alg(b.sequence);
}

void prune_results(std::vector<MacroResult>& results, int keep) {
    const size_t max_size = static_cast<size_t>(std::max(keep * 4, keep));
    if (results.size() <= max_size) return;
    std::sort(results.begin(), results.end(), macro_better);
    results.resize(static_cast<size_t>(keep));
}

void consider_macro(
    const SequenceRecord& a,
    const SequenceRecord& b,
    uint64_t solved_edge_rank,
    int keep,
    std::unordered_set<std::string>& seen,
    std::vector<MacroResult>& results,
    Stats& stats) {
    ++stats.pairs_considered;

    const std::vector<Move> seq_a = unpack_sequence(a.packed, a.length);
    const std::vector<Move> seq_b = unpack_sequence(b.packed, b.length);
    if (!reduced_boundary_ok(seq_a, seq_b)) {
        ++stats.pairs_skipped_boundary;
        return;
    }

    std::vector<Move> macro = seq_a;
    std::vector<Move> inverse_b = invert_alg(seq_b);
    macro.insert(macro.end(), inverse_b.begin(), inverse_b.end());

    const std::string key = macro_key(macro);
    if (!seen.insert(key).second) {
        ++stats.duplicate_macros;
        return;
    }

    const FtoState state = apply_alg_to_solved(macro);
    const uint64_t edge_rank = rank_edges_even_12(state.edge_perm);
    if (edge_rank != solved_edge_rank) {
        ++stats.non_neutral_rejected;
        return;
    }
    if (state.is_solved()) {
        ++stats.trivial_rejected;
        return;
    }

    const auto center_distances = center_orbit_pdb_distances(state);
    MacroResult result;
    result.sequence = std::move(macro);
    result.source_a = std::move(seq_a);
    result.source_b = std::move(seq_b);
    result.length = static_cast<int>(result.sequence.size());
    result.edge_rank = edge_rank;
    result.vertex_rank = rank_vertices_raw(state);
    result.center_ranks = rank_regular_centers(state);
    result.center0_h = center_distances[0];
    result.center1_h = center_distances[1];
    result.center_h = std::max(result.center0_h, result.center1_h);
    result.center_pair_h = center_pair_pdb_distance(state);
    result.vertex_h = vertex_pdb_distance(state);
    result.center_moved_slots = count_center_moved_slots(state);
    result.vertex_moved_slots = count_vertex_moved_slots(state);
    result.score =
        result.center_pair_h * 1000 +
        result.center_h * 300 +
        result.vertex_h * 100 +
        result.center_moved_slots * 10 +
        result.vertex_moved_slots * 5 -
        result.length * 3;

    results.push_back(std::move(result));
    ++stats.macros_scored;
    prune_results(results, keep);
}

SequenceRecord make_record(const std::vector<Move>& sequence, const FtoState& state) {
    SequenceRecord record;
    record.packed = pack_sequence(sequence);
    record.length = static_cast<uint8_t>(sequence.size());
    record.edge_rank = rank_edges_even_12(state.edge_perm);
    record.vertex_rank = rank_vertices_raw(state);
    record.center_ranks = rank_regular_centers(state);
    return record;
}

void enumerate_sequences(
    int max_depth,
    int per_edge_limit,
    int keep,
    int progress_every,
    uint64_t solved_edge_rank,
    FtoState& state,
    std::vector<Move>& path,
    int last_face,
    std::unordered_map<uint64_t, std::vector<SequenceRecord>>& by_edge,
    std::unordered_set<std::string>& seen_macros,
    std::vector<MacroResult>& results,
    Stats& stats) {
    if (!path.empty()) {
        SequenceRecord record = make_record(path, state);
        std::vector<SequenceRecord>& bucket = by_edge[record.edge_rank];
        for (const SequenceRecord& existing : bucket) {
            consider_macro(record, existing, solved_edge_rank, keep, seen_macros, results, stats);
        }
        if (static_cast<int>(bucket.size()) < per_edge_limit) {
            bucket.push_back(record);
        }

        ++stats.generated_sequences;
        if (progress_every > 0 &&
            (stats.generated_sequences % static_cast<uint64_t>(progress_every)) == 0) {
            std::cerr
                << "stabilizer_progress generated=" << stats.generated_sequences
                << " edge_buckets=" << by_edge.size()
                << " pairs=" << stats.pairs_considered
                << " macros=" << stats.macros_scored
                << "\n";
        }
    }

    if (static_cast<int>(path.size()) >= max_depth) return;

    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        const int face = move_face(move);
        if (face == last_face) continue;

        apply_move(state, move);
        path.push_back(move);
        enumerate_sequences(
            max_depth,
            per_edge_limit,
            keep,
            progress_every,
            solved_edge_rank,
            state,
            path,
            face,
            by_edge,
            seen_macros,
            results,
            stats);
        path.pop_back();
        apply_move(state, invert_move(move));
    }
}

void print_text(std::ostream& out, const std::vector<MacroResult>& results, const Stats& stats) {
    out
        << "fto_stabilizer_macro_report_version=1\n"
        << "neutral_orbit=edge\n"
        << "generated_sequences=" << stats.generated_sequences << "\n"
        << "edge_buckets=" << stats.edge_buckets << "\n"
        << "pairs_considered=" << stats.pairs_considered << "\n"
        << "pairs_skipped_boundary=" << stats.pairs_skipped_boundary << "\n"
        << "duplicate_macros=" << stats.duplicate_macros << "\n"
        << "non_neutral_rejected=" << stats.non_neutral_rejected << "\n"
        << "trivial_rejected=" << stats.trivial_rejected << "\n"
        << "macros_scored=" << stats.macros_scored << "\n"
        << "kept=" << results.size() << "\n";

    for (size_t i = 0; i < results.size(); ++i) {
        const MacroResult& m = results[i];
        out
            << "macro rank=" << (i + 1)
            << " score=" << m.score
            << " length=" << m.length
            << " center_h=" << m.center_h
            << " center0_h=" << m.center0_h
            << " center1_h=" << m.center1_h
            << " center_pair_h=" << m.center_pair_h
            << " vertex_h=" << m.vertex_h
            << " center_moved_slots=" << m.center_moved_slots
            << " vertex_moved_slots=" << m.vertex_moved_slots
            << " edge_rank=" << m.edge_rank
            << " vertex_rank=" << m.vertex_rank
            << " center_ranks=" << m.center_ranks[0] << "," << m.center_ranks[1]
            << " sequence=" << quote(format_alg(m.sequence))
            << " inverse=" << quote(format_alg(invert_alg(m.sequence)))
            << " source_a=" << quote(format_alg(m.source_a))
            << " source_b=" << quote(format_alg(m.source_b))
            << "\n";
    }
}

void print_jsonl(
    std::ostream& out,
    const std::vector<MacroResult>& results,
    const Stats& stats,
    int argc,
    char** argv,
    int max_depth,
    int per_edge_limit,
    int keep) {
    out
        << "{\"stabilizer_macro_report\":{\"version\":1"
        << ",\"command\":\"" << json_escape(command_line(argc, argv)) << "\""
        << ",\"neutral_orbit\":\"edge\""
        << ",\"max_depth\":" << max_depth
        << ",\"per_edge_limit\":" << per_edge_limit
        << ",\"keep\":" << keep
        << ",\"generated_sequences\":" << stats.generated_sequences
        << ",\"edge_buckets\":" << stats.edge_buckets
        << ",\"pairs_considered\":" << stats.pairs_considered
        << ",\"pairs_skipped_boundary\":" << stats.pairs_skipped_boundary
        << ",\"duplicate_macros\":" << stats.duplicate_macros
        << ",\"non_neutral_rejected\":" << stats.non_neutral_rejected
        << ",\"trivial_rejected\":" << stats.trivial_rejected
        << ",\"macros_scored\":" << stats.macros_scored
        << ",\"kept\":" << results.size()
        << "}}\n";

    for (size_t i = 0; i < results.size(); ++i) {
        const MacroResult& m = results[i];
        out
            << "{\"rank\":" << (i + 1)
            << ",\"score\":" << m.score
            << ",\"neutral_orbit\":\"edge\""
            << ",\"length\":" << m.length
            << ",\"sequence\":\"" << json_escape(format_alg(m.sequence)) << "\""
            << ",\"inverse\":\"" << json_escape(format_alg(invert_alg(m.sequence))) << "\""
            << ",\"source_a\":\"" << json_escape(format_alg(m.source_a)) << "\""
            << ",\"source_b\":\"" << json_escape(format_alg(m.source_b)) << "\""
            << ",\"edge_rank\":" << m.edge_rank
            << ",\"vertex_rank\":" << m.vertex_rank
            << ",\"center_ranks\":[" << m.center_ranks[0] << "," << m.center_ranks[1] << "]"
            << ",\"center_h\":" << m.center_h
            << ",\"center0_h\":" << m.center0_h
            << ",\"center1_h\":" << m.center1_h
            << ",\"center_pair_h\":" << m.center_pair_h
            << ",\"vertex_h\":" << m.vertex_h
            << ",\"center_moved_slots\":" << m.center_moved_slots
            << ",\"vertex_moved_slots\":" << m.vertex_moved_slots
            << "}\n";
    }

    out
        << "{\"summary\":{\"generated_sequences\":" << stats.generated_sequences
        << ",\"edge_buckets\":" << stats.edge_buckets
        << ",\"pairs_considered\":" << stats.pairs_considered
        << ",\"pairs_skipped_boundary\":" << stats.pairs_skipped_boundary
        << ",\"duplicate_macros\":" << stats.duplicate_macros
        << ",\"non_neutral_rejected\":" << stats.non_neutral_rejected
        << ",\"trivial_rejected\":" << stats.trivial_rejected
        << ",\"macros_scored\":" << stats.macros_scored
        << ",\"kept\":" << results.size()
        << "}}\n";
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const int max_depth = int_arg(argc, argv, "--max-depth", 5);
        const int per_edge_limit = int_arg(argc, argv, "--per-edge-limit", 8);
        const int keep = int_arg(argc, argv, "--keep", 200);
        const int progress_every = int_arg(argc, argv, "--progress-every", 0);
        const bool jsonl = has_arg(argc, argv, "--jsonl");
        const std::string out_path = arg_value(argc, argv, "--out");

        if (max_depth < 1 || max_depth > 15) {
            throw std::runtime_error("--max-depth must be between 1 and 15");
        }
        if (per_edge_limit < 1) throw std::runtime_error("--per-edge-limit must be positive");
        if (keep < 1) throw std::runtime_error("--keep must be positive");
        if (progress_every < 0) throw std::runtime_error("--progress-every must be nonnegative");

        const uint64_t solved_edge_rank = rank_edges_even_12(FtoState::solved().edge_perm);
        std::unordered_map<uint64_t, std::vector<SequenceRecord>> by_edge;
        by_edge.reserve(1u << 20);
        std::unordered_set<std::string> seen_macros;
        std::vector<MacroResult> results;
        results.reserve(static_cast<size_t>(keep));
        Stats stats;

        FtoState state = FtoState::solved();
        std::vector<Move> path;
        path.reserve(static_cast<size_t>(max_depth));
        enumerate_sequences(
            max_depth,
            per_edge_limit,
            keep,
            progress_every,
            solved_edge_rank,
            state,
            path,
            -1,
            by_edge,
            seen_macros,
            results,
            stats);
        stats.edge_buckets = static_cast<uint64_t>(by_edge.size());
        std::sort(results.begin(), results.end(), macro_better);
        if (static_cast<int>(results.size()) > keep) {
            results.resize(static_cast<size_t>(keep));
        }

        std::ostringstream report;
        if (jsonl) {
            print_jsonl(report, results, stats, argc, argv, max_depth, per_edge_limit, keep);
        } else {
            print_text(report, results, stats);
        }

        const std::string text = report.str();
        if (!out_path.empty()) {
            const std::filesystem::path path_out(out_path);
            if (path_out.has_parent_path()) {
                std::filesystem::create_directories(path_out.parent_path());
            }
            std::ofstream out(out_path, std::ios::binary);
            if (!out) throw std::runtime_error("could not write output: " + out_path);
            out.write(text.data(), static_cast<std::streamsize>(text.size()));
        }
        std::cout << text;
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
