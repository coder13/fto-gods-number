#include "fto/pdb.h"

#include <cuda_runtime.h>

#include <algorithm>
#include <cstdint>
#include <stdexcept>
#include <string>

#include "fto/rank.h"

namespace fto {

namespace {

constexpr int kThreads = 256;

__constant__ uint8_t c_edge_dst[kNumMoves][kNumEdges];

__device__ __forceinline__ uint32_t d_fact(int n) {
    constexpr uint32_t fact[13] = {
        1u, 1u, 2u, 6u, 24u, 120u, 720u, 5040u, 40320u,
        362880u, 3628800u, 39916800u, 479001600u,
    };
    return fact[n];
}

__device__ __forceinline__ uint32_t d_count_suffix_with_parity(int suffix_len, int parity) {
    if (suffix_len <= 1) return parity == 0 ? 1u : 0u;
    return d_fact(suffix_len) / 2u;
}

__device__ void d_unrank_edges_even(uint32_t rank, uint8_t out[kNumEdges]) {
    uint8_t remaining[kNumEdges];
    for (int i = 0; i < kNumEdges; ++i) remaining[i] = static_cast<uint8_t>(i);
    int remaining_count = kNumEdges;
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        const int suffix_len = kNumEdges - pos - 1;
        for (int idx = 0; idx < remaining_count; ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            const uint32_t count = d_count_suffix_with_parity(suffix_len, needed_suffix_parity);
            if (rank >= count) {
                rank -= count;
                continue;
            }
            out[pos] = remaining[idx];
            prefix_parity ^= (idx & 1);
            for (int j = idx; j + 1 < remaining_count; ++j) remaining[j] = remaining[j + 1];
            --remaining_count;
            break;
        }
    }
}

__device__ uint32_t d_rank_edges_even(const uint8_t edges[kNumEdges]) {
    uint8_t remaining[kNumEdges];
    for (int i = 0; i < kNumEdges; ++i) remaining[i] = static_cast<uint8_t>(i);
    int remaining_count = kNumEdges;
    uint32_t rank = 0;
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        int actual_idx = -1;
        for (int i = 0; i < remaining_count; ++i) {
            if (remaining[i] == edges[pos]) {
                actual_idx = i;
                break;
            }
        }

        const int suffix_len = kNumEdges - pos - 1;
        for (int idx = 0; idx < actual_idx; ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            rank += d_count_suffix_with_parity(suffix_len, needed_suffix_parity);
        }

        prefix_parity ^= (actual_idx & 1);
        for (int j = actual_idx; j + 1 < remaining_count; ++j) remaining[j] = remaining[j + 1];
        --remaining_count;
    }

    return rank;
}

