#include "fto/candidate_score.h"

#include <future>
#include <stdexcept>

namespace fto {

namespace {

std::runtime_error cuda_disabled_error() {
    return std::runtime_error("this build was compiled without CUDA support");
}

} // namespace

bool cuda_runtime_available() {
    return false;
}

std::vector<CudaDeviceInfo> cuda_device_infos() {
    return {};
}

std::string cuda_device_summary(const CudaDeviceInfo&) {
    return "CUDA support is not compiled into this build";
}

EdgePdbStats edge_pdb_generate_cuda(
    EdgePdb&,
    int,
    const EdgePdbProgressCallback&) {
    throw cuda_disabled_error();
}

EdgePdbStats edge_pdb_generate_cuda(
    EdgePdb&,
    const EdgePdbGenerationOptions&,
    const EdgePdbProgressCallback&) {
    throw cuda_disabled_error();
}

CenterBridgeStats center_bridge_pdb_generate_cuda(
    CenterBridgePdb&,
    int,
    const CenterBridgeProgressCallback&) {
    throw cuda_disabled_error();
}

struct CandidateGpuScorer::Impl {};

CandidateGpuScorer::CandidateGpuScorer(
    const EdgePdb*,
    const std::vector<const CenterBridgePdb*>&,
    CandidateGpuProjectionConfig) {}

CandidateGpuScorer::~CandidateGpuScorer() = default;

bool CandidateGpuScorer::available() const {
    return false;
}

size_t CandidateGpuScorer::center_bridge_count() const {
    return 0;
}

CandidateGpuScores CandidateGpuScorer::score(
    const std::vector<uint64_t>&,
    const std::vector<uint32_t>&) const {
    throw cuda_disabled_error();
}

CandidateGpuEdgeMutationScores CandidateGpuScorer::score_edge_mutations(
    const std::vector<uint64_t>&,
    const std::vector<uint8_t>&) const {
    throw cuda_disabled_error();
}

CandidateGpuBridgeMutationScores CandidateGpuScorer::score_bridge_mutations(
    const std::vector<uint32_t>&,
    const std::vector<uint8_t>&) const {
    throw cuda_disabled_error();
}

CandidateGpuRankMutationScores CandidateGpuScorer::score_rank_mutations(
    const std::vector<uint64_t>&,
    const std::vector<uint32_t>&,
    const std::vector<uint8_t>&) const {
    throw cuda_disabled_error();
}

std::future<CandidateGpuRankMutationScores> CandidateGpuScorer::score_rank_mutations_async(
    std::vector<uint64_t>,
    std::vector<uint32_t>,
    std::vector<uint8_t>) const {
    return std::async(std::launch::deferred, []() -> CandidateGpuRankMutationScores {
        throw cuda_disabled_error();
    });
}

CandidateGpuIdaResult CandidateGpuScorer::search_ida_suffixes(
    const std::vector<CandidateGpuIdaInput>&,
    int) const {
    throw cuda_disabled_error();
}

CandidateGpuRankMutationWorker::CandidateGpuRankMutationWorker(const CandidateGpuScorer& scorer)
    : scorer_(&scorer) {}

CandidateGpuRankMutationWorker::~CandidateGpuRankMutationWorker() = default;

void CandidateGpuRankMutationWorker::submit(
    std::vector<uint64_t>,
    std::vector<uint32_t>,
    std::vector<uint8_t>) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (result_ready_) {
        throw std::runtime_error("candidate GPU rank mutation worker already has an outstanding job");
    }
    result_ = CandidateGpuRankMutationScores{};
    exception_ = std::make_exception_ptr(cuda_disabled_error());
    result_ready_ = true;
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

void CandidateGpuRankMutationWorker::run() {}

} // namespace fto
