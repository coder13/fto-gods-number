#include "fto/candidate_score.h"
#include "fto/ida.h"

#include <cuda_runtime.h>

#include <algorithm>
#include <array>
#include <condition_variable>
#include <chrono>
#include <cstdint>
#include <exception>
#include <future>
#include <limits>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <utility>

namespace fto {

namespace {

constexpr int kThreads = 256;
constexpr int kIdaThreads = 128;
constexpr int kVertexRawCount = 11520;

__device__ __constant__ uint64_t kDeviceFact[13] = {
    1ull, 1ull, 2ull, 6ull, 24ull, 120ull, 720ull,
    5040ull, 40320ull, 362880ull, 3628800ull, 39916800ull, 479001600ull,
};

void cuda_check(cudaError_t err, const char* what) {
    if (err != cudaSuccess) {
        throw std::runtime_error(std::string(what) + ": " + cudaGetErrorString(err));
    }
}

std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> host_center_orbit_move_tables() {
    std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> move_dst{};
    const auto& orbits = center_orbits();
    const MoveTables& tables = move_tables();

    for (int orbit = 0; orbit < 2; ++orbit) {
        std::array<int, kNumCenters> slot_to_local{};
        slot_to_local.fill(-1);
        for (int local = 0; local < 12; ++local) {
            slot_to_local[orbits[orbit].slots[local]] = local;
        }

        for (int mi = 0; mi < kNumMoves; ++mi) {
            for (int src = 0; src < 12; ++src) {
                const int global_src = orbits[orbit].slots[src];
                const int global_dst = tables.center_dst[mi][global_src];
                const int local_dst = slot_to_local[global_dst];
                if (local_dst < 0) throw std::runtime_error("center move leaves orbit");
                move_dst[orbit][mi][src] = static_cast<uint8_t>(local_dst);
            }
        }
    }

    return move_dst;
}

std::array<uint8_t, 12> host_move_center_orbit(
    const std::array<uint8_t, 12>& state,
    const std::array<uint8_t, 12>& move_dst) {
    std::array<uint8_t, 12> child{};
    for (int src = 0; src < 12; ++src) {
        child[move_dst[src]] = state[src];
    }
    return child;
}

uint16_t host_move_mask(uint16_t mask, const std::array<uint8_t, 12>& move_dst) {
    uint16_t child = 0;
    for (int src = 0; src < 12; ++src) {
        if ((mask & (uint16_t{1} << src)) != 0) {
            child |= static_cast<uint16_t>(uint16_t{1} << move_dst[src]);
        }
    }
    return child;
}

__device__ int edge_distance_at(
    const uint8_t* table,
    int format,
    uint64_t rank) {
    if (table == nullptr) return -1;
    if (format == 1) {
        const uint8_t value = table[rank];
        return value == 0xFFu ? -1 : static_cast<int>(value);
    }
    const uint8_t byte = table[rank / 2];
    const uint8_t value = (rank % 2 == 0) ? (byte & 0x0Fu) : ((byte >> 4) & 0x0Fu);
    return value == 0x0Fu ? -1 : static_cast<int>(value);
}

__device__ uint64_t count_suffix_with_parity_device(int suffix_len, int parity) {
    if (suffix_len <= 1) return parity == 0 ? 1ull : 0ull;
    return kDeviceFact[suffix_len] / 2ull;
}

__device__ void unrank_edges_even_12_device(uint64_t rank, uint8_t* out) {
    uint8_t remaining[kNumEdges];
    for (int i = 0; i < kNumEdges; ++i) remaining[i] = static_cast<uint8_t>(i);
    int remaining_count = kNumEdges;
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        const int suffix_len = kNumEdges - pos - 1;
        for (int idx = 0; idx < remaining_count; ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            const uint64_t count = count_suffix_with_parity_device(suffix_len, needed_suffix_parity);
            if (rank >= count) {
                rank -= count;
                continue;
            }
            out[pos] = remaining[idx];
            prefix_parity ^= (idx & 1);
            for (int j = idx; j + 1 < remaining_count; ++j) {
                remaining[j] = remaining[j + 1];
            }
            --remaining_count;
            break;
        }
    }
}

__device__ uint64_t rank_edges_even_12_device(const uint8_t* edges) {
    uint8_t remaining[kNumEdges];
    for (int i = 0; i < kNumEdges; ++i) remaining[i] = static_cast<uint8_t>(i);
    int remaining_count = kNumEdges;
    uint64_t rank = 0;
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        int actual_idx = -1;
        for (int idx = 0; idx < remaining_count; ++idx) {
            if (remaining[idx] == edges[pos]) {
                actual_idx = idx;
                break;
            }
        }
        const int suffix_len = kNumEdges - pos - 1;
        for (int idx = 0; idx < actual_idx; ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            rank += count_suffix_with_parity_device(suffix_len, needed_suffix_parity);
        }
        prefix_parity ^= (actual_idx & 1);
        for (int j = actual_idx; j + 1 < remaining_count; ++j) {
            remaining[j] = remaining[j + 1];
        }
        --remaining_count;
    }

    return rank;
}

__global__ void score_candidates_kernel(
    const uint64_t* edge_ranks,
    const uint32_t* bridge_ranks,
    int n,
    const uint8_t* edge_table,
    int edge_format,
    const uint8_t* bridge_tables,
    int bridge_count,
    int* edge_h,
    int* bridge_h,
    int* bridge_pressure,
    uint8_t* bridge_distances) {

    const int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;

    int eh = -1;
    if (edge_table != nullptr) {
        eh = edge_distance_at(edge_table, edge_format, edge_ranks[idx]);
    }
    edge_h[idx] = eh;

    int bh = -1;
    int pressure = bridge_count > 0 ? 0 : -1;
    for (int bridge = 0; bridge < bridge_count; ++bridge) {
        const uint32_t rank = bridge_ranks[static_cast<size_t>(idx) * bridge_count + bridge];
        const uint8_t value =
            bridge_tables[static_cast<size_t>(bridge) * kCenterBridgePdbStates + rank];
        bridge_distances[static_cast<size_t>(idx) * bridge_count + bridge] = value;
        if (value != 0xFFu) {
            bh = max(bh, static_cast<int>(value));
            pressure += static_cast<int>(value);
        }
    }
    bridge_h[idx] = bh;
    bridge_pressure[idx] = pressure;
}

__global__ void score_edge_mutations_kernel(
    const uint64_t* base_edge_ranks,
    const uint8_t* moves,
    int n,
    const uint8_t* edge_table,
    int edge_format,
    const uint8_t* edge_move_dst,
    uint64_t* out_edge_ranks,
    int* edge_h) {

    const int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;

    uint8_t edge_perm[kNumEdges];
    uint8_t child[kNumEdges];
    unrank_edges_even_12_device(base_edge_ranks[idx], edge_perm);

    const int move = static_cast<int>(moves[idx]);
    for (int src = 0; src < kNumEdges; ++src) {
        const int dst = static_cast<int>(edge_move_dst[move * kNumEdges + src]);
        child[dst] = edge_perm[src];
    }

    const uint64_t rank = rank_edges_even_12_device(child);
    out_edge_ranks[idx] = rank;
    edge_h[idx] = edge_distance_at(edge_table, edge_format, rank);
}

__global__ void score_bridge_mutations_kernel(
    const uint32_t* base_bridge_ranks,
    const uint8_t* moves,
    int n,
    const uint8_t* bridge_tables,
    int bridge_count,
    const uint32_t* full_rank_dst,
    const uint16_t* mask_rank_dst,
    const int* bridge_full_orbits,
    const int* bridge_mask_orbits,
    uint32_t* out_bridge_ranks,
    int* bridge_h,
    int* bridge_pressure,
    uint8_t* bridge_distances) {

    const int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;

    const int move = static_cast<int>(moves[idx]);
    int bh = -1;
    int pressure = bridge_count > 0 ? 0 : -1;

    for (int bridge = 0; bridge < bridge_count; ++bridge) {
        const size_t flat = static_cast<size_t>(idx) * bridge_count + bridge;
        const uint32_t rank = base_bridge_ranks[flat];
        const uint32_t full_rank = rank / kCenterMask3Count;
        const uint32_t mask_rank = rank % kCenterMask3Count;
        const int full_orbit = bridge_full_orbits[bridge];
        const int mask_orbit = bridge_mask_orbits[bridge];
        const uint32_t child_full =
            full_rank_dst[(static_cast<size_t>(full_orbit) * kNumMoves + move) *
                          kRegularCenterOrbitCount + full_rank];
        const uint16_t child_mask =
            mask_rank_dst[(static_cast<size_t>(mask_orbit) * kNumMoves + move) *
                          kCenterMask3Count + mask_rank];
        const uint32_t child_rank = child_full * kCenterMask3Count + child_mask;
        out_bridge_ranks[flat] = child_rank;

        const uint8_t value =
            bridge_tables[static_cast<size_t>(bridge) * kCenterBridgePdbStates + child_rank];
        bridge_distances[flat] = value;
        if (value != 0xFFu) {
            bh = max(bh, static_cast<int>(value));
            pressure += static_cast<int>(value);
        }
    }

    bridge_h[idx] = bh;
    bridge_pressure[idx] = pressure;
}

