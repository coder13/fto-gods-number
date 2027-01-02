#include "fto/center_bridge.h"

#include <cuda_runtime.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>

namespace fto {

namespace {

constexpr int kThreads = 256;

__device__ bool atomic_set_bridge_byte_if_unset(uint8_t* data, uint32_t idx, uint8_t value) {
    auto byte_ptr = reinterpret_cast<unsigned long long>(data + idx);
    auto word_ptr = reinterpret_cast<unsigned int*>(byte_ptr & ~0x3ull);
    const unsigned int shift = static_cast<unsigned int>((byte_ptr & 0x3ull) * 8ull);
    const unsigned int mask = 0xFFu << shift;
    const unsigned int value_word = static_cast<unsigned int>(value) << shift;

    unsigned int old_word = *word_ptr;
    while (true) {
        const unsigned int old_byte = (old_word & mask) >> shift;
        if (old_byte != 0xFFu) return false;
        const unsigned int new_word = (old_word & ~mask) | value_word;
        const unsigned int observed = atomicCAS(word_ptr, old_word, new_word);
        if (observed == old_word) return true;
        old_word = observed;
    }
}

__global__ void expand_center_bridge_frontier_kernel(
    const uint32_t* frontier,
    uint32_t frontier_size,
    uint8_t* dist,
    uint8_t next_distance,
    uint32_t* next_frontier,
    uint32_t frontier_capacity,
    uint32_t* next_count,
    uint32_t* overflow,
    const uint32_t* full_rank_dst,
    const uint16_t* mask_rank_dst,
    int full_orbit,
    int mask_orbit) {

    const uint32_t tid = blockIdx.x * blockDim.x + threadIdx.x;
    if (tid >= frontier_size) return;

    const uint32_t rank = frontier[tid];
    const uint32_t full_rank = rank / kCenterMask3Count;
    const uint32_t mask_rank = rank % kCenterMask3Count;

    for (int mi = 0; mi < kNumMoves; ++mi) {
        const uint32_t child_full =
            full_rank_dst[(full_orbit * kNumMoves + mi) * kRegularCenterOrbitCount + full_rank];
        const uint32_t child_mask =
            mask_rank_dst[(mask_orbit * kNumMoves + mi) * kCenterMask3Count + mask_rank];
        const uint32_t child_rank = child_full * kCenterMask3Count + child_mask;
        if (atomic_set_bridge_byte_if_unset(dist, child_rank, next_distance)) {
            const uint32_t pos = atomicAdd(next_count, 1u);
            if (pos < frontier_capacity) {
                next_frontier[pos] = child_rank;
            } else {
                atomicExch(overflow, 1u);
            }
        }
    }
}

void cuda_check(cudaError_t err, const char* what) {
    if (err != cudaSuccess) {
        throw std::runtime_error(std::string(what) + ": " + cudaGetErrorString(err));
    }
}

std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> center_orbit_move_tables_for_cuda() {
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

std::array<uint8_t, 12> move_center_orbit_for_cuda(
    const std::array<uint8_t, 12>& state,
    const std::array<uint8_t, 12>& move_dst) {
    std::array<uint8_t, 12> child{};
    for (int src = 0; src < 12; ++src) {
        child[move_dst[src]] = state[src];
    }
    return child;
}

uint16_t move_mask_for_cuda(uint16_t mask, const std::array<uint8_t, 12>& move_dst) {
    uint16_t child = 0;
    for (int src = 0; src < 12; ++src) {
        if ((mask & (uint16_t{1} << src)) != 0) {
            child |= static_cast<uint16_t>(uint16_t{1} << move_dst[src]);
        }
    }
    return child;
}

void build_center_bridge_rank_move_tables(
    std::vector<uint32_t>& full_rank_dst,
    std::vector<uint16_t>& mask_rank_dst) {
    full_rank_dst.assign(
        static_cast<size_t>(2) * kNumMoves * kRegularCenterOrbitCount,
        uint32_t{0});
    mask_rank_dst.assign(
        static_cast<size_t>(2) * kNumMoves * kCenterMask3Count,
        uint16_t{0});

    const auto move_dst = center_orbit_move_tables_for_cuda();
    for (int orbit = 0; orbit < 2; ++orbit) {
        for (int mi = 0; mi < kNumMoves; ++mi) {
            for (uint32_t rank = 0; rank < kRegularCenterOrbitCount; ++rank) {
                const auto state = unrank_regular_centers_orbit(rank);
                const auto child = move_center_orbit_for_cuda(state, move_dst[orbit][mi]);
                full_rank_dst[(orbit * kNumMoves + mi) * kRegularCenterOrbitCount + rank] =
                    rank_regular_centers_orbit(child);
            }
            for (uint32_t rank = 0; rank < kCenterMask3Count; ++rank) {
                const uint16_t mask = unrank_center_mask3(rank);
                mask_rank_dst[(orbit * kNumMoves + mi) * kCenterMask3Count + rank] =
                    static_cast<uint16_t>(rank_center_mask3(move_mask_for_cuda(mask, move_dst[orbit][mi])));
            }
        }
    }
}

} // namespace

CenterBridgeStats center_bridge_pdb_generate_cuda(
    CenterBridgePdb& pdb,
    int max_depth,
    const CenterBridgeProgressCallback& progress) {
    if (!center_bridge_spec_valid(pdb.spec())) {
        throw std::runtime_error("invalid center bridge spec");
    }

    int device_count = 0;
    cuda_check(cudaGetDeviceCount(&device_count), "cudaGetDeviceCount");
    if (device_count <= 0) {
        throw std::runtime_error("no CUDA device available");
    }

    std::vector<uint32_t> host_full_rank_dst;
    std::vector<uint16_t> host_mask_rank_dst;
    build_center_bridge_rank_move_tables(host_full_rank_dst, host_mask_rank_dst);

    pdb.fill_unset();
    const uint32_t solved_rank = static_cast<uint32_t>(
        rank_center_bridge_projection(FtoState::solved(), pdb.spec()));
    pdb.set(solved_rank, 0);

    CenterBridgeStats stats;
    stats.used_gpu = true;
    stats.visited = 1;

    uint8_t* d_dist = nullptr;
    uint32_t* d_frontier = nullptr;
    uint32_t* d_next_frontier = nullptr;
    uint32_t* d_next_count = nullptr;
    uint32_t* d_overflow = nullptr;
    uint32_t* d_full_rank_dst = nullptr;
    uint16_t* d_mask_rank_dst = nullptr;

    const uint32_t frontier_capacity = static_cast<uint32_t>(kCenterBridgePdbStates);
    const auto start = std::chrono::steady_clock::now();

    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_dist), static_cast<size_t>(kCenterBridgePdbStates)),
               "cudaMalloc(center bridge dist)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_frontier),
                          static_cast<size_t>(frontier_capacity) * sizeof(uint32_t)),
               "cudaMalloc(center bridge frontier)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_next_frontier),
                          static_cast<size_t>(frontier_capacity) * sizeof(uint32_t)),
               "cudaMalloc(center bridge next frontier)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_next_count), sizeof(uint32_t)),
               "cudaMalloc(center bridge next count)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_overflow), sizeof(uint32_t)),
               "cudaMalloc(center bridge overflow)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_full_rank_dst),
                          host_full_rank_dst.size() * sizeof(uint32_t)),
               "cudaMalloc(center bridge full move table)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_mask_rank_dst),
                          host_mask_rank_dst.size() * sizeof(uint16_t)),
               "cudaMalloc(center bridge mask move table)");

    try {
        cuda_check(cudaMemcpy(d_full_rank_dst, host_full_rank_dst.data(),
                              host_full_rank_dst.size() * sizeof(uint32_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(center bridge full move table)");
        cuda_check(cudaMemcpy(d_mask_rank_dst, host_mask_rank_dst.data(),
                              host_mask_rank_dst.size() * sizeof(uint16_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(center bridge mask move table)");
        cuda_check(cudaMemcpy(d_dist, pdb.bytes_view().data(), static_cast<size_t>(kCenterBridgePdbStates),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(center bridge initial table)");
        cuda_check(cudaMemcpy(d_frontier, &solved_rank, sizeof(uint32_t), cudaMemcpyHostToDevice),
                   "cudaMemcpy(center bridge initial frontier)");

        uint32_t frontier_size = 1;
        for (int depth = 0; frontier_size > 0; ++depth) {
            if (max_depth >= 0 && depth >= max_depth) {
                stats.max_depth_completed = depth;
                break;
            }

            const uint32_t zero = 0;
            cuda_check(cudaMemcpy(d_next_count, &zero, sizeof(uint32_t), cudaMemcpyHostToDevice),
                       "cudaMemcpy(center bridge reset next count)");
            cuda_check(cudaMemcpy(d_overflow, &zero, sizeof(uint32_t), cudaMemcpyHostToDevice),
                       "cudaMemcpy(center bridge reset overflow)");

            const uint32_t blocks = (frontier_size + kThreads - 1) / kThreads;
            expand_center_bridge_frontier_kernel<<<blocks, kThreads>>>(
                d_frontier,
                frontier_size,
                d_dist,
                static_cast<uint8_t>(depth + 1),
                d_next_frontier,
                frontier_capacity,
                d_next_count,
                d_overflow,
                d_full_rank_dst,
                d_mask_rank_dst,
                pdb.spec().full_orbit,
                pdb.spec().mask_orbit);
            cuda_check(cudaGetLastError(), "expand_center_bridge_frontier_kernel launch");
            cuda_check(cudaDeviceSynchronize(), "expand_center_bridge_frontier_kernel sync");

            uint32_t next_size = 0;
            uint32_t overflow = 0;
            cuda_check(cudaMemcpy(&next_size, d_next_count, sizeof(uint32_t), cudaMemcpyDeviceToHost),
                       "cudaMemcpy(center bridge next count)");
            cuda_check(cudaMemcpy(&overflow, d_overflow, sizeof(uint32_t), cudaMemcpyDeviceToHost),
                       "cudaMemcpy(center bridge overflow)");
            if (overflow != 0) {
                throw std::runtime_error("CUDA center bridge frontier exceeded allocated capacity");
            }

            stats.visited += next_size;
            stats.max_depth_completed = depth + 1;
            const auto now = std::chrono::steady_clock::now();
            const auto elapsed_ms = std::chrono::duration_cast<std::chrono::milliseconds>(now - start).count();
            CenterBridgeLayerStats layer;
            layer.depth = depth + 1;
            layer.expanded_frontier = frontier_size;
            layer.new_states = next_size;
            layer.visited = stats.visited;
            layer.elapsed_ms = static_cast<uint64_t>(elapsed_ms);
            stats.layers.push_back(layer);
            if (progress) progress(layer);

            std::swap(d_frontier, d_next_frontier);
            frontier_size = next_size;
            if (stats.visited == kCenterBridgePdbStates) break;
        }

        cuda_check(cudaMemcpy(pdb.bytes_view().data(), d_dist, static_cast<size_t>(kCenterBridgePdbStates),
                              cudaMemcpyDeviceToHost),
                   "cudaMemcpy(center bridge table to host)");

        cudaFree(d_mask_rank_dst);
        cudaFree(d_full_rank_dst);
        cudaFree(d_overflow);
        cudaFree(d_next_count);
        cudaFree(d_next_frontier);
        cudaFree(d_frontier);
        cudaFree(d_dist);
    } catch (...) {
        cudaFree(d_mask_rank_dst);
        cudaFree(d_full_rank_dst);
        cudaFree(d_overflow);
        cudaFree(d_next_count);
        cudaFree(d_next_frontier);
        cudaFree(d_frontier);
        cudaFree(d_dist);
        throw;
    }

    return stats;
}

} // namespace fto
