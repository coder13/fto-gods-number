#include <algorithm>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <memory>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include "fto/candidate_score.h"
#include "fto/center_bridge.h"
#include "fto/ida.h"
#include "fto/move.h"
#include "fto/pdb.h"
#include "fto/rank.h"
#include "fto/state.h"

using namespace fto;

namespace {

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
    return value.empty() ? fallback : std::stoi(value);
}

uint64_t uint64_arg(int argc, char** argv, const std::string& key, uint64_t fallback) {
    const std::string value = arg_value(argc, argv, key);
    return value.empty() ? fallback : static_cast<uint64_t>(std::stoull(value));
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

std::string command_line(int argc, char** argv) {
    std::ostringstream out;
    for (int i = 0; i < argc; ++i) {
        if (i != 0) out << ' ';
        out << argv[i];
    }
    return out.str();
}

void print_usage() {
    std::cout
        << "fto_benchmark_candidates --edge-pdb path --center-bridge-pdb path...\n"
        << "                         [--states N] [--scramble-length N] [--batch N]\n"
        << "                         [--iterations N] [--warmup N] [--seed N]\n"
        << "                         [--neighbor-batch N] [--jsonl]\n\n"
        << "Benchmarks CUDA candidate edge/bridge score batches for comparable GPU throughput.\n";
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
        out.push_back(make_move(face, dir_dist(rng) != 0));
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

FtoState state_from_scramble(const std::vector<Move>& scramble) {
    FtoState state = FtoState::solved();
    for (Move move : scramble) apply_move(state, move);
    return state;
}

struct BenchInput {
    std::vector<uint64_t> edge_ranks;
    std::vector<uint32_t> bridge_ranks;
};

struct RankWalkBenchInput {
    std::vector<uint64_t> base_edge_ranks;
    std::vector<uint32_t> base_bridge_ranks;
    std::vector<uint8_t> moves;
    std::vector<FtoState> child_states;
};

BenchInput make_random_input(
    int states,
    int scramble_length,
    const std::vector<const CenterBridgePdb*>& bridges,
    std::mt19937_64& rng) {
    BenchInput input;
    input.edge_ranks.reserve(static_cast<size_t>(states));
    input.bridge_ranks.reserve(static_cast<size_t>(states) * bridges.size());
    for (int i = 0; i < states; ++i) {
        const FtoState state = state_from_scramble(random_scramble(rng, scramble_length));
        input.edge_ranks.push_back(rank_edges_even_12(state.edge_perm));
        for (const CenterBridgePdb* pdb : bridges) {
            input.bridge_ranks.push_back(static_cast<uint32_t>(
                rank_center_bridge_projection(state, pdb->spec())));
        }
    }
    return input;
}

BenchInput make_neighbor_input(
    int groups,
    int neighbor_batch,
    int scramble_length,
    const std::vector<const CenterBridgePdb*>& bridges,
    std::mt19937_64& rng) {
    BenchInput input;
    const int states = groups * neighbor_batch;
    input.edge_ranks.reserve(static_cast<size_t>(states));
    input.bridge_ranks.reserve(static_cast<size_t>(states) * bridges.size());
    for (int group = 0; group < groups; ++group) {
        const std::vector<Move> base = random_scramble(rng, scramble_length);
        for (int neighbor = 0; neighbor < neighbor_batch; ++neighbor) {
            const FtoState state = state_from_scramble(mutated_scramble(rng, base));
            input.edge_ranks.push_back(rank_edges_even_12(state.edge_perm));
            for (const CenterBridgePdb* pdb : bridges) {
                input.bridge_ranks.push_back(static_cast<uint32_t>(
                    rank_center_bridge_projection(state, pdb->spec())));
            }
        }
    }
    return input;
}

RankWalkBenchInput make_rank_walk_input(
    int states,
    int scramble_length,
    const std::vector<const CenterBridgePdb*>& bridges,
    std::mt19937_64& rng) {
    RankWalkBenchInput input;
    input.base_edge_ranks.reserve(static_cast<size_t>(states));
    input.base_bridge_ranks.reserve(static_cast<size_t>(states) * bridges.size());
    input.moves.reserve(static_cast<size_t>(states));
    input.child_states.reserve(static_cast<size_t>(states));
    std::uniform_int_distribution<int> move_dist(0, kNumMoves - 1);
    for (int i = 0; i < states; ++i) {
        FtoState base = state_from_scramble(random_scramble(rng, scramble_length));
        input.base_edge_ranks.push_back(rank_edges_even_12(base.edge_perm));
        for (const CenterBridgePdb* pdb : bridges) {
            input.base_bridge_ranks.push_back(static_cast<uint32_t>(
                rank_center_bridge_projection(base, pdb->spec())));
        }
        const Move move = static_cast<Move>(move_dist(rng));
        input.moves.push_back(static_cast<uint8_t>(move_index(move)));
        apply_move(base, move);
        input.child_states.push_back(std::move(base));
    }
    return input;
}

void validate_edge_mutation_scores(
    const BenchInput& input,
    const EdgePdb& edge_pdb,
    const CandidateGpuScorer& scorer) {
    const size_t n = std::min<size_t>(input.edge_ranks.size(), 32);
    if (n == 0) return;
    std::vector<uint64_t> base(n);
    std::vector<uint8_t> moves(n);
    for (size_t i = 0; i < n; ++i) {
        base[i] = input.edge_ranks[i];
        moves[i] = static_cast<uint8_t>(i % kNumMoves);
    }
    const CandidateGpuEdgeMutationScores gpu = scorer.score_edge_mutations(base, moves);
    const MoveTables& tables = move_tables();
    for (size_t i = 0; i < n; ++i) {
        const auto edge_perm = unrank_edges_even_12(base[i]);
        std::array<uint8_t, kNumEdges> child{};
        const int mi = static_cast<int>(moves[i]);
        for (int src = 0; src < kNumEdges; ++src) {
            child[tables.edge_dst[mi][src]] = edge_perm[src];
        }
        const uint64_t expected_rank = rank_edges_even_12(child);
        const int expected_h = edge_pdb.is_set(expected_rank)
            ? static_cast<int>(edge_pdb.get(expected_rank))
            : -1;
        if (gpu.edge_rank[i] != expected_rank || gpu.edge_h[i] != expected_h) {
            std::ostringstream msg;
            msg << "GPU edge mutation validation failed at sample " << i
                << ": rank got " << gpu.edge_rank[i] << " expected " << expected_rank
                << ", h got " << gpu.edge_h[i] << " expected " << expected_h;
            throw std::runtime_error(msg.str());
        }
    }
}

uint64_t checksum_scores(const CandidateGpuScores& scores) {
    uint64_t hash = 1469598103934665603ull;
    auto mix = [&](uint64_t value) {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    for (int value : scores.edge_h) mix(static_cast<uint64_t>(value + 257));
    for (int value : scores.center_bridge_h) mix(static_cast<uint64_t>(value + 257));
    for (int value : scores.center_bridge_pressure) mix(static_cast<uint64_t>(value + 257));
    for (uint8_t value : scores.center_bridge_distances_flat) mix(value);
    return hash;
}

uint64_t checksum_scores(const CandidateGpuEdgeMutationScores& scores) {
    uint64_t hash = 1469598103934665603ull;
    auto mix = [&](uint64_t value) {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    for (uint64_t value : scores.edge_rank) mix(value);
    for (int value : scores.edge_h) mix(static_cast<uint64_t>(value + 257));
    return hash;
}

uint64_t checksum_scores(const CandidateGpuBridgeMutationScores& scores) {
    uint64_t hash = 1469598103934665603ull;
    auto mix = [&](uint64_t value) {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    for (uint32_t value : scores.center_bridge_ranks_flat) mix(value);
    for (int value : scores.center_bridge_h) mix(static_cast<uint64_t>(value + 257));
    for (int value : scores.center_bridge_pressure) mix(static_cast<uint64_t>(value + 257));
    for (uint8_t value : scores.center_bridge_distances_flat) mix(value);
    return hash;
}

uint64_t checksum_scores(const CandidateGpuRankMutationScores& scores) {
    uint64_t hash = checksum_scores(scores.edge);
    auto mix = [&](uint64_t value) {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    mix(scores.has_bridge ? 1ull : 0ull);
    if (scores.has_bridge) {
        mix(checksum_scores(scores.bridge));
    }
    return hash;
}

uint64_t checksum_cpu_projection_scores(const std::vector<FtoState>& states) {
    uint64_t hash = 1469598103934665603ull;
    auto mix = [&](uint64_t value) {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    for (const FtoState& state : states) {
        mix(rank_vertices_raw(state));
        const auto centers = rank_regular_centers(state);
        mix(centers[0]);
        mix(centers[1]);
        mix(static_cast<uint64_t>(vertex_pdb_distance(state) + 257));
        mix(static_cast<uint64_t>(center_pdb_distance(state) + 257));
        mix(static_cast<uint64_t>(center_pair_pdb_distance(state) + 257));
    }
    return hash;
}

void validate_bridge_mutation_scores(
    const BenchInput& input,
    const std::vector<const CenterBridgePdb*>& bridges,
    const CandidateGpuScorer& scorer) {
    const size_t bridge_count = bridges.size();
    const size_t n = std::min<size_t>(input.edge_ranks.size(), 32);
    if (n == 0 || bridge_count == 0) return;
    std::vector<uint32_t> base(n * bridge_count);
    std::vector<uint8_t> moves(n);
    for (size_t i = 0; i < n; ++i) {
        moves[i] = static_cast<uint8_t>(i % kNumMoves);
        for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
            base[i * bridge_count + bridge] = input.bridge_ranks[i * bridge_count + bridge];
        }
    }
    const CandidateGpuBridgeMutationScores gpu = scorer.score_bridge_mutations(base, moves);
    for (size_t i = 0; i < n; ++i) {
        int expected_h = -1;
        int expected_pressure = 0;
        for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
            const uint64_t expected_rank = center_bridge_moved_rank(
                bridges[bridge]->spec(),
                base[i * bridge_count + bridge],
                static_cast<Move>(moves[i]));
            const uint8_t expected_distance = bridges[bridge]->get(expected_rank);
            const size_t flat = i * bridge_count + bridge;
            if (gpu.center_bridge_ranks_flat[flat] != expected_rank ||
                gpu.center_bridge_distances_flat[flat] != expected_distance) {
                std::ostringstream msg;
                msg << "GPU bridge mutation validation failed at sample " << i
                    << " bridge " << bridge
                    << ": rank got " << gpu.center_bridge_ranks_flat[flat]
                    << " expected " << expected_rank
                    << ", distance got " << static_cast<int>(gpu.center_bridge_distances_flat[flat])
                    << " expected " << static_cast<int>(expected_distance);
                throw std::runtime_error(msg.str());
            }
            if (expected_distance != 0xFFu) {
                expected_h = std::max(expected_h, static_cast<int>(expected_distance));
                expected_pressure += static_cast<int>(expected_distance);
            }
        }
        if (gpu.center_bridge_h[i] != expected_h ||
            gpu.center_bridge_pressure[i] != expected_pressure) {
            std::ostringstream msg;
            msg << "GPU bridge mutation validation failed at sample " << i
                << ": h got " << gpu.center_bridge_h[i] << " expected " << expected_h
                << ", pressure got " << gpu.center_bridge_pressure[i]
                << " expected " << expected_pressure;
            throw std::runtime_error(msg.str());
        }
    }
}

struct BenchResult {
    std::string name;
    int states = 0;
    int batch = 0;
    int iterations = 0;
    int warmup = 0;
    double total_ms = 0.0;
    double avg_ms = 0.0;
    double states_per_second = 0.0;
    uint64_t checksum = 0;
};

BenchResult run_benchmark(
    const std::string& name,
    const BenchInput& input,
    int batch,
    int iterations,
    int warmup,
    const CandidateGpuScorer& scorer) {
    if (batch <= 0) throw std::runtime_error("batch must be positive");
    if (iterations <= 0) throw std::runtime_error("iterations must be positive");
    if (input.edge_ranks.empty()) throw std::runtime_error("benchmark input is empty");

    const size_t bridge_count = scorer.center_bridge_count();
    const int effective_batch = std::min<int>(batch, static_cast<int>(input.edge_ranks.size()));
    std::vector<uint64_t> edge_batch(static_cast<size_t>(effective_batch));
    std::vector<uint32_t> bridge_batch(static_cast<size_t>(effective_batch) * bridge_count);
    size_t cursor = 0;
    uint64_t checksum = 0;

    auto fill_batch = [&]() {
        for (int i = 0; i < effective_batch; ++i) {
            const size_t source = (cursor + static_cast<size_t>(i)) % input.edge_ranks.size();
            edge_batch[static_cast<size_t>(i)] = input.edge_ranks[source];
            for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
                bridge_batch[static_cast<size_t>(i) * bridge_count + bridge] =
                    input.bridge_ranks[source * bridge_count + bridge];
            }
        }
        cursor = (cursor + static_cast<size_t>(effective_batch)) % input.edge_ranks.size();
    };

    for (int i = 0; i < warmup; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score(edge_batch, bridge_batch));
    }

    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < iterations; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score(edge_batch, bridge_batch));
    }
    const auto end = std::chrono::steady_clock::now();
    const double total_ms =
        static_cast<double>(std::chrono::duration_cast<std::chrono::microseconds>(end - start).count()) /
        1000.0;

    BenchResult result;
    result.name = name;
    result.states = effective_batch;
    result.batch = effective_batch;
    result.iterations = iterations;
    result.warmup = warmup;
    result.total_ms = total_ms;
    result.avg_ms = total_ms / static_cast<double>(iterations);
    result.states_per_second =
        (static_cast<double>(effective_batch) * static_cast<double>(iterations) * 1000.0) /
        std::max(total_ms, 0.001);
    result.checksum = checksum;
    return result;
}

BenchResult run_edge_mutation_benchmark(
    const std::string& name,
    const BenchInput& input,
    int batch,
    int iterations,
    int warmup,
    std::mt19937_64& rng,
    const CandidateGpuScorer& scorer) {
    if (batch <= 0) throw std::runtime_error("batch must be positive");
    if (iterations <= 0) throw std::runtime_error("iterations must be positive");
    if (input.edge_ranks.empty()) throw std::runtime_error("benchmark input is empty");

    const int effective_batch = std::min<int>(batch, static_cast<int>(input.edge_ranks.size()));
    std::vector<uint64_t> edge_batch(static_cast<size_t>(effective_batch));
    std::vector<uint8_t> moves(static_cast<size_t>(effective_batch));
    std::uniform_int_distribution<int> move_dist(0, kNumMoves - 1);
    size_t cursor = 0;
    uint64_t checksum = 0;

    auto fill_batch = [&]() {
        for (int i = 0; i < effective_batch; ++i) {
            const size_t source = (cursor + static_cast<size_t>(i)) % input.edge_ranks.size();
            edge_batch[static_cast<size_t>(i)] = input.edge_ranks[source];
            moves[static_cast<size_t>(i)] = static_cast<uint8_t>(move_dist(rng));
        }
        cursor = (cursor + static_cast<size_t>(effective_batch)) % input.edge_ranks.size();
    };

    for (int i = 0; i < warmup; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score_edge_mutations(edge_batch, moves));
    }

    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < iterations; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score_edge_mutations(edge_batch, moves));
    }
    const auto end = std::chrono::steady_clock::now();
    const double total_ms =
        static_cast<double>(std::chrono::duration_cast<std::chrono::microseconds>(end - start).count()) /
        1000.0;

    BenchResult result;
    result.name = name;
    result.states = effective_batch;
    result.batch = effective_batch;
    result.iterations = iterations;
    result.warmup = warmup;
    result.total_ms = total_ms;
    result.avg_ms = total_ms / static_cast<double>(iterations);
    result.states_per_second =
        (static_cast<double>(effective_batch) * static_cast<double>(iterations) * 1000.0) /
        std::max(total_ms, 0.001);
    result.checksum = checksum;
    return result;
}