__global__ void score_rank_mutations_kernel(
    const uint64_t* base_edge_ranks,
    const uint32_t* base_bridge_ranks,
    const uint8_t* moves,
    int n,
    const uint8_t* edge_table,
    int edge_format,
    const uint8_t* edge_move_dst,
    const uint8_t* bridge_tables,
    int bridge_count,
    const uint32_t* full_rank_dst,
    const uint16_t* mask_rank_dst,
    const int* bridge_full_orbits,
    const int* bridge_mask_orbits,
    uint64_t* out_edge_ranks,
    int* edge_h,
    uint32_t* out_bridge_ranks,
    int* bridge_h,
    int* bridge_pressure,
    uint8_t* bridge_distances) {

    const int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;

    const int move = static_cast<int>(moves[idx]);
    uint8_t edge_perm[kNumEdges];
    uint8_t child[kNumEdges];
    unrank_edges_even_12_device(base_edge_ranks[idx], edge_perm);
    for (int src = 0; src < kNumEdges; ++src) {
        const int dst = static_cast<int>(edge_move_dst[move * kNumEdges + src]);
        child[dst] = edge_perm[src];
    }
    const uint64_t edge_rank = rank_edges_even_12_device(child);
    out_edge_ranks[idx] = edge_rank;
    edge_h[idx] = edge_distance_at(edge_table, edge_format, edge_rank);

    int bh = -1;
    int pressure = bridge_count > 0 ? 0 : -1;
    for (int bridge = 0; bridge < bridge_count; ++bridge) {
        const size_t flat = static_cast<size_t>(idx) * bridge_count + bridge;
        const uint32_t rank = base_bridge_ranks[flat];
        const uint32_t full_rank = rank / kCenterMask3Count;
        const uint32_t mask_rank = rank % kCenterMask3Count;
        const int full_orbit = bridge_full_orbits[bridge];
        const int mask_orbit = bridge_mask_orbits[bridge];
        const uint32_t child_full =
            full_rank_dst[(static_cast<size_t>(full_orbit) * kNumMoves + move) *
                          kRegularCenterOrbitCount + full_rank];
        const uint16_t child_mask =
            mask_rank_dst[(static_cast<size_t>(mask_orbit) * kNumMoves + move) *
                          kCenterMask3Count + mask_rank];
        const uint32_t child_rank = child_full * kCenterMask3Count + child_mask;
        out_bridge_ranks[flat] = child_rank;

        const uint8_t value =
            bridge_tables[static_cast<size_t>(bridge) * kCenterBridgePdbStates + child_rank];
        bridge_distances[flat] = value;
        if (value != 0xFFu) {
            bh = max(bh, static_cast<int>(value));
            pressure += static_cast<int>(value);
        }
    }
    bridge_h[idx] = bh;
    bridge_pressure[idx] = pressure;
}

struct DeviceFtoState {
    uint8_t vertex_perm[kNumVertices];
    uint8_t vertex_ori[kNumVertices];
    uint8_t edge_perm[kNumEdges];
    uint8_t center_color[kNumCenters];
};

struct DeviceGpuIdaInput {
    DeviceFtoState state;
    uint64_t edge_rank;
    uint32_t bridge_ranks[kCandidateGpuIdaMaxBridgePdbs];
    uint32_t vertex_raw_rank;
    uint32_t center_ranks[2];
    uint32_t center_pair_ranks[kCandidateGpuIdaCenterPairPdbs];
    uint8_t prefix_moves[kCandidateGpuIdaMaxPrefixMoves];
    uint8_t prefix_length;
    uint8_t last_move;
    uint8_t has_last_move;
    uint8_t commutation_pruning;
};

struct DeviceGpuIdaResult {
    unsigned long long nodes;
    unsigned long long child_evaluated;
    unsigned long long child_pruned;
    int found;
    uint8_t suffix_length;
    uint8_t suffix_moves[kCandidateGpuIdaMaxSuffixDepth];
};

__device__ bool ida_state_solved_device(
    const DeviceFtoState& state,
    const uint8_t* solved_center_color) {

    for (int i = 0; i < kNumVertices; ++i) {
        if (state.vertex_perm[i] != static_cast<uint8_t>(i)) return false;
        if (state.vertex_ori[i] != 0u) return false;
    }
    for (int i = 0; i < kNumEdges; ++i) {
        if (state.edge_perm[i] != static_cast<uint8_t>(i)) return false;
    }
    for (int i = 0; i < kNumCenters; ++i) {
        if (state.center_color[i] != solved_center_color[i]) return false;
    }
    return true;
}

__device__ void ida_apply_move_device(
    const DeviceFtoState& in,
    int move,
    const uint8_t* vertex_dst,
    const uint8_t* vertex_ori_delta,
    const uint8_t* edge_dst,
    const uint8_t* center_dst,
    DeviceFtoState& out) {

    for (int src = 0; src < kNumVertices; ++src) {
        const int flat = move * kNumVertices + src;
        const int dst = static_cast<int>(vertex_dst[flat]);
        out.vertex_perm[dst] = in.vertex_perm[src];
        out.vertex_ori[dst] =
            static_cast<uint8_t>((in.vertex_ori[src] + vertex_ori_delta[flat]) & 3u);
    }
    for (int src = 0; src < kNumEdges; ++src) {
        out.edge_perm[edge_dst[move * kNumEdges + src]] = in.edge_perm[src];
    }
    for (int src = 0; src < kNumCenters; ++src) {
        out.center_color[center_dst[move * kNumCenters + src]] = in.center_color[src];
    }
}

__device__ int ida_heuristic_device(
    uint64_t edge_rank,
    uint32_t vertex_raw_rank,
    const uint32_t* center_ranks,
    const uint32_t* center_pair_ranks,
    const uint32_t* bridge_ranks,
    const uint8_t* edge_table,
    int edge_format,
    const uint8_t* vertex_table,
    const uint8_t* center_tables,
    const uint8_t* center_pair_tables,
    const uint8_t* bridge_tables,
    int bridge_count,
    int use_vertex,
    int use_center,
    int use_center_pair) {

    int h = 0;
    const int edge_h = edge_distance_at(edge_table, edge_format, edge_rank);
    if (edge_h > h) h = edge_h;

    if (use_vertex != 0 && vertex_table != nullptr) {
        const uint8_t value = vertex_table[vertex_raw_rank];
        if (value != 0xFFu && static_cast<int>(value) > h) {
            h = static_cast<int>(value);
        }
    }

    if (use_center != 0 && center_tables != nullptr) {
        for (int orbit = 0; orbit < 2; ++orbit) {
            const uint32_t rank = center_ranks[orbit];
            const uint8_t value =
                center_tables[static_cast<size_t>(orbit) * kRegularCenterOrbitCount + rank];
            if (value != 0xFFu && static_cast<int>(value) > h) {
                h = static_cast<int>(value);
            }
        }
    }

    if (use_center_pair != 0 && center_pair_tables != nullptr) {
        for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
            const uint32_t rank = center_pair_ranks[projection];
            const uint8_t value =
                center_pair_tables[static_cast<size_t>(projection) *
                                   kCenterPairProjectionStates + rank];
            if (value != 0xFFu && static_cast<int>(value) > h) {
                h = static_cast<int>(value);
            }
        }
    }

    for (int bridge = 0; bridge < bridge_count; ++bridge) {
        const uint32_t rank = bridge_ranks[bridge];
        const uint8_t value =
            bridge_tables[static_cast<size_t>(bridge) * kCenterBridgePdbStates + rank];
        if (value != 0xFFu && static_cast<int>(value) > h) {
            h = static_cast<int>(value);
        }
    }
    return h;
}

__device__ bool ida_move_faces_commute_device(int face_a, int face_b) {
    if (face_a == face_b) return true;
    return (face_a == 0 && face_b == 7) ||
           (face_a == 7 && face_b == 0) ||
           (face_a == 1 && face_b == 6) ||
           (face_a == 6 && face_b == 1) ||
           (face_a == 2 && face_b == 3) ||
           (face_a == 3 && face_b == 2) ||
           (face_a == 4 && face_b == 5) ||
           (face_a == 5 && face_b == 4);
}