__device__ bool atomic_set_byte_if_unset(uint8_t* data, uint32_t idx, uint8_t value) {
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

__global__ void expand_edge_frontier_kernel(
    const uint32_t* frontier,
    uint32_t frontier_size,
    uint8_t* dist,
    uint8_t next_distance,
    uint32_t* next_frontier,
    uint32_t frontier_capacity,
    uint32_t* next_count,
    uint32_t* overflow) {

    const uint32_t tid = blockIdx.x * blockDim.x + threadIdx.x;
    if (tid >= frontier_size) return;

    uint8_t edge_perm[kNumEdges];
    d_unrank_edges_even(frontier[tid], edge_perm);

    for (int mi = 0; mi < kNumMoves; ++mi) {
        uint8_t child[kNumEdges];
        for (int src = 0; src < kNumEdges; ++src) {
            child[c_edge_dst[mi][src]] = edge_perm[src];
        }
        const uint32_t child_rank = d_rank_edges_even(child);
        if (atomic_set_byte_if_unset(dist, child_rank, next_distance)) {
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

uint32_t frontier_capacity_for_depth(int max_depth) {
    if (max_depth < 0 || max_depth > 6) {
        return static_cast<uint32_t>(kEvenEdgeCount);
    }

    uint64_t cap = 1;
    for (int i = 0; i <= max_depth; ++i) {
        cap *= kNumMoves;
        if (cap >= kEvenEdgeCount) return static_cast<uint32_t>(kEvenEdgeCount);
    }
    return static_cast<uint32_t>(std::max<uint64_t>(1024, cap));
}

} // namespace

bool cuda_runtime_available() {
    int count = 0;
    const cudaError_t err = cudaGetDeviceCount(&count);
    return err == cudaSuccess && count > 0;
}

EdgePdbStats edge_pdb_generate_cuda(EdgePdb& pdb, int max_depth) {
    if (pdb.format() != PdbFormat::Byte) {
        throw std::runtime_error("CUDA edge PDB generation currently requires byte format");
    }

    int device_count = 0;
    cuda_check(cudaGetDeviceCount(&device_count), "cudaGetDeviceCount");
    if (device_count <= 0) {
        throw std::runtime_error("no CUDA device available");
    }

    uint8_t edge_dst[kNumMoves][kNumEdges]{};
    const MoveTables& tables = move_tables();
    for (int mi = 0; mi < kNumMoves; ++mi) {
        for (int e = 0; e < kNumEdges; ++e) {
            edge_dst[mi][e] = tables.edge_dst[mi][e];
        }
    }
    cuda_check(cudaMemcpyToSymbol(c_edge_dst, edge_dst, sizeof(edge_dst)),
               "cudaMemcpyToSymbol(edge moves)");

    pdb.fill_unset();
    EdgePdbStats stats;
    stats.used_gpu = true;

    const uint32_t frontier_capacity = frontier_capacity_for_depth(max_depth);
    uint8_t* d_dist = nullptr;
    uint32_t* d_frontier = nullptr;
    uint32_t* d_next_frontier = nullptr;
    uint32_t* d_next_count = nullptr;
    uint32_t* d_overflow = nullptr;

    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_dist), static_cast<size_t>(kEvenEdgeCount)),
               "cudaMalloc(dist)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_frontier),
                          static_cast<size_t>(frontier_capacity) * sizeof(uint32_t)),
               "cudaMalloc(frontier)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_next_frontier),
                          static_cast<size_t>(frontier_capacity) * sizeof(uint32_t)),
               "cudaMalloc(next frontier)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_next_count), sizeof(uint32_t)),
               "cudaMalloc(next count)");
    cuda_check(cudaMalloc(reinterpret_cast<void**>(&d_overflow), sizeof(uint32_t)),
               "cudaMalloc(overflow)");

    try {
        cuda_check(cudaMemset(d_dist, 0xFF, static_cast<size_t>(kEvenEdgeCount)),
                   "cudaMemset(dist)");

        const uint32_t solved_rank = static_cast<uint32_t>(
            rank_edges_even_12(FtoState::solved().edge_perm));
        const uint8_t zero_distance = 0;
        cuda_check(cudaMemcpy(d_dist + solved_rank, &zero_distance, sizeof(uint8_t),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(solved distance)");
        cuda_check(cudaMemcpy(d_frontier, &solved_rank, sizeof(uint32_t), cudaMemcpyHostToDevice),
                   "cudaMemcpy(initial frontier)");

        uint32_t frontier_size = 1;
        stats.visited = 1;

        for (int depth = 0; frontier_size > 0; ++depth) {
            if (max_depth >= 0 && depth >= max_depth) {
                stats.max_depth_completed = depth;
                break;
            }

            const uint8_t next_distance = static_cast<uint8_t>(depth + 1);
            const uint32_t zero = 0;
            cuda_check(cudaMemcpy(d_next_count, &zero, sizeof(uint32_t), cudaMemcpyHostToDevice),
                       "cudaMemcpy(reset next count)");
            cuda_check(cudaMemcpy(d_overflow, &zero, sizeof(uint32_t), cudaMemcpyHostToDevice),
                       "cudaMemcpy(reset overflow)");

            const uint32_t blocks = (frontier_size + kThreads - 1) / kThreads;
            expand_edge_frontier_kernel<<<blocks, kThreads>>>(
                d_frontier,
                frontier_size,
                d_dist,
                next_distance,
                d_next_frontier,
                frontier_capacity,
                d_next_count,
                d_overflow);
            cuda_check(cudaGetLastError(), "expand_edge_frontier_kernel launch");
            cuda_check(cudaDeviceSynchronize(), "expand_edge_frontier_kernel sync");

            uint32_t next_size = 0;
            uint32_t overflow = 0;
            cuda_check(cudaMemcpy(&next_size, d_next_count, sizeof(uint32_t), cudaMemcpyDeviceToHost),
                       "cudaMemcpy(next count)");
            cuda_check(cudaMemcpy(&overflow, d_overflow, sizeof(uint32_t), cudaMemcpyDeviceToHost),
                       "cudaMemcpy(overflow)");
            if (overflow != 0) {
                throw std::runtime_error("CUDA edge frontier exceeded allocated capacity");
            }

            stats.visited += next_size;
            stats.max_depth_completed = depth + 1;
            std::swap(d_frontier, d_next_frontier);
            frontier_size = next_size;
            if (stats.visited == kEvenEdgeCount) break;
        }

        auto& bytes = pdb.bytes_view();
        cuda_check(cudaMemcpy(bytes.data(), d_dist, bytes.size(), cudaMemcpyDeviceToHost),
                   "cudaMemcpy(PDB table to host)");

        cudaFree(d_overflow);
        cudaFree(d_next_count);
        cudaFree(d_next_frontier);
        cudaFree(d_frontier);
        cudaFree(d_dist);
    } catch (...) {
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