BenchResult run_bridge_mutation_benchmark(
    const std::string& name,
    const BenchInput& input,
    int batch,
    int iterations,
    int warmup,
    std::mt19937_64& rng,
    const CandidateGpuScorer& scorer) {
    if (batch <= 0) throw std::runtime_error("batch must be positive");
    if (iterations <= 0) throw std::runtime_error("iterations must be positive");
    if (input.edge_ranks.empty()) throw std::runtime_error("benchmark input is empty");
    const size_t bridge_count = scorer.center_bridge_count();
    if (bridge_count == 0) throw std::runtime_error("bridge mutation benchmark needs bridges");

    const int effective_batch = std::min<int>(batch, static_cast<int>(input.edge_ranks.size()));
    std::vector<uint32_t> bridge_batch(static_cast<size_t>(effective_batch) * bridge_count);
    std::vector<uint8_t> moves(static_cast<size_t>(effective_batch));
    std::uniform_int_distribution<int> move_dist(0, kNumMoves - 1);
    size_t cursor = 0;
    uint64_t checksum = 0;

    auto fill_batch = [&]() {
        for (int i = 0; i < effective_batch; ++i) {
            const size_t source = (cursor + static_cast<size_t>(i)) % input.edge_ranks.size();
            moves[static_cast<size_t>(i)] = static_cast<uint8_t>(move_dist(rng));
            for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
                bridge_batch[static_cast<size_t>(i) * bridge_count + bridge] =
                    input.bridge_ranks[source * bridge_count + bridge];
            }
        }
        cursor = (cursor + static_cast<size_t>(effective_batch)) % input.edge_ranks.size();
    };

    for (int i = 0; i < warmup; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score_bridge_mutations(bridge_batch, moves));
    }

    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < iterations; ++i) {
        fill_batch();
        checksum ^= checksum_scores(scorer.score_bridge_mutations(bridge_batch, moves));
    }
    const auto end = std::chrono::steady_clock::now();
    const double total_ms =
        static_cast<double>(std::chrono::duration_cast<std::chrono::microseconds>(end - start).count()) /
        1000.0;

    BenchResult result;
    result.name = name;
    result.states = effective_batch;
    result.batch = effective_batch;
    result.iterations = iterations;
    result.warmup = warmup;
    result.total_ms = total_ms;
    result.avg_ms = total_ms / static_cast<double>(iterations);
    result.states_per_second =
        (static_cast<double>(effective_batch) * static_cast<double>(iterations) * 1000.0) /
        std::max(total_ms, 0.001);
    result.checksum = checksum;
    return result;
}