__global__ void search_ida_suffixes_kernel(
    const DeviceGpuIdaInput* inputs,
    int n,
    int remaining_depth,
    const uint8_t* vertex_dst,
    const uint8_t* vertex_ori_delta,
    const uint8_t* edge_dst,
    const uint8_t* center_dst,
    const uint8_t* solved_center_color,
    const uint8_t* edge_table,
    int edge_format,
    const uint8_t* vertex_table,
    const uint8_t* center_tables,
    const uint8_t* center_pair_tables,
    const uint16_t* vertex_rank_dst,
    const uint8_t* bridge_tables,
    int bridge_count,
    const uint32_t* full_rank_dst,
    const uint16_t* mask_rank_dst,
    const int* bridge_full_orbits,
    const int* bridge_mask_orbits,
    int use_vertex,
    int use_center,
    int use_center_pair,
    int child_pruning,
    int child_prune_max_remaining,
    DeviceGpuIdaResult* results,
    int* found_flag) {

    const int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;

    const DeviceGpuIdaInput input = inputs[idx];
    DeviceFtoState state_stack[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint64_t edge_rank_stack[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint32_t vertex_rank_stack[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint32_t center_rank_stack[(kCandidateGpuIdaMaxSuffixDepth + 1) * 2];
    uint32_t center_pair_rank_stack[(kCandidateGpuIdaMaxSuffixDepth + 1) *
                                    kCandidateGpuIdaCenterPairPdbs];
    uint32_t bridge_rank_stack[(kCandidateGpuIdaMaxSuffixDepth + 1) *
                               kCandidateGpuIdaMaxBridgePdbs];
    int heuristic_stack[kCandidateGpuIdaMaxSuffixDepth + 1];
    int next_move[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint8_t last_move[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint8_t has_last_move[kCandidateGpuIdaMaxSuffixDepth + 1];
    uint8_t suffix_moves[kCandidateGpuIdaMaxSuffixDepth];

    state_stack[0] = input.state;
    edge_rank_stack[0] = input.edge_rank;
    vertex_rank_stack[0] = input.vertex_raw_rank;
    center_rank_stack[0] = input.center_ranks[0];
    center_rank_stack[1] = input.center_ranks[1];
    for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
        center_pair_rank_stack[projection] = input.center_pair_ranks[projection];
    }
    heuristic_stack[0] = -1;
    last_move[0] = input.last_move;
    has_last_move[0] = input.has_last_move;
    for (int bridge = 0; bridge < bridge_count; ++bridge) {
        bridge_rank_stack[bridge] = input.bridge_ranks[bridge];
    }

    unsigned long long nodes = 0;
    unsigned long long child_evaluated = 0;
    unsigned long long child_pruned = 0;
    int depth = 0;
    bool entering = true;
    while (depth >= 0) {
        if (atomicAdd(found_flag, 0) != 0) {
            results[idx].nodes = nodes;
            results[idx].child_evaluated = child_evaluated;
            results[idx].child_pruned = child_pruned;
            return;
        }

        if (entering) {
            ++nodes;
            if (ida_state_solved_device(state_stack[depth], solved_center_color)) {
                if (atomicCAS(found_flag, 0, 1) == 0) {
                    results[idx].found = 1;
                    results[idx].suffix_length = static_cast<uint8_t>(depth);
                    for (int i = 0; i < depth; ++i) {
                        results[idx].suffix_moves[i] = suffix_moves[i];
                    }
                }
                results[idx].nodes = nodes;
                results[idx].child_evaluated = child_evaluated;
                results[idx].child_pruned = child_pruned;
                return;
            }

            const int remaining = remaining_depth - depth;
            const uint32_t* center_ranks = &center_rank_stack[depth * 2];
            const uint32_t* center_pair_ranks =
                &center_pair_rank_stack[depth * kCandidateGpuIdaCenterPairPdbs];
            const uint32_t* bridge_ranks =
                &bridge_rank_stack[depth * kCandidateGpuIdaMaxBridgePdbs];
            const int h = heuristic_stack[depth] >= 0
                ? heuristic_stack[depth]
                : ida_heuristic_device(edge_rank_stack[depth],
                                       vertex_rank_stack[depth],
                                       center_ranks,
                                       center_pair_ranks,
                                       bridge_ranks,
                                       edge_table,
                                       edge_format,
                                       vertex_table,
                                       center_tables,
                                       center_pair_tables,
                                       bridge_tables,
                                       bridge_count,
                                       use_vertex,
                                       use_center,
                                       use_center_pair);
            if (remaining == 0 ||
                h > remaining) {
                --depth;
                entering = false;
                continue;
            }

            next_move[depth] = 0;
            entering = false;
        }

        int chosen_move = -1;
        while (next_move[depth] < kNumMoves) {
            const int candidate_move = next_move[depth]++;
            if (has_last_move[depth] != 0u) {
                const int face = candidate_move % kNumFaces;
                const int last_face = last_move[depth] % kNumFaces;
                if (face == last_face ||
                    (input.commutation_pruning != 0u &&
                     ida_move_faces_commute_device(face, last_face) &&
                     face < last_face)) {
                    continue;
                }
            }
            chosen_move = candidate_move;
            break;
        }

        if (chosen_move < 0) {
            --depth;
            entering = false;
            continue;
        }

        ida_apply_move_device(
            state_stack[depth],
            chosen_move,
            vertex_dst,
            vertex_ori_delta,
            edge_dst,
            center_dst,
            state_stack[depth + 1]);

        suffix_moves[depth] = static_cast<uint8_t>(chosen_move);
        edge_rank_stack[depth + 1] =
            rank_edges_even_12_device(state_stack[depth + 1].edge_perm);
        vertex_rank_stack[depth + 1] =
            vertex_rank_dst == nullptr
                ? 0
                : vertex_rank_dst[static_cast<size_t>(chosen_move) * kVertexRawCount +
                                  vertex_rank_stack[depth]];

        const uint32_t* parent_center_ranks = &center_rank_stack[depth * 2];
        uint32_t* child_center_ranks = &center_rank_stack[(depth + 1) * 2];
        for (int orbit = 0; orbit < 2; ++orbit) {
            child_center_ranks[orbit] =
                full_rank_dst == nullptr
                    ? 0
                    : full_rank_dst[(static_cast<size_t>(orbit) * kNumMoves + chosen_move) *
                                    kRegularCenterOrbitCount + parent_center_ranks[orbit]];
        }

        const uint32_t* parent_center_pair_ranks =
            &center_pair_rank_stack[depth * kCandidateGpuIdaCenterPairPdbs];
        uint32_t* child_center_pair_ranks =
            &center_pair_rank_stack[(depth + 1) * kCandidateGpuIdaCenterPairPdbs];
        for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
            if (mask_rank_dst == nullptr) {
                child_center_pair_ranks[projection] = 0;
            } else {
                const uint32_t rank = parent_center_pair_ranks[projection];
                const uint32_t mask0_rank = rank / kCenterMask3Count;
                const uint32_t mask1_rank = rank % kCenterMask3Count;
                const uint16_t child_mask0 =
                    mask_rank_dst[(static_cast<size_t>(0) * kNumMoves + chosen_move) *
                                  kCenterMask3Count + mask0_rank];
                const uint16_t child_mask1 =
                    mask_rank_dst[(static_cast<size_t>(1) * kNumMoves + chosen_move) *
                                  kCenterMask3Count + mask1_rank];
                child_center_pair_ranks[projection] =
                    static_cast<uint32_t>(child_mask0) * kCenterMask3Count + child_mask1;
            }
        }

        const uint32_t* parent_bridge_ranks =
            &bridge_rank_stack[depth * kCandidateGpuIdaMaxBridgePdbs];
        uint32_t* child_bridge_ranks =
            &bridge_rank_stack[(depth + 1) * kCandidateGpuIdaMaxBridgePdbs];
        for (int bridge = 0; bridge < bridge_count; ++bridge) {
            const uint32_t rank = parent_bridge_ranks[bridge];
            const uint32_t full_rank = rank / kCenterMask3Count;
            const uint32_t mask_rank = rank % kCenterMask3Count;
            const int full_orbit = bridge_full_orbits[bridge];
            const int mask_orbit = bridge_mask_orbits[bridge];
            const uint32_t child_full =
                full_rank_dst[(static_cast<size_t>(full_orbit) * kNumMoves + chosen_move) *
                              kRegularCenterOrbitCount + full_rank];
            const uint16_t child_mask =
                mask_rank_dst[(static_cast<size_t>(mask_orbit) * kNumMoves + chosen_move) *
                              kCenterMask3Count + mask_rank];
            child_bridge_ranks[bridge] = child_full * kCenterMask3Count + child_mask;
        }

        int child_h = -1;
        const int child_remaining = remaining_depth - depth - 1;
        if (child_pruning != 0 &&
            (child_prune_max_remaining < 0 ||
             child_remaining <= child_prune_max_remaining)) {
            ++child_evaluated;
            child_h = ida_heuristic_device(edge_rank_stack[depth + 1],
                                           vertex_rank_stack[depth + 1],
                                           child_center_ranks,
                                           child_center_pair_ranks,
                                           child_bridge_ranks,
                                           edge_table,
                                           edge_format,
                                           vertex_table,
                                           center_tables,
                                           center_pair_tables,
                                           bridge_tables,
                                           bridge_count,
                                           use_vertex,
                                           use_center,
                                           use_center_pair);
            if (child_h > child_remaining) {
                ++child_pruned;
                continue;
            }
        }
        heuristic_stack[depth + 1] = child_h;
        last_move[depth + 1] = static_cast<uint8_t>(chosen_move);
        has_last_move[depth + 1] = 1u;
        ++depth;
        entering = true;
    }

    results[idx].nodes = nodes;
    results[idx].child_evaluated = child_evaluated;
    results[idx].child_pruned = child_pruned;
}

DeviceFtoState make_device_state(const FtoState& state) {
    DeviceFtoState out{};
    for (int i = 0; i < kNumVertices; ++i) {
        out.vertex_perm[i] = state.vertex_perm[i];
        out.vertex_ori[i] = state.vertex_ori[i];
    }
    for (int i = 0; i < kNumEdges; ++i) {
        out.edge_perm[i] = state.edge_perm[i];
    }
    for (int i = 0; i < kNumCenters; ++i) {
        out.center_color[i] = state.center_color[i];
    }
    return out;
}

} // namespace

struct CandidateGpuScorer::Impl {
    uint8_t* d_edge_table = nullptr;
    uint8_t* d_bridge_tables = nullptr;
    uint8_t* d_vertex_table = nullptr;
    uint8_t* d_center_tables = nullptr;
    uint8_t* d_center_pair_tables = nullptr;
    uint8_t* d_vertex_move_dst = nullptr;
    uint8_t* d_vertex_ori_delta = nullptr;
    uint8_t* d_edge_move_dst = nullptr;
    uint8_t* d_center_move_dst = nullptr;
    uint8_t* d_solved_center_color = nullptr;
    uint16_t* d_vertex_rank_dst = nullptr;
    uint32_t* d_center_full_rank_dst = nullptr;
    uint16_t* d_center_mask_rank_dst = nullptr;
    int* d_bridge_full_orbits = nullptr;
    int* d_bridge_mask_orbits = nullptr;
    int edge_format = -1;
    size_t edge_bytes = 0;
    int bridge_count = 0;
    CandidateGpuProjectionConfig projection_config;
    bool ok = false;
    std::mutex rank_workspace_mutex;
    std::mutex ida_workspace_mutex;
    uint64_t* d_rank_base_edge_ranks = nullptr;
    uint32_t* d_rank_base_bridge_ranks = nullptr;
    uint8_t* d_rank_moves = nullptr;
    uint64_t* d_rank_out_edge_ranks = nullptr;
    int* d_rank_edge_h = nullptr;
    uint32_t* d_rank_out_bridge_ranks = nullptr;
    int* d_rank_bridge_h = nullptr;
    int* d_rank_bridge_pressure = nullptr;
    uint8_t* d_rank_bridge_distances = nullptr;
    size_t rank_base_edge_capacity = 0;
    size_t rank_base_bridge_capacity = 0;
    size_t rank_moves_capacity = 0;
    size_t rank_out_edge_capacity = 0;
    size_t rank_edge_h_capacity = 0;
    size_t rank_out_bridge_capacity = 0;
    size_t rank_bridge_h_capacity = 0;
    size_t rank_bridge_pressure_capacity = 0;
    size_t rank_bridge_distances_capacity = 0;
    DeviceGpuIdaInput* d_ida_inputs = nullptr;
    DeviceGpuIdaResult* d_ida_results = nullptr;
    int* d_ida_found_flag = nullptr;
    size_t ida_input_capacity = 0;
    size_t ida_result_capacity = 0;
    std::vector<CenterBridgeSpec> bridge_specs;

    template <typename T>
    static void reserve_device(T*& ptr, size_t& capacity, size_t needed, const char* what) {
        if (needed <= capacity) return;
        cudaFree(ptr);
        ptr = nullptr;
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&ptr), needed * sizeof(T)), what);
        capacity = needed;
    }

    void ensure_rank_workspace(size_t edge_count, size_t bridge_rank_count) {
        reserve_device(d_rank_base_edge_ranks, rank_base_edge_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace edge ranks)");
        reserve_device(d_rank_moves, rank_moves_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace moves)");
        reserve_device(d_rank_out_edge_ranks, rank_out_edge_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace output edge ranks)");
        reserve_device(d_rank_edge_h, rank_edge_h_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace edge scores)");
        reserve_device(d_rank_base_bridge_ranks, rank_base_bridge_capacity,
                       std::max<size_t>(size_t{1}, bridge_rank_count),
                       "cudaMalloc(candidate rank workspace bridge ranks)");
        reserve_device(d_rank_out_bridge_ranks, rank_out_bridge_capacity,
                       std::max<size_t>(size_t{1}, bridge_rank_count),
                       "cudaMalloc(candidate rank workspace output bridge ranks)");
        reserve_device(d_rank_bridge_distances, rank_bridge_distances_capacity,
                       std::max<size_t>(size_t{1}, bridge_rank_count),
                       "cudaMalloc(candidate rank workspace bridge distances)");
        reserve_device(d_rank_bridge_h, rank_bridge_h_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace bridge scores)");
        reserve_device(d_rank_bridge_pressure, rank_bridge_pressure_capacity, edge_count,
                       "cudaMalloc(candidate rank workspace bridge pressure)");
    }

    void ensure_ida_workspace(size_t input_count) {
        reserve_device(d_ida_inputs, ida_input_capacity, input_count,
                       "cudaMalloc(candidate GPU IDA inputs)");
        reserve_device(d_ida_results, ida_result_capacity, input_count,
                       "cudaMalloc(candidate GPU IDA results)");
        if (d_ida_found_flag == nullptr) {
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_ida_found_flag), sizeof(int)),
                       "cudaMalloc(candidate GPU IDA found flag)");
        }
    }

    Impl(
        const EdgePdb* edge_pdb,
        const std::vector<const CenterBridgePdb*>& bridges,
        CandidateGpuProjectionConfig config)
        : projection_config(config) {
        int device_count = 0;
        cuda_check(cudaGetDeviceCount(&device_count), "cudaGetDeviceCount");
        if (device_count <= 0) {
            throw std::runtime_error("no CUDA device available");
        }

        try {
            if (edge_pdb != nullptr) {
                edge_bytes = edge_pdb->bytes_view().size();
                edge_format = edge_pdb->format() == PdbFormat::Byte ? 1 : 0;
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_edge_table), edge_bytes),
                           "cudaMalloc(candidate edge table)");
                cuda_check(cudaMemcpy(d_edge_table, edge_pdb->bytes_view().data(), edge_bytes,
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate edge table)");
            }

            if (projection_config.vertex_pdb) {
                const auto& vertex_dist = vertex_pdb_distance_table();
                if (vertex_dist.size() != static_cast<size_t>(kVertexRawCount)) {
                    throw std::runtime_error("unexpected vertex PDB table size for GPU IDA");
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_vertex_table),
                                      vertex_dist.size()),
                           "cudaMalloc(candidate vertex PDB table)");
                cuda_check(cudaMemcpy(d_vertex_table,
                                      vertex_dist.data(),
                                      vertex_dist.size(),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate vertex PDB table)");

                std::vector<uint16_t> host_vertex_rank_dst(
                    static_cast<size_t>(kNumMoves) * kVertexRawCount);
                for (int mi = 0; mi < kNumMoves; ++mi) {
                    const Move move = static_cast<Move>(mi);
                    for (uint32_t rank = 0; rank < static_cast<uint32_t>(kVertexRawCount); ++rank) {
                        FtoState state = unrank_vertices_raw(rank);
                        apply_move(state, move);
                        host_vertex_rank_dst[static_cast<size_t>(mi) * kVertexRawCount + rank] =
                            static_cast<uint16_t>(rank_vertices_raw(state));
                    }
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_vertex_rank_dst),
                                      host_vertex_rank_dst.size() * sizeof(uint16_t)),
                           "cudaMalloc(candidate vertex-rank move table)");
                cuda_check(cudaMemcpy(d_vertex_rank_dst,
                                      host_vertex_rank_dst.data(),
                                      host_vertex_rank_dst.size() * sizeof(uint16_t),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate vertex-rank move table)");
            }

            if (projection_config.center_pdb) {
                const auto& center_dist = center_orbit_pdb_distance_tables();
                std::vector<uint8_t> host_center_dist(
                    static_cast<size_t>(2) * kRegularCenterOrbitCount);
                for (int orbit = 0; orbit < 2; ++orbit) {
                    if (center_dist[orbit].size() != kRegularCenterOrbitCount) {
                        throw std::runtime_error("unexpected center PDB table size for GPU IDA");
                    }
                    std::copy(center_dist[orbit].begin(),
                              center_dist[orbit].end(),
                              host_center_dist.begin() +
                                  static_cast<size_t>(orbit) * kRegularCenterOrbitCount);
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_tables),
                                      host_center_dist.size()),
                           "cudaMalloc(candidate center PDB tables)");
                cuda_check(cudaMemcpy(d_center_tables,
                                      host_center_dist.data(),
                                      host_center_dist.size(),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center PDB tables)");
            }

            if (projection_config.center_pair_pdb) {
                const auto& pair_dist = center_pair_pdb_distance_tables();
                std::vector<uint8_t> host_pair_dist(
                    static_cast<size_t>(kCandidateGpuIdaCenterPairPdbs) *
                    kCenterPairProjectionStates);
                for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
                    if (pair_dist[projection].size() != kCenterPairProjectionStates) {
                        throw std::runtime_error("unexpected center-pair PDB table size for GPU IDA");
                    }
                    std::copy(pair_dist[projection].begin(),
                              pair_dist[projection].end(),
                              host_pair_dist.begin() +
                                  static_cast<size_t>(projection) *
                                      kCenterPairProjectionStates);
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_pair_tables),
                                      host_pair_dist.size()),
                           "cudaMalloc(candidate center-pair PDB tables)");
                cuda_check(cudaMemcpy(d_center_pair_tables,
                                      host_pair_dist.data(),
                                      host_pair_dist.size(),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center-pair PDB tables)");
            }

            std::array<uint8_t, kNumMoves * kNumVertices> host_vertex_move_dst{};
            std::array<uint8_t, kNumMoves * kNumVertices> host_vertex_ori_delta{};
            std::array<uint8_t, kNumMoves * kNumEdges> host_edge_move_dst{};
            std::array<uint8_t, kNumMoves * kNumCenters> host_center_move_dst{};
            const MoveTables& tables = move_tables();
            for (int mi = 0; mi < kNumMoves; ++mi) {
                for (int vertex = 0; vertex < kNumVertices; ++vertex) {
                    host_vertex_move_dst[mi * kNumVertices + vertex] =
                        tables.vertex_dst[mi][vertex];
                    host_vertex_ori_delta[mi * kNumVertices + vertex] =
                        tables.vertex_ori_delta[mi][vertex];
                }
                for (int edge = 0; edge < kNumEdges; ++edge) {
                    host_edge_move_dst[mi * kNumEdges + edge] = tables.edge_dst[mi][edge];
                }
                for (int center = 0; center < kNumCenters; ++center) {
                    host_center_move_dst[mi * kNumCenters + center] =
                        tables.center_dst[mi][center];
                }
            }
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_vertex_move_dst),
                                  host_vertex_move_dst.size()),
                       "cudaMalloc(candidate vertex move table)");
            cuda_check(cudaMemcpy(d_vertex_move_dst,
                                  host_vertex_move_dst.data(),
                                  host_vertex_move_dst.size(),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate vertex move table)");
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_vertex_ori_delta),
                                  host_vertex_ori_delta.size()),
                       "cudaMalloc(candidate vertex orientation move table)");
            cuda_check(cudaMemcpy(d_vertex_ori_delta,
                                  host_vertex_ori_delta.data(),
                                  host_vertex_ori_delta.size(),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate vertex orientation move table)");
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_edge_move_dst), host_edge_move_dst.size()),
                       "cudaMalloc(candidate edge move table)");
            cuda_check(cudaMemcpy(d_edge_move_dst, host_edge_move_dst.data(), host_edge_move_dst.size(),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate edge move table)");
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_move_dst),
                                  host_center_move_dst.size()),
                       "cudaMalloc(candidate center move table)");
            cuda_check(cudaMemcpy(d_center_move_dst,
                                  host_center_move_dst.data(),
                                  host_center_move_dst.size(),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate center move table)");

            const FtoState solved = FtoState::solved();
            cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_solved_center_color),
                                  solved.center_color.size()),
                       "cudaMalloc(candidate solved center colors)");
            cuda_check(cudaMemcpy(d_solved_center_color,
                                  solved.center_color.data(),
                                  solved.center_color.size(),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate solved center colors)");

            bridge_count = static_cast<int>(bridges.size());
            if (bridge_count > kCandidateGpuIdaMaxBridgePdbs) {
                throw std::runtime_error("GPU IDA suffix search supports at most 16 center bridge PDBs");
            }
            if (bridge_count > 0) {
                const size_t bridge_bytes =
                    static_cast<size_t>(bridge_count) * static_cast<size_t>(kCenterBridgePdbStates);
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_tables), bridge_bytes),
                           "cudaMalloc(candidate bridge tables)");
                for (int i = 0; i < bridge_count; ++i) {
                    if (bridges[static_cast<size_t>(i)] == nullptr) {
                        throw std::runtime_error("null center bridge PDB");
                    }
                    bridge_specs.push_back(bridges[static_cast<size_t>(i)]->spec());
                    cuda_check(cudaMemcpy(
                                   d_bridge_tables +
                                       static_cast<size_t>(i) * static_cast<size_t>(kCenterBridgePdbStates),
                                   bridges[static_cast<size_t>(i)]->bytes_view().data(),
                                   static_cast<size_t>(kCenterBridgePdbStates),
                                   cudaMemcpyHostToDevice),
                               "cudaMemcpy(candidate bridge table)");
                }

                std::vector<int> host_full_orbits(static_cast<size_t>(bridge_count));
                std::vector<int> host_mask_orbits(static_cast<size_t>(bridge_count));
                for (int i = 0; i < bridge_count; ++i) {
                    host_full_orbits[static_cast<size_t>(i)] = bridges[static_cast<size_t>(i)]->spec().full_orbit;
                    host_mask_orbits[static_cast<size_t>(i)] = bridges[static_cast<size_t>(i)]->spec().mask_orbit;
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_full_orbits),
                                      host_full_orbits.size() * sizeof(int)),
                           "cudaMalloc(candidate bridge full orbit specs)");
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_mask_orbits),
                                      host_mask_orbits.size() * sizeof(int)),
                           "cudaMalloc(candidate bridge mask orbit specs)");
                cuda_check(cudaMemcpy(d_bridge_full_orbits, host_full_orbits.data(),
                                      host_full_orbits.size() * sizeof(int),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate bridge full orbit specs)");
                cuda_check(cudaMemcpy(d_bridge_mask_orbits, host_mask_orbits.data(),
                                      host_mask_orbits.size() * sizeof(int),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate bridge mask orbit specs)");

                const auto center_moves = host_center_orbit_move_tables();
                std::vector<uint32_t> host_full_dst(
                    static_cast<size_t>(2) * kNumMoves * kRegularCenterOrbitCount);
                std::vector<uint16_t> host_mask_dst(
                    static_cast<size_t>(2) * kNumMoves * kCenterMask3Count);
                for (int orbit = 0; orbit < 2; ++orbit) {
                    for (int mi = 0; mi < kNumMoves; ++mi) {
                        for (uint32_t rank = 0; rank < kRegularCenterOrbitCount; ++rank) {
                            const auto state = unrank_regular_centers_orbit(rank);
                            const auto child = host_move_center_orbit(state, center_moves[orbit][mi]);
                            host_full_dst[(static_cast<size_t>(orbit) * kNumMoves + mi) *
                                          kRegularCenterOrbitCount + rank] =
                                rank_regular_centers_orbit(child);
                        }
                        for (uint32_t rank = 0; rank < kCenterMask3Count; ++rank) {
                            const uint16_t mask = unrank_center_mask3(rank);
                            host_mask_dst[(static_cast<size_t>(orbit) * kNumMoves + mi) *
                                          kCenterMask3Count + rank] =
                                static_cast<uint16_t>(
                                    rank_center_mask3(host_move_mask(mask, center_moves[orbit][mi])));
                        }
                    }
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_full_rank_dst),
                                      host_full_dst.size() * sizeof(uint32_t)),
                           "cudaMalloc(candidate center full-rank move table)");
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_mask_rank_dst),
                                      host_mask_dst.size() * sizeof(uint16_t)),
                           "cudaMalloc(candidate center mask-rank move table)");
                cuda_check(cudaMemcpy(d_center_full_rank_dst, host_full_dst.data(),
                                      host_full_dst.size() * sizeof(uint32_t),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center full-rank move table)");
                cuda_check(cudaMemcpy(d_center_mask_rank_dst, host_mask_dst.data(),
                                      host_mask_dst.size() * sizeof(uint16_t),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center mask-rank move table)");
            }
            if (d_center_full_rank_dst == nullptr &&
                (projection_config.center_pdb || projection_config.center_pair_pdb)) {
                const auto center_moves = host_center_orbit_move_tables();
                std::vector<uint32_t> host_full_dst(
                    static_cast<size_t>(2) * kNumMoves * kRegularCenterOrbitCount);
                std::vector<uint16_t> host_mask_dst(
                    static_cast<size_t>(2) * kNumMoves * kCenterMask3Count);
                for (int orbit = 0; orbit < 2; ++orbit) {
                    for (int mi = 0; mi < kNumMoves; ++mi) {
                        for (uint32_t rank = 0; rank < kRegularCenterOrbitCount; ++rank) {
                            const auto state = unrank_regular_centers_orbit(rank);
                            const auto child = host_move_center_orbit(state, center_moves[orbit][mi]);
                            host_full_dst[(static_cast<size_t>(orbit) * kNumMoves + mi) *
                                          kRegularCenterOrbitCount + rank] =
                                rank_regular_centers_orbit(child);
                        }
                        for (uint32_t rank = 0; rank < kCenterMask3Count; ++rank) {
                            const uint16_t mask = unrank_center_mask3(rank);
                            host_mask_dst[(static_cast<size_t>(orbit) * kNumMoves + mi) *
                                          kCenterMask3Count + rank] =
                                static_cast<uint16_t>(
                                    rank_center_mask3(host_move_mask(mask, center_moves[orbit][mi])));
                        }
                    }
                }
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_full_rank_dst),
                                      host_full_dst.size() * sizeof(uint32_t)),
                           "cudaMalloc(candidate center full-rank move table)");
                cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_center_mask_rank_dst),
                                      host_mask_dst.size() * sizeof(uint16_t)),
                           "cudaMalloc(candidate center mask-rank move table)");
                cuda_check(cudaMemcpy(d_center_full_rank_dst, host_full_dst.data(),
                                      host_full_dst.size() * sizeof(uint32_t),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center full-rank move table)");
                cuda_check(cudaMemcpy(d_center_mask_rank_dst, host_mask_dst.data(),
                                      host_mask_dst.size() * sizeof(uint16_t),
                                      cudaMemcpyHostToDevice),
                           "cudaMemcpy(candidate center mask-rank move table)");
            }
            ok = true;
        } catch (...) {
            cudaFree(d_bridge_tables);
            cudaFree(d_vertex_table);
            cudaFree(d_center_tables);
            cudaFree(d_center_pair_tables);
            cudaFree(d_vertex_move_dst);
            cudaFree(d_vertex_ori_delta);
            cudaFree(d_edge_move_dst);
            cudaFree(d_center_move_dst);
            cudaFree(d_solved_center_color);
            cudaFree(d_vertex_rank_dst);
            cudaFree(d_center_full_rank_dst);
            cudaFree(d_center_mask_rank_dst);
            cudaFree(d_bridge_full_orbits);
            cudaFree(d_bridge_mask_orbits);
            cudaFree(d_edge_table);
            d_bridge_tables = nullptr;
            d_vertex_table = nullptr;
            d_center_tables = nullptr;
            d_center_pair_tables = nullptr;
            d_vertex_move_dst = nullptr;
            d_vertex_ori_delta = nullptr;
            d_edge_move_dst = nullptr;
            d_center_move_dst = nullptr;
            d_solved_center_color = nullptr;
            d_vertex_rank_dst = nullptr;
            d_center_full_rank_dst = nullptr;
            d_center_mask_rank_dst = nullptr;
            d_bridge_full_orbits = nullptr;
            d_bridge_mask_orbits = nullptr;
            d_edge_table = nullptr;
            cudaFree(d_ida_inputs);
            cudaFree(d_ida_results);
            cudaFree(d_ida_found_flag);
            d_ida_inputs = nullptr;
            d_ida_results = nullptr;
            d_ida_found_flag = nullptr;
            throw;
        }
    }

    ~Impl() {
        cudaFree(d_ida_found_flag);
        cudaFree(d_ida_results);
        cudaFree(d_ida_inputs);
        cudaFree(d_rank_bridge_distances);
        cudaFree(d_rank_bridge_pressure);
        cudaFree(d_rank_bridge_h);
        cudaFree(d_rank_out_bridge_ranks);
        cudaFree(d_rank_edge_h);
        cudaFree(d_rank_out_edge_ranks);
        cudaFree(d_rank_moves);
        cudaFree(d_rank_base_bridge_ranks);
        cudaFree(d_rank_base_edge_ranks);
        cudaFree(d_bridge_tables);
        cudaFree(d_vertex_table);
        cudaFree(d_center_tables);
        cudaFree(d_center_pair_tables);
        cudaFree(d_vertex_move_dst);
        cudaFree(d_vertex_ori_delta);
        cudaFree(d_edge_move_dst);
        cudaFree(d_center_move_dst);
        cudaFree(d_solved_center_color);
        cudaFree(d_vertex_rank_dst);
        cudaFree(d_center_full_rank_dst);
        cudaFree(d_center_mask_rank_dst);
        cudaFree(d_bridge_full_orbits);
        cudaFree(d_bridge_mask_orbits);
        cudaFree(d_edge_table);
    }
};

