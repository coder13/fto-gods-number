#include "fto/pdb.h"

#include <cuda_runtime.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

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

int cuda_device_attribute_or_zero(cudaDeviceAttr attr, int device) {
    int value = 0;
    const cudaError_t err = cudaDeviceGetAttribute(&value, attr, device);
    return err == cudaSuccess ? value : 0;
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

int effective_stop_depth(const EdgePdbGenerationOptions& options) {
    if (options.stop_after_depth < 0) return options.max_depth;
    if (options.max_depth < 0) return options.stop_after_depth;
    return std::min(options.max_depth, options.stop_after_depth);
}

void validate_cuda_generation_options(const EdgePdb& pdb, const EdgePdbGenerationOptions& options) {
    if (pdb.format() != PdbFormat::Byte) {
        throw std::runtime_error("CUDA edge PDB generation currently requires byte format");
    }
    if (options.stop_after_depth >= 0 && options.max_depth >= 0 &&
        options.stop_after_depth > options.max_depth) {
        throw std::runtime_error("--stop-after-depth cannot be greater than --max-depth");
    }
    if (options.resume && options.checkpoint_dir.empty()) {
        throw std::runtime_error("--resume requires --checkpoint-dir");
    }
    if (options.checkpoint_every_layer && options.checkpoint_dir.empty()) {
        throw std::runtime_error("--checkpoint-every-layer requires --checkpoint-dir");
    }
    if (options.checkpoint_from_depth < 0) {
        throw std::runtime_error("--checkpoint-from-depth must be nonnegative");
    }
}

} // namespace

bool cuda_runtime_available() {
    int count = 0;
    const cudaError_t err = cudaGetDeviceCount(&count);
    return err == cudaSuccess && count > 0;
}

std::vector<CudaDeviceInfo> cuda_device_infos() {
    int count = 0;
    const cudaError_t err = cudaGetDeviceCount(&count);
    if (err != cudaSuccess || count <= 0) {
        return {};
    }

    std::vector<CudaDeviceInfo> infos;
    infos.reserve(static_cast<size_t>(count));
    for (int device = 0; device < count; ++device) {
        cudaDeviceProp prop{};
        const cudaError_t prop_err = cudaGetDeviceProperties(&prop, device);
        if (prop_err != cudaSuccess) continue;

        CudaDeviceInfo info;
        info.device_id = device;
        info.name = prop.name;
        info.compute_capability_major = prop.major;
        info.compute_capability_minor = prop.minor;
        info.total_global_mem = static_cast<uint64_t>(prop.totalGlobalMem);
        info.multiprocessor_count = prop.multiProcessorCount;
        info.warp_size = prop.warpSize;
        info.max_threads_per_block = prop.maxThreadsPerBlock;
        info.clock_rate_khz = cuda_device_attribute_or_zero(cudaDevAttrClockRate, device);
        info.memory_clock_rate_khz = cuda_device_attribute_or_zero(cudaDevAttrMemoryClockRate, device);
        info.memory_bus_width_bits = prop.memoryBusWidth;
        infos.push_back(info);
    }
    return infos;
}

std::string cuda_device_summary(const CudaDeviceInfo& info) {
    std::ostringstream out;
    out << "device=" << info.device_id
        << " name=\"" << info.name << "\""
        << " cc=" << info.compute_capability_major << "." << info.compute_capability_minor
        << " global_mem_bytes=" << info.total_global_mem
        << " sms=" << info.multiprocessor_count
        << " warp_size=" << info.warp_size
        << " max_threads_per_block=" << info.max_threads_per_block
        << " clock_khz=" << info.clock_rate_khz
        << " memory_clock_khz=" << info.memory_clock_rate_khz
        << " memory_bus_width_bits=" << info.memory_bus_width_bits;
    return out.str();
}

EdgePdbStats edge_pdb_generate_cuda(
    EdgePdb& pdb,
    int max_depth,
    const EdgePdbProgressCallback& progress) {
    EdgePdbGenerationOptions options;
    options.max_depth = max_depth;
    return edge_pdb_generate_cuda(pdb, options, progress);
}

EdgePdbStats edge_pdb_generate_cuda(
    EdgePdb& pdb,
    const EdgePdbGenerationOptions& options,
    const EdgePdbProgressCallback& progress) {
    validate_cuda_generation_options(pdb, options);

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

    EdgePdbStats stats;
    stats.used_gpu = true;
    const auto start = std::chrono::steady_clock::now();

    std::vector<uint32_t> host_frontier;
    int start_depth = 0;
    if (options.resume) {
        const EdgePdbCheckpoint checkpoint = edge_pdb_load_checkpoint(pdb, options.checkpoint_dir);
        host_frontier = checkpoint.frontier;
        stats.visited = checkpoint.visited;
        stats.max_depth_completed = checkpoint.completed_depth;
        stats.layers = checkpoint.layers;
        start_depth = checkpoint.completed_depth;
    } else {
        pdb.fill_unset();
        const uint32_t solved_rank = static_cast<uint32_t>(
            rank_edges_even_12(FtoState::solved().edge_perm));
        pdb.set(solved_rank, 0);
        host_frontier.push_back(solved_rank);
        stats.visited = 1;
    }

    const uint32_t base_capacity = frontier_capacity_for_depth(options.max_depth);
    const uint32_t frontier_capacity = static_cast<uint32_t>(
        std::max<uint64_t>(base_capacity, std::max<uint64_t>(1024, host_frontier.size())));
    const int stop_depth = effective_stop_depth(options);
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
        cuda_check(cudaMemcpy(d_dist, pdb.bytes_view().data(), static_cast<size_t>(kEvenEdgeCount),
                              cudaMemcpyHostToDevice),
                   "cudaMemcpy(initial PDB table)");
        if (!host_frontier.empty()) {
            cuda_check(cudaMemcpy(d_frontier, host_frontier.data(),
                                  host_frontier.size() * sizeof(uint32_t),
                                  cudaMemcpyHostToDevice),
                       "cudaMemcpy(initial frontier)");
        }

        uint32_t frontier_size = static_cast<uint32_t>(host_frontier.size());

        for (int depth = start_depth; frontier_size > 0; ++depth) {
            if (stop_depth >= 0 && depth >= stop_depth) {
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
            const auto now = std::chrono::steady_clock::now();
            const auto elapsed_ms = std::chrono::duration_cast<std::chrono::milliseconds>(now - start).count();
            EdgePdbLayerStats layer{
                depth + 1,
                frontier_size,
                next_size,
                stats.visited,
                static_cast<uint64_t>(elapsed_ms),
            };
            stats.layers.push_back(layer);
            if (progress) progress(layer);
            std::swap(d_frontier, d_next_frontier);
            frontier_size = next_size;
            if (options.checkpoint_every_layer &&
                stats.max_depth_completed >= options.checkpoint_from_depth) {
                auto& bytes = pdb.bytes_view();
                cuda_check(cudaMemcpy(bytes.data(), d_dist, bytes.size(), cudaMemcpyDeviceToHost),
                           "cudaMemcpy(PDB table checkpoint)");
                host_frontier.resize(frontier_size);
                if (frontier_size > 0) {
                    cuda_check(cudaMemcpy(host_frontier.data(), d_frontier,
                                          static_cast<size_t>(frontier_size) * sizeof(uint32_t),
                                          cudaMemcpyDeviceToHost),
                               "cudaMemcpy(frontier checkpoint)");
                }
                edge_pdb_save_checkpoint(pdb, host_frontier, stats, options);
            }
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
