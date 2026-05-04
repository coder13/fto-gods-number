#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "fto/state.h"

namespace fto {

enum class PdbFormat {
    Nibble4,
    Byte
};

struct CudaDeviceInfo {
    int device_id = -1;
    std::string name;
    int compute_capability_major = 0;
    int compute_capability_minor = 0;
    uint64_t total_global_mem = 0;
    int multiprocessor_count = 0;
    int warp_size = 0;
    int max_threads_per_block = 0;
    int clock_rate_khz = 0;
    int memory_clock_rate_khz = 0;
    int memory_bus_width_bits = 0;
};

struct EdgePdbStats {
    uint64_t visited = 0;
    int max_depth_completed = 0;
    bool used_gpu = false;
};

struct EdgePdbValidation {
    uint64_t set_entries = 0;
    uint64_t checked_edges = 0;
    bool ok = true;
    std::string message;
};

struct EdgePdbMetadata {
    std::string table_path;
    PdbFormat format = PdbFormat::Nibble4;
    uint64_t entries = 0;
    uint64_t visited = 0;
    size_t bytes = 0;
    int max_depth_completed = 0;
    bool used_gpu = false;
    bool cuda_device_recorded = false;
    CudaDeviceInfo cuda_device;
    uint64_t checksum64 = 0;
    bool validation_run = false;
    EdgePdbValidation validation;
};

class EdgePdb {
public:
    explicit EdgePdb(PdbFormat format = PdbFormat::Nibble4);

    PdbFormat format() const { return format_; }
    uint8_t get(uint64_t rank) const;
    bool is_set(uint64_t rank) const;
    void set(uint64_t rank, uint8_t distance);
    void fill_unset();
    size_t bytes() const { return table_.size(); }

    const std::vector<uint8_t>& bytes_view() const { return table_; }
    std::vector<uint8_t>& bytes_view() { return table_; }

private:
    PdbFormat format_;
    std::vector<uint8_t> table_;
};

EdgePdbStats edge_pdb_generate(EdgePdb& pdb, int max_depth = -1);
EdgePdbStats edge_pdb_generate_cuda(EdgePdb& pdb, int max_depth = -1);
EdgePdbValidation edge_pdb_validate(const EdgePdb& pdb, int generated_depth = -1);
std::string pdb_format_name(PdbFormat format);
uint64_t edge_pdb_checksum64(const EdgePdb& pdb);
std::string edge_pdb_checksum64_hex(uint64_t checksum);
std::string edge_pdb_default_metadata_path(const std::string& pdb_path);
EdgePdbMetadata edge_pdb_make_metadata(
    const EdgePdb& pdb,
    const std::string& table_path,
    const EdgePdbStats& stats,
    const EdgePdbValidation* validation = nullptr);
std::string edge_pdb_metadata_text(const EdgePdbMetadata& metadata);
void edge_pdb_save_metadata(const EdgePdbMetadata& metadata, const std::string& path);
void edge_pdb_save(const EdgePdb& pdb, const std::string& path);
EdgePdb edge_pdb_load(const std::string& path, PdbFormat format = PdbFormat::Nibble4);
EdgePdb edge_pdb_load_auto(const std::string& path);
bool cuda_runtime_available();
std::vector<CudaDeviceInfo> cuda_device_infos();
std::string cuda_device_summary(const CudaDeviceInfo& info);

} // namespace fto