CandidateGpuScorer::CandidateGpuScorer(
    const EdgePdb* edge_pdb,
    const std::vector<const CenterBridgePdb*>& center_bridge_pdbs,
    CandidateGpuProjectionConfig projection_config)
    : impl_(std::make_unique<Impl>(edge_pdb, center_bridge_pdbs, projection_config)) {}

CandidateGpuScorer::~CandidateGpuScorer() = default;

bool CandidateGpuScorer::available() const {
    return impl_ != nullptr && impl_->ok;
}

size_t CandidateGpuScorer::center_bridge_count() const {
    return impl_ == nullptr ? 0 : static_cast<size_t>(impl_->bridge_count);
}

CandidateGpuIdaResult CandidateGpuScorer::search_ida_suffixes(
    const std::vector<CandidateGpuIdaInput>& inputs,
    int remaining_depth) const {

    if (impl_ == nullptr || !impl_->ok) {
        throw std::runtime_error("candidate GPU scorer is not available");
    }
    if (remaining_depth < 0 || remaining_depth > kCandidateGpuIdaMaxSuffixDepth) {
        throw std::runtime_error("GPU IDA suffix depth is out of range");
    }
    if (inputs.size() > static_cast<size_t>(std::numeric_limits<int>::max())) {
        throw std::runtime_error("too many GPU IDA suffix inputs");
    }

    CandidateGpuIdaResult out;
    out.complete = true;
    if (inputs.empty()) return out;

    std::vector<DeviceGpuIdaInput> host_inputs(inputs.size());
    for (size_t i = 0; i < inputs.size(); ++i) {
        const CandidateGpuIdaInput& input = inputs[i];
        if (input.prefix_length > kCandidateGpuIdaMaxPrefixMoves) {
            throw std::runtime_error("GPU IDA prefix path is too long");
        }
        DeviceGpuIdaInput& device_input = host_inputs[i];
        device_input.state = make_device_state(input.state);
        if (input.has_rank_data &&
            input.center_bridge_rank_count == static_cast<uint8_t>(impl_->bridge_count)) {
            device_input.edge_rank = input.edge_rank;
            for (int bridge = 0; bridge < impl_->bridge_count; ++bridge) {
                device_input.bridge_ranks[bridge] =
                    input.center_bridge_ranks[static_cast<size_t>(bridge)];
            }
        } else {
            device_input.edge_rank = rank_edges_even_12(input.state.edge_perm);
            for (int bridge = 0; bridge < impl_->bridge_count; ++bridge) {
                device_input.bridge_ranks[bridge] = static_cast<uint32_t>(
                    rank_center_bridge_projection(
                        input.state,
                        impl_->bridge_specs[static_cast<size_t>(bridge)]));
            }
        }
        if (input.has_rank_data) {
            device_input.vertex_raw_rank = input.vertex_raw_rank;
            device_input.center_ranks[0] = input.center_ranks[0];
            device_input.center_ranks[1] = input.center_ranks[1];
            for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
                device_input.center_pair_ranks[projection] =
                    input.center_pair_ranks[static_cast<size_t>(projection)];
            }
        } else {
            device_input.vertex_raw_rank = rank_vertices_raw(input.state);
            const auto center_ranks = rank_regular_centers(input.state);
            device_input.center_ranks[0] = center_ranks[0];
            device_input.center_ranks[1] = center_ranks[1];
            const auto center_pair_ranks = rank_center_pair_projections(input.state);
            for (int projection = 0; projection < kCandidateGpuIdaCenterPairPdbs; ++projection) {
                device_input.center_pair_ranks[projection] =
                    center_pair_ranks[static_cast<size_t>(projection)];
            }
        }
        for (int move = 0; move < input.prefix_length; ++move) {
            device_input.prefix_moves[move] = input.prefix_moves[static_cast<size_t>(move)];
        }
        device_input.prefix_length = input.prefix_length;
        device_input.last_move = static_cast<uint8_t>(move_index(input.last_move));
        device_input.has_last_move = input.has_last_move ? 1u : 0u;
        device_input.commutation_pruning = input.commutation_pruning ? 1u : 0u;
    }

    const int n = static_cast<int>(host_inputs.size());
    std::vector<DeviceGpuIdaResult> host_results(host_inputs.size());
    const auto start = std::chrono::steady_clock::now();
    {
        std::lock_guard<std::mutex> lock(impl_->ida_workspace_mutex);
        impl_->ensure_ida_workspace(host_inputs.size());
        cuda_check(cudaMemcpy(impl_->d_ida_inputs,
                              host_inputs.data(),
                              host_inputs.size() * sizeof(DeviceGpuIdaInput),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate GPU IDA inputs)");
        cuda_check(cudaMemset(impl_->d_ida_results,
                              0,
                              host_results.size() * sizeof(DeviceGpuIdaResult)),
                   "cudaMemset(candidate GPU IDA results)");
        cuda_check(cudaMemset(impl_->d_ida_found_flag, 0, sizeof(int)),
                   "cudaMemset(candidate GPU IDA found flag)");

        const int blocks = (n + kIdaThreads - 1) / kIdaThreads;
        search_ida_suffixes_kernel<<<blocks, kIdaThreads>>>(
            impl_->d_ida_inputs,
            n,
            remaining_depth,
            impl_->d_vertex_move_dst,
            impl_->d_vertex_ori_delta,
            impl_->d_edge_move_dst,
            impl_->d_center_move_dst,
            impl_->d_solved_center_color,
            impl_->d_edge_table,
            impl_->edge_format,
            impl_->d_vertex_table,
            impl_->d_center_tables,
            impl_->d_center_pair_tables,
            impl_->d_vertex_rank_dst,
            impl_->d_bridge_tables,
            impl_->bridge_count,
            impl_->d_center_full_rank_dst,
            impl_->d_center_mask_rank_dst,
            impl_->d_bridge_full_orbits,
            impl_->d_bridge_mask_orbits,
            impl_->projection_config.vertex_pdb ? 1 : 0,
            impl_->projection_config.center_pdb ? 1 : 0,
            impl_->projection_config.center_pair_pdb ? 1 : 0,
            impl_->projection_config.child_pruning ? 1 : 0,
            impl_->projection_config.child_prune_max_remaining,
            impl_->d_ida_results,
            impl_->d_ida_found_flag);
        cuda_check(cudaGetLastError(), "search_ida_suffixes_kernel launch");
        cuda_check(cudaDeviceSynchronize(), "search_ida_suffixes_kernel sync");
        cuda_check(cudaMemcpy(host_results.data(),
                              impl_->d_ida_results,
                              host_results.size() * sizeof(DeviceGpuIdaResult),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate GPU IDA results)");
    }
    const auto end = std::chrono::steady_clock::now();
    out.elapsed_ms = static_cast<uint64_t>(
        std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count());

    for (const DeviceGpuIdaResult& result : host_results) {
        out.nodes += static_cast<uint64_t>(result.nodes);
        out.child_evaluated += static_cast<uint64_t>(result.child_evaluated);
        out.child_pruned += static_cast<uint64_t>(result.child_pruned);
    }
    for (size_t i = 0; i < host_results.size(); ++i) {
        const DeviceGpuIdaResult& result = host_results[i];
        if (result.found == 0) continue;
        out.found = true;
        out.found_input = static_cast<int>(i);
        const CandidateGpuIdaInput& input = inputs[i];
        out.solution.reserve(
            static_cast<size_t>(input.prefix_length) +
            static_cast<size_t>(result.suffix_length));
        for (int move = 0; move < input.prefix_length; ++move) {
            out.solution.push_back(
                static_cast<Move>(input.prefix_moves[static_cast<size_t>(move)]));
        }
        for (int move = 0; move < result.suffix_length; ++move) {
            out.solution.push_back(static_cast<Move>(result.suffix_moves[move]));
        }
        break;
    }
    return out;
}

CandidateGpuScores CandidateGpuScorer::score(
    const std::vector<uint64_t>& edge_ranks,
    const std::vector<uint32_t>& center_bridge_ranks_flat) const {
    if (impl_ == nullptr || !impl_->ok) {
        throw std::runtime_error("candidate GPU scorer is not available");
    }
    const int n = static_cast<int>(edge_ranks.size());
    if (n < 0) throw std::runtime_error("too many candidate scores");
    if (center_bridge_ranks_flat.size() != edge_ranks.size() * center_bridge_count()) {
        throw std::runtime_error("candidate GPU bridge-rank batch has wrong size");
    }

    CandidateGpuScores out;
    out.edge_h.assign(edge_ranks.size(), -1);
    out.center_bridge_h.assign(edge_ranks.size(), -1);
    out.center_bridge_pressure.assign(edge_ranks.size(), -1);
    out.center_bridge_distances_flat.assign(
        edge_ranks.size() * center_bridge_count(),
        0xFFu);
    if (edge_ranks.empty()) return out;

    uint64_t* d_edge_ranks = nullptr;
    uint32_t* d_bridge_ranks = nullptr;
    int* d_edge_h = nullptr;
    int* d_bridge_h = nullptr;
    int* d_bridge_pressure = nullptr;
    uint8_t* d_bridge_distances = nullptr;

    try {
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_edge_ranks),
                              edge_ranks.size() * sizeof(uint64_t)),
                   "cudaMalloc(candidate edge ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_ranks),
                              std::max<size_t>(size_t{1}, center_bridge_ranks_flat.size()) *
                                  sizeof(uint32_t)),
                   "cudaMalloc(candidate bridge ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_edge_h), edge_ranks.size() * sizeof(int)),
                   "cudaMalloc(candidate edge scores)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_h), edge_ranks.size() * sizeof(int)),
                   "cudaMalloc(candidate bridge scores)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_pressure), edge_ranks.size() * sizeof(int)),
                   "cudaMalloc(candidate bridge pressure scores)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_distances),
                              std::max<size_t>(size_t{1}, out.center_bridge_distances_flat.size())),
                   "cudaMalloc(candidate bridge distance scores)");

        cuda_check(cudaMemcpy(d_edge_ranks, edge_ranks.data(), edge_ranks.size() * sizeof(uint64_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate edge ranks)");
        if (!center_bridge_ranks_flat.empty()) {
            cuda_check(cudaMemcpy(d_bridge_ranks, center_bridge_ranks_flat.data(),
                                  center_bridge_ranks_flat.size() * sizeof(uint32_t),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate bridge ranks)");
        }

        const int blocks = (n + kThreads - 1) / kThreads;
        score_candidates_kernel<<<blocks, kThreads>>>(
            d_edge_ranks,
            d_bridge_ranks,
            n,
            impl_->d_edge_table,
            impl_->edge_format,
            impl_->d_bridge_tables,
            impl_->bridge_count,
            d_edge_h,
            d_bridge_h,
            d_bridge_pressure,
            d_bridge_distances);
        cuda_check(cudaGetLastError(), "score_candidates_kernel launch");
        cuda_check(cudaDeviceSynchronize(), "score_candidates_kernel sync");

        cuda_check(cudaMemcpy(out.edge_h.data(), d_edge_h, edge_ranks.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate edge scores)");
        cuda_check(cudaMemcpy(out.center_bridge_h.data(), d_bridge_h, edge_ranks.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge scores)");
        cuda_check(cudaMemcpy(out.center_bridge_pressure.data(), d_bridge_pressure,
                              edge_ranks.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge pressure scores)");
        if (!out.center_bridge_distances_flat.empty()) {
            cuda_check(cudaMemcpy(out.center_bridge_distances_flat.data(), d_bridge_distances,
                                  out.center_bridge_distances_flat.size(),
                                  cudaMemcpyDeviceToHost),
                       "cudaMemcpy(candidate bridge distance scores)");
        }

        cudaFree(d_bridge_distances);
        cudaFree(d_bridge_pressure);
        cudaFree(d_bridge_h);
        cudaFree(d_edge_h);
        cudaFree(d_bridge_ranks);
        cudaFree(d_edge_ranks);
    } catch (...) {
        cudaFree(d_bridge_distances);
        cudaFree(d_bridge_pressure);
        cudaFree(d_bridge_h);
        cudaFree(d_edge_h);
        cudaFree(d_bridge_ranks);
        cudaFree(d_edge_ranks);
        throw;
    }

    return out;
}

CandidateGpuEdgeMutationScores CandidateGpuScorer::score_edge_mutations(
    const std::vector<uint64_t>& base_edge_ranks,
    const std::vector<uint8_t>& moves) const {
    if (impl_ == nullptr || !impl_->ok) {
        throw std::runtime_error("candidate GPU scorer is not available");
    }
    if (base_edge_ranks.size() != moves.size()) {
        throw std::runtime_error("edge mutation batch has mismatched rank/move counts");
    }
    const int n = static_cast<int>(base_edge_ranks.size());
    if (n < 0) throw std::runtime_error("too many edge mutation scores");

    CandidateGpuEdgeMutationScores out;
    out.edge_rank.assign(base_edge_ranks.size(), 0);
    out.edge_h.assign(base_edge_ranks.size(), -1);
    if (base_edge_ranks.empty()) return out;
    if (impl_->d_edge_table == nullptr) {
        throw std::runtime_error("edge mutation scoring requires an edge PDB");
    }

    uint64_t* d_base_edge_ranks = nullptr;
    uint8_t* d_moves = nullptr;
    uint64_t* d_out_edge_ranks = nullptr;
    int* d_edge_h = nullptr;

    try {
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_base_edge_ranks),
                              base_edge_ranks.size() * sizeof(uint64_t)),
                   "cudaMalloc(candidate edge mutation ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_moves), moves.size() * sizeof(uint8_t)),
                   "cudaMalloc(candidate edge mutation moves)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_out_edge_ranks),
                              out.edge_rank.size() * sizeof(uint64_t)),
                   "cudaMalloc(candidate edge mutation output ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_edge_h), out.edge_h.size() * sizeof(int)),
                   "cudaMalloc(candidate edge mutation scores)");

        cuda_check(cudaMemcpy(d_base_edge_ranks, base_edge_ranks.data(),
                              base_edge_ranks.size() * sizeof(uint64_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate edge mutation ranks)");
        cuda_check(cudaMemcpy(d_moves, moves.data(), moves.size() * sizeof(uint8_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate edge mutation moves)");

        const int blocks = (n + kThreads - 1) / kThreads;
        score_edge_mutations_kernel<<<blocks, kThreads>>>(
            d_base_edge_ranks,
            d_moves,
            n,
            impl_->d_edge_table,
            impl_->edge_format,
            impl_->d_edge_move_dst,
            d_out_edge_ranks,
            d_edge_h);
        cuda_check(cudaGetLastError(), "score_edge_mutations_kernel launch");
        cuda_check(cudaDeviceSynchronize(), "score_edge_mutations_kernel sync");

        cuda_check(cudaMemcpy(out.edge_rank.data(), d_out_edge_ranks,
                              out.edge_rank.size() * sizeof(uint64_t),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate edge mutation output ranks)");
        cuda_check(cudaMemcpy(out.edge_h.data(), d_edge_h, out.edge_h.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate edge mutation scores)");

        cudaFree(d_edge_h);
        cudaFree(d_out_edge_ranks);
        cudaFree(d_moves);
        cudaFree(d_base_edge_ranks);
    } catch (...) {
        cudaFree(d_edge_h);
        cudaFree(d_out_edge_ranks);
        cudaFree(d_moves);
        cudaFree(d_base_edge_ranks);
        throw;
    }

    return out;
}

CandidateGpuBridgeMutationScores CandidateGpuScorer::score_bridge_mutations(
    const std::vector<uint32_t>& base_center_bridge_ranks_flat,
    const std::vector<uint8_t>& moves) const {
    if (impl_ == nullptr || !impl_->ok) {
        throw std::runtime_error("candidate GPU scorer is not available");
    }
    const size_t bridge_count = center_bridge_count();
    if (bridge_count == 0) {
        throw std::runtime_error("bridge mutation scoring requires center bridge PDBs");
    }
    if (base_center_bridge_ranks_flat.size() != moves.size() * bridge_count) {
        throw std::runtime_error("bridge mutation batch has wrong rank count");
    }
    const int n = static_cast<int>(moves.size());
    if (n < 0) throw std::runtime_error("too many bridge mutation scores");

    CandidateGpuBridgeMutationScores out;
    out.center_bridge_ranks_flat.assign(base_center_bridge_ranks_flat.size(), 0);
    out.center_bridge_h.assign(moves.size(), -1);
    out.center_bridge_pressure.assign(moves.size(), -1);
    out.center_bridge_distances_flat.assign(base_center_bridge_ranks_flat.size(), 0xFFu);
    if (moves.empty()) return out;

    uint32_t* d_base_bridge_ranks = nullptr;
    uint8_t* d_moves = nullptr;
    uint32_t* d_out_bridge_ranks = nullptr;
    int* d_bridge_h = nullptr;
    int* d_bridge_pressure = nullptr;
    uint8_t* d_bridge_distances = nullptr;

    try {
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_base_bridge_ranks),
                              base_center_bridge_ranks_flat.size() * sizeof(uint32_t)),
                   "cudaMalloc(candidate bridge mutation ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_moves), moves.size() * sizeof(uint8_t)),
                   "cudaMalloc(candidate bridge mutation moves)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_out_bridge_ranks),
                              out.center_bridge_ranks_flat.size() * sizeof(uint32_t)),
                   "cudaMalloc(candidate bridge mutation output ranks)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_h),
                              out.center_bridge_h.size() * sizeof(int)),
                   "cudaMalloc(candidate bridge mutation scores)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_pressure),
                              out.center_bridge_pressure.size() * sizeof(int)),
                   "cudaMalloc(candidate bridge mutation pressure scores)");
        cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_bridge_distances),
                              out.center_bridge_distances_flat.size()),
                   "cudaMalloc(candidate bridge mutation distance scores)");

        cuda_check(cudaMemcpy(d_base_bridge_ranks, base_center_bridge_ranks_flat.data(),
                              base_center_bridge_ranks_flat.size() * sizeof(uint32_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate bridge mutation ranks)");
        cuda_check(cudaMemcpy(d_moves, moves.data(), moves.size() * sizeof(uint8_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate bridge mutation moves)");

        const int blocks = (n + kThreads - 1) / kThreads;
        score_bridge_mutations_kernel<<<blocks, kThreads>>>(
            d_base_bridge_ranks,
            d_moves,
            n,
            impl_->d_bridge_tables,
            impl_->bridge_count,
            impl_->d_center_full_rank_dst,
            impl_->d_center_mask_rank_dst,
            impl_->d_bridge_full_orbits,
            impl_->d_bridge_mask_orbits,
            d_out_bridge_ranks,
            d_bridge_h,
            d_bridge_pressure,
            d_bridge_distances);
        cuda_check(cudaGetLastError(), "score_bridge_mutations_kernel launch");
        cuda_check(cudaDeviceSynchronize(), "score_bridge_mutations_kernel sync");

        cuda_check(cudaMemcpy(out.center_bridge_ranks_flat.data(), d_out_bridge_ranks,
                              out.center_bridge_ranks_flat.size() * sizeof(uint32_t),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge mutation output ranks)");
        cuda_check(cudaMemcpy(out.center_bridge_h.data(), d_bridge_h,
                              out.center_bridge_h.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge mutation scores)");
        cuda_check(cudaMemcpy(out.center_bridge_pressure.data(), d_bridge_pressure,
                              out.center_bridge_pressure.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge mutation pressure scores)");
        cuda_check(cudaMemcpy(out.center_bridge_distances_flat.data(), d_bridge_distances,
                              out.center_bridge_distances_flat.size(),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate bridge mutation distance scores)");

        cudaFree(d_bridge_distances);
        cudaFree(d_bridge_pressure);
        cudaFree(d_bridge_h);
        cudaFree(d_out_bridge_ranks);
        cudaFree(d_moves);
        cudaFree(d_base_bridge_ranks);
    } catch (...) {
        cudaFree(d_bridge_distances);
        cudaFree(d_bridge_pressure);
        cudaFree(d_bridge_h);
        cudaFree(d_out_bridge_ranks);
        cudaFree(d_moves);
        cudaFree(d_base_bridge_ranks);
        throw;
    }

    return out;
}

CandidateGpuRankMutationScores CandidateGpuScorer::score_rank_mutations(
    const std::vector<uint64_t>& base_edge_ranks,
    const std::vector<uint32_t>& base_center_bridge_ranks_flat,
    const std::vector<uint8_t>& moves) const {
    if (impl_ == nullptr || !impl_->ok) {
        throw std::runtime_error("candidate GPU scorer is not available");
    }
    if (base_edge_ranks.size() != moves.size()) {
        throw std::runtime_error("rank mutation batch has mismatched edge/move counts");
    }
    const size_t bridge_count = center_bridge_count();
    if (base_center_bridge_ranks_flat.size() != moves.size() * bridge_count) {
        throw std::runtime_error("rank mutation batch has wrong bridge-rank count");
    }
    const int n = static_cast<int>(moves.size());
    if (n < 0) throw std::runtime_error("too many rank mutation scores");
    if (!moves.empty() && impl_->d_edge_table == nullptr) {
        throw std::runtime_error("rank mutation scoring requires an edge PDB");
    }

    CandidateGpuRankMutationScores out;
    out.edge.edge_rank.assign(base_edge_ranks.size(), 0);
    out.edge.edge_h.assign(base_edge_ranks.size(), -1);
    out.bridge.center_bridge_ranks_flat.assign(base_center_bridge_ranks_flat.size(), 0);
    out.bridge.center_bridge_h.assign(moves.size(), -1);
    out.bridge.center_bridge_pressure.assign(moves.size(), -1);
    out.bridge.center_bridge_distances_flat.assign(base_center_bridge_ranks_flat.size(), 0xFFu);
    out.has_bridge = bridge_count > 0;
    if (moves.empty()) return out;

    std::lock_guard<std::mutex> workspace_lock(impl_->rank_workspace_mutex);
    impl_->ensure_rank_workspace(base_edge_ranks.size(), base_center_bridge_ranks_flat.size());

    cuda_check(cudaMemcpy(impl_->d_rank_base_edge_ranks, base_edge_ranks.data(),
                              base_edge_ranks.size() * sizeof(uint64_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate rank mutation edge ranks)");
    if (!base_center_bridge_ranks_flat.empty()) {
        cuda_check(cudaMemcpy(impl_->d_rank_base_bridge_ranks, base_center_bridge_ranks_flat.data(),
                                  base_center_bridge_ranks_flat.size() * sizeof(uint32_t),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(candidate rank mutation bridge ranks)");
    }
    cuda_check(cudaMemcpy(impl_->d_rank_moves, moves.data(), moves.size() * sizeof(uint8_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(candidate rank mutation moves)");

    const int blocks = (n + kThreads - 1) / kThreads;
    score_rank_mutations_kernel<<<blocks, kThreads>>>(
            impl_->d_rank_base_edge_ranks,
            impl_->d_rank_base_bridge_ranks,
            impl_->d_rank_moves,
            n,
            impl_->d_edge_table,
            impl_->edge_format,
            impl_->d_edge_move_dst,
            impl_->d_bridge_tables,
            impl_->bridge_count,
            impl_->d_center_full_rank_dst,
            impl_->d_center_mask_rank_dst,
            impl_->d_bridge_full_orbits,
            impl_->d_bridge_mask_orbits,
            impl_->d_rank_out_edge_ranks,
            impl_->d_rank_edge_h,
            impl_->d_rank_out_bridge_ranks,
            impl_->d_rank_bridge_h,
            impl_->d_rank_bridge_pressure,
            impl_->d_rank_bridge_distances);
    cuda_check(cudaGetLastError(), "score_rank_mutations_kernel launch");
    cuda_check(cudaDeviceSynchronize(), "score_rank_mutations_kernel sync");

    cuda_check(cudaMemcpy(out.edge.edge_rank.data(), impl_->d_rank_out_edge_ranks,
                              out.edge.edge_rank.size() * sizeof(uint64_t),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate rank mutation output edge ranks)");
    cuda_check(cudaMemcpy(out.edge.edge_h.data(), impl_->d_rank_edge_h,
                              out.edge.edge_h.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate rank mutation edge scores)");
    if (!out.bridge.center_bridge_ranks_flat.empty()) {
        cuda_check(cudaMemcpy(out.bridge.center_bridge_ranks_flat.data(), impl_->d_rank_out_bridge_ranks,
                                  out.bridge.center_bridge_ranks_flat.size() * sizeof(uint32_t),
                                  cudaMemcpyDeviceToHost),
                       "cudaMemcpy(candidate rank mutation output bridge ranks)");
        cuda_check(cudaMemcpy(out.bridge.center_bridge_distances_flat.data(), impl_->d_rank_bridge_distances,
                                  out.bridge.center_bridge_distances_flat.size(),
                                  cudaMemcpyDeviceToHost),
                       "cudaMemcpy(candidate rank mutation bridge distances)");
    }
    cuda_check(cudaMemcpy(out.bridge.center_bridge_h.data(), impl_->d_rank_bridge_h,
                              out.bridge.center_bridge_h.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate rank mutation bridge scores)");
    cuda_check(cudaMemcpy(out.bridge.center_bridge_pressure.data(), impl_->d_rank_bridge_pressure,
                              out.bridge.center_bridge_pressure.size() * sizeof(int),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(candidate rank mutation bridge pressure)");
    return out;
}

std::future<CandidateGpuRankMutationScores> CandidateGpuScorer::score_rank_mutations_async(
    std::vector<uint64_t> base_edge_ranks,
    std::vector<uint32_t> base_center_bridge_ranks_flat,
    std::vector<uint8_t> moves) const {
    return std::async(
        std::launch::async,
        [this,
         base_edge_ranks = std::move(base_edge_ranks),
         base_center_bridge_ranks_flat = std::move(base_center_bridge_ranks_flat),
         moves = std::move(moves)]() {
            return score_rank_mutations(base_edge_ranks, base_center_bridge_ranks_flat, moves);
        });
}

CandidateGpuRankMutationWorker::CandidateGpuRankMutationWorker(const CandidateGpuScorer& scorer)
    : scorer_(&scorer),
      worker_(&CandidateGpuRankMutationWorker::run, this) {}

CandidateGpuRankMutationWorker::~CandidateGpuRankMutationWorker() {
    {
        std::lock_guard<std::mutex> lock(mutex_);
        stop_ = true;
    }
    cv_.notify_all();
    if (worker_.joinable()) {
        worker_.join();
    }
}

void CandidateGpuRankMutationWorker::submit(
    std::vector<uint64_t> base_edge_ranks,
    std::vector<uint32_t> base_center_bridge_ranks_flat,
    std::vector<uint8_t> moves) {
    {
        std::lock_guard<std::mutex> lock(mutex_);
        if (job_ready_ || result_ready_) {
            throw std::runtime_error("candidate GPU rank mutation worker already has an outstanding job");
        }
        base_edge_ranks_ = std::move(base_edge_ranks);
        base_center_bridge_ranks_flat_ = std::move(base_center_bridge_ranks_flat);
        moves_ = std::move(moves);
        result_ = CandidateGpuRankMutationScores{};
        exception_ = nullptr;
        job_ready_ = true;
    }
    cv_.notify_all();
}

CandidateGpuRankMutationScores CandidateGpuRankMutationWorker::get() {
    std::unique_lock<std::mutex> lock(mutex_);
    cv_.wait(lock, [&]() { return result_ready_; });
    if (exception_ != nullptr) {
        std::exception_ptr ex = exception_;
        result_ready_ = false;
        exception_ = nullptr;
        lock.unlock();
        std::rethrow_exception(ex);
    }
    CandidateGpuRankMutationScores out = std::move(result_);
    result_ = CandidateGpuRankMutationScores{};
    result_ready_ = false;
    return out;
}

void CandidateGpuRankMutationWorker::run() {
    while (true) {
        std::vector<uint64_t> base_edge_ranks;
        std::vector<uint32_t> base_center_bridge_ranks_flat;
        std::vector<uint8_t> moves;
        {
            std::unique_lock<std::mutex> lock(mutex_);
            cv_.wait(lock, [&]() { return stop_ || job_ready_; });
            if (stop_ && !job_ready_) {
                return;
            }
            base_edge_ranks = std::move(base_edge_ranks_);
            base_center_bridge_ranks_flat = std::move(base_center_bridge_ranks_flat_);
            moves = std::move(moves_);
            job_ready_ = false;
        }

        CandidateGpuRankMutationScores result;
        std::exception_ptr exception;
        try {
            const auto start = std::chrono::steady_clock::now();
            result = scorer_->score_rank_mutations(
                base_edge_ranks,
                base_center_bridge_ranks_flat,
                moves);
            const auto end = std::chrono::steady_clock::now();
            result.worker_elapsed_ms = static_cast<uint64_t>(
                std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count());
        } catch (...) {
            exception = std::current_exception();
        }

        {
            std::lock_guard<std::mutex> lock(mutex_);
            result_ = std::move(result);
            exception_ = exception;
            result_ready_ = true;
        }
        cv_.notify_all();
    }
}

} // namespace fto
