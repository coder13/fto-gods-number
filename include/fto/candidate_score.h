#pragma once

#include <array>
#include <cstdint>
#include <condition_variable>
#include <exception>
#include <future>
#include <memory>
#include <mutex>
#include <thread>
#include <vector>

#include "fto/center_bridge.h"
#include "fto/pdb.h"

namespace fto {

constexpr int kCandidateGpuIdaMaxPrefixMoves = 32;
constexpr int kCandidateGpuIdaMaxSuffixDepth = 12;

struct CandidateGpuScores {
    std::vector<int> edge_h;
    std::vector<int> center_bridge_h;
    std::vector<int> center_bridge_pressure;
    std::vector<uint8_t> center_bridge_distances_flat;
};

struct CandidateGpuEdgeMutationScores {
    std::vector<uint64_t> edge_rank;
    std::vector<int> edge_h;
};

struct CandidateGpuBridgeMutationScores {
    std::vector<uint32_t> center_bridge_ranks_flat;
    std::vector<int> center_bridge_h;
    std::vector<int> center_bridge_pressure;
    std::vector<uint8_t> center_bridge_distances_flat;
};

struct CandidateGpuRankMutationScores {
    CandidateGpuEdgeMutationScores edge;
    CandidateGpuBridgeMutationScores bridge;
    bool has_bridge = false;
    uint64_t worker_elapsed_ms = 0;
};

struct CandidateGpuIdaInput {
    FtoState state;
    std::array<uint8_t, kCandidateGpuIdaMaxPrefixMoves> prefix_moves{};
    uint8_t prefix_length = 0;
    Move last_move = Move::R;
    bool has_last_move = false;
    bool commutation_pruning = true;
};

struct CandidateGpuIdaResult {
    bool found = false;
    bool complete = true;
    uint64_t nodes = 0;
    uint64_t elapsed_ms = 0;
    int found_input = -1;
    std::vector<Move> solution;
};

class CandidateGpuScorer {
public:
    CandidateGpuScorer(
        const EdgePdb* edge_pdb,
        const std::vector<const CenterBridgePdb*>& center_bridge_pdbs);
    ~CandidateGpuScorer();

    CandidateGpuScorer(const CandidateGpuScorer&) = delete;
    CandidateGpuScorer& operator=(const CandidateGpuScorer&) = delete;

    bool available() const;
    size_t center_bridge_count() const;

    CandidateGpuScores score(
        const std::vector<uint64_t>& edge_ranks,
        const std::vector<uint32_t>& center_bridge_ranks_flat) const;

    CandidateGpuEdgeMutationScores score_edge_mutations(
        const std::vector<uint64_t>& base_edge_ranks,
        const std::vector<uint8_t>& moves) const;

    CandidateGpuBridgeMutationScores score_bridge_mutations(
        const std::vector<uint32_t>& base_center_bridge_ranks_flat,
        const std::vector<uint8_t>& moves) const;

    CandidateGpuRankMutationScores score_rank_mutations(
        const std::vector<uint64_t>& base_edge_ranks,
        const std::vector<uint32_t>& base_center_bridge_ranks_flat,
        const std::vector<uint8_t>& moves) const;

    std::future<CandidateGpuRankMutationScores> score_rank_mutations_async(
        std::vector<uint64_t> base_edge_ranks,
        std::vector<uint32_t> base_center_bridge_ranks_flat,
        std::vector<uint8_t> moves) const;

    CandidateGpuIdaResult search_ida_suffixes(
        const std::vector<CandidateGpuIdaInput>& inputs,
        int remaining_depth) const;

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

class CandidateGpuRankMutationWorker {
public:
    explicit CandidateGpuRankMutationWorker(const CandidateGpuScorer& scorer);
    ~CandidateGpuRankMutationWorker();

    CandidateGpuRankMutationWorker(const CandidateGpuRankMutationWorker&) = delete;
    CandidateGpuRankMutationWorker& operator=(const CandidateGpuRankMutationWorker&) = delete;

    void submit(
        std::vector<uint64_t> base_edge_ranks,
        std::vector<uint32_t> base_center_bridge_ranks_flat,
        std::vector<uint8_t> moves);

    CandidateGpuRankMutationScores get();

private:
    void run();

    const CandidateGpuScorer* scorer_ = nullptr;
    std::thread worker_;
    std::mutex mutex_;
    std::condition_variable cv_;
    bool stop_ = false;
    bool job_ready_ = false;
    bool result_ready_ = false;
    std::vector<uint64_t> base_edge_ranks_;
    std::vector<uint32_t> base_center_bridge_ranks_flat_;
    std::vector<uint8_t> moves_;
    CandidateGpuRankMutationScores result_;
    std::exception_ptr exception_;
};

} // namespace fto