BenchResult run_rank_walk_overlap_benchmark(
    const std::string& name,
    const RankWalkBenchInput& input,
    int batch,
    int iterations,
    int warmup,
    bool async_overlap,
    const CandidateGpuScorer& scorer) {
    if (batch <= 0) throw std::runtime_error("batch must be positive");
    if (iterations <= 0) throw std::runtime_error("iterations must be positive");
    if (input.base_edge_ranks.empty()) throw std::runtime_error("rank-walk benchmark input is empty");
    const size_t bridge_count = scorer.center_bridge_count();

    const int effective_batch = std::min<int>(batch, static_cast<int>(input.base_edge_ranks.size()));
    std::vector<uint64_t> edge_batch;
    std::vector<uint32_t> bridge_batch;
    std::vector<uint8_t> moves;
    std::vector<FtoState> child_states;
    size_t cursor = 0;
    uint64_t checksum = 0;
    std::unique_ptr<CandidateGpuRankMutationWorker> worker;
    if (async_overlap) {
        worker = std::make_unique<CandidateGpuRankMutationWorker>(scorer);
    }

    auto fill_batch = [&]() {
        edge_batch.assign(static_cast<size_t>(effective_batch), 0);
        bridge_batch.assign(static_cast<size_t>(effective_batch) * bridge_count, 0);
        moves.assign(static_cast<size_t>(effective_batch), 0);
        child_states.assign(static_cast<size_t>(effective_batch), FtoState::solved());
        for (int i = 0; i < effective_batch; ++i) {
            const size_t source = (cursor + static_cast<size_t>(i)) % input.base_edge_ranks.size();
            edge_batch[static_cast<size_t>(i)] = input.base_edge_ranks[source];
            moves[static_cast<size_t>(i)] = input.moves[source];
            child_states[static_cast<size_t>(i)] = input.child_states[source];
            for (size_t bridge = 0; bridge < bridge_count; ++bridge) {
                bridge_batch[static_cast<size_t>(i) * bridge_count + bridge] =
                    input.base_bridge_ranks[source * bridge_count + bridge];
            }
        }
        cursor = (cursor + static_cast<size_t>(effective_batch)) % input.base_edge_ranks.size();
    };

    auto run_once = [&]() {
        fill_batch();
        if (async_overlap) {
            worker->submit(
                std::move(edge_batch),
                std::move(bridge_batch),
                std::move(moves));
            const uint64_t cpu_checksum = checksum_cpu_projection_scores(child_states);
            const CandidateGpuRankMutationScores gpu_scores = worker->get();
            checksum ^= cpu_checksum;
            checksum ^= checksum_scores(gpu_scores);
        } else {
            const CandidateGpuRankMutationScores gpu_scores =
                scorer.score_rank_mutations(edge_batch, bridge_batch, moves);
            const uint64_t cpu_checksum = checksum_cpu_projection_scores(child_states);
            checksum ^= checksum_scores(gpu_scores);
            checksum ^= cpu_checksum;
        }
    };

    for (int i = 0; i < warmup; ++i) {
        run_once();
    }

    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < iterations; ++i) {
        run_once();
    }
    const auto end = std::chrono::steady_clock::now();
    const double total_ms =
        static_cast<double>(std::chrono::duration_cast<std::chrono::microseconds>(end - start).count()) /
        1000.0;

    BenchResult result;
    result.name = name;
    result.states = effective_batch;
    result.batch = effective_batch;
    result.iterations = iterations;
    result.warmup = warmup;
    result.total_ms = total_ms;
    result.avg_ms = total_ms / static_cast<double>(iterations);
    result.states_per_second =
        (static_cast<double>(effective_batch) * static_cast<double>(iterations) * 1000.0) /
        std::max(total_ms, 0.001);
    result.checksum = checksum;
    return result;
}

std::string hex64(uint64_t value) {
    std::ostringstream out;
    out << "0x" << std::hex << std::setw(16) << std::setfill('0') << value;
    return out.str();
}

void print_result_text(const BenchResult& result) {
    std::cout
        << "benchmark name=" << result.name
        << " batch=" << result.batch
        << " iterations=" << result.iterations
        << " warmup=" << result.warmup
        << " total_ms=" << std::fixed << std::setprecision(3) << result.total_ms
        << " avg_ms=" << result.avg_ms
        << " states_per_second=" << std::setprecision(0) << result.states_per_second
        << " checksum=" << hex64(result.checksum)
        << "\n";
}

void print_result_jsonl(const BenchResult& result) {
    std::cout
        << "{\"benchmark_result\":{\"name\":\"" << json_escape(result.name) << "\""
        << ",\"batch\":" << result.batch
        << ",\"iterations\":" << result.iterations
        << ",\"warmup\":" << result.warmup
        << ",\"total_ms\":" << std::fixed << std::setprecision(3) << result.total_ms
        << ",\"avg_ms\":" << result.avg_ms
        << ",\"states_per_second\":" << std::setprecision(0) << result.states_per_second
        << ",\"checksum\":\"" << hex64(result.checksum) << "\"}}\n";
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const std::string edge_pdb_path = arg_value(argc, argv, "--edge-pdb");
        const std::vector<std::string> bridge_paths = arg_values(argc, argv, "--center-bridge-pdb");
        const int states = int_arg(argc, argv, "--states", 65536);
        const int scramble_length = int_arg(argc, argv, "--scramble-length", 75);
        const int batch = int_arg(argc, argv, "--batch", 8192);
        const int iterations = int_arg(argc, argv, "--iterations", 100);
        const int warmup = int_arg(argc, argv, "--warmup", 10);
        const int neighbor_batch = int_arg(argc, argv, "--neighbor-batch", 16);
        const uint64_t seed = uint64_arg(argc, argv, "--seed", 20260505ull);
        const bool jsonl = has_arg(argc, argv, "--jsonl");

        if (edge_pdb_path.empty()) throw std::runtime_error("--edge-pdb is required");
        if (bridge_paths.empty()) throw std::runtime_error("at least one --center-bridge-pdb is required");
        if (states <= 0) throw std::runtime_error("--states must be positive");
        if (scramble_length < 0) throw std::runtime_error("--scramble-length must be nonnegative");
        if (batch <= 0) throw std::runtime_error("--batch must be positive");
        if (iterations <= 0) throw std::runtime_error("--iterations must be positive");
        if (warmup < 0) throw std::runtime_error("--warmup must be nonnegative");
        if (neighbor_batch <= 0) throw std::runtime_error("--neighbor-batch must be positive");

        EdgePdb edge_pdb = edge_pdb_load_auto(edge_pdb_path);
        std::vector<std::unique_ptr<CenterBridgePdb>> bridge_storage;
        std::vector<const CenterBridgePdb*> bridges;
        bridge_storage.reserve(bridge_paths.size());
        bridges.reserve(bridge_paths.size());
        for (const std::string& path : bridge_paths) {
            bridge_storage.push_back(std::make_unique<CenterBridgePdb>(center_bridge_pdb_load_auto(path)));
            bridges.push_back(bridge_storage.back().get());
        }

        CandidateGpuScorer scorer(&edge_pdb, bridges);
        if (!scorer.available()) throw std::runtime_error("candidate GPU scorer is unavailable");

        std::mt19937_64 rng(seed);
        BenchInput random_input = make_random_input(states, scramble_length, bridges, rng);
        const int neighbor_groups = std::max(1, states / neighbor_batch);
        BenchInput neighbor_input =
            make_neighbor_input(neighbor_groups, neighbor_batch, scramble_length, bridges, rng);
        RankWalkBenchInput rank_walk_input = make_rank_walk_input(states, scramble_length, bridges, rng);
        validate_edge_mutation_scores(random_input, edge_pdb, scorer);
        validate_bridge_mutation_scores(random_input, bridges, scorer);

        if (jsonl) {
            std::cout
                << "{\"benchmark_report\":{\"version\":1"
                << ",\"command\":\"" << json_escape(command_line(argc, argv)) << "\""
                << ",\"edge_pdb_path\":\"" << json_escape(edge_pdb_path) << "\""
                << ",\"edge_pdb_checksum64\":\"" << edge_pdb_checksum64_hex(edge_pdb_checksum64(edge_pdb)) << "\""
                << ",\"bridge_pdb_count\":" << bridges.size()
                << ",\"states\":" << states
                << ",\"scramble_length\":" << scramble_length
                << ",\"batch\":" << batch
                << ",\"iterations\":" << iterations
                << ",\"warmup\":" << warmup
                << ",\"neighbor_batch\":" << neighbor_batch
                << ",\"seed\":" << seed
                << "}}\n";
            print_result_jsonl(run_benchmark("random_gpu_score", random_input, batch, iterations, warmup, scorer));
            print_result_jsonl(run_benchmark("hill_climb_neighbor_gpu_score", neighbor_input, neighbor_batch, iterations, warmup, scorer));
            print_result_jsonl(run_edge_mutation_benchmark("edge_mutate_rank_score_gpu", random_input, batch, iterations, warmup, rng, scorer));
            print_result_jsonl(run_bridge_mutation_benchmark("bridge_mutate_rank_score_gpu", random_input, batch, iterations, warmup, rng, scorer));
            print_result_jsonl(run_rank_walk_overlap_benchmark("rank_walk_sync_gpu_then_cpu", rank_walk_input, neighbor_batch, iterations, warmup, false, scorer));
            print_result_jsonl(run_rank_walk_overlap_benchmark("rank_walk_async_cpu_gpu_overlap", rank_walk_input, neighbor_batch, iterations, warmup, true, scorer));
        } else {
            std::cout
                << "benchmark_report version=1"
                << " edge_pdb=" << edge_pdb_path
                << " edge_pdb_checksum64=" << edge_pdb_checksum64_hex(edge_pdb_checksum64(edge_pdb))
                << " bridge_pdb_count=" << bridges.size()
                << " states=" << states
                << " scramble_length=" << scramble_length
                << " batch=" << batch
                << " iterations=" << iterations
                << " warmup=" << warmup
                << " neighbor_batch=" << neighbor_batch
                << " seed=" << seed
                << "\n";
            print_result_text(run_benchmark("random_gpu_score", random_input, batch, iterations, warmup, scorer));
            print_result_text(run_benchmark("hill_climb_neighbor_gpu_score", neighbor_input, neighbor_batch, iterations, warmup, scorer));
            print_result_text(run_edge_mutation_benchmark("edge_mutate_rank_score_gpu", random_input, batch, iterations, warmup, rng, scorer));
            print_result_text(run_bridge_mutation_benchmark("bridge_mutate_rank_score_gpu", random_input, batch, iterations, warmup, rng, scorer));
            print_result_text(run_rank_walk_overlap_benchmark("rank_walk_sync_gpu_then_cpu", rank_walk_input, neighbor_batch, iterations, warmup, false, scorer));
            print_result_text(run_rank_walk_overlap_benchmark("rank_walk_async_cpu_gpu_overlap", rank_walk_input, neighbor_batch, iterations, warmup, true, scorer));
        }

        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
