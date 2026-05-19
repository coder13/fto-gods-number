#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

#include "fto/rank.h"
#include "fto/state.h"

namespace fto {

constexpr uint64_t kCenterBridgePdbStates =
    static_cast<uint64_t>(kRegularCenterOrbitCount) * kCenterMask3Count;

struct CenterBridgeSpec {
    int full_orbit = 0;
    int mask_orbit = 1;
    int mask_color = 0;
};

struct CenterBridgeLayerStats {
    int depth = 0;
    uint64_t expanded_frontier = 0;
    uint64_t new_states = 0;
    uint64_t visited = 0;
    uint64_t elapsed_ms = 0;
};

struct CenterBridgeStats {
    uint64_t visited = 0;
    int max_depth_completed = 0;
    bool used_gpu = false;
    std::vector<CenterBridgeLayerStats> layers;
};

struct CenterBridgeValidation {
    uint64_t set_entries = 0;
    uint64_t checked_edges = 0;
    bool ok = true;
    std::string message;
};

struct CenterBridgeMetadata {
    std::string table_path;
    std::string command;
    CenterBridgeSpec spec;
    uint64_t entries = 0;
    uint64_t visited = 0;
    uint64_t bytes = 0;
    int max_depth_completed = 0;
    bool used_gpu = false;
    std::vector<CenterBridgeLayerStats> layers;
    uint64_t checksum64 = 0;
    bool validation_run = false;
    CenterBridgeValidation validation;
};

using CenterBridgeProgressCallback = std::function<void(const CenterBridgeLayerStats&)>;

class CenterBridgePdb {
public:
    explicit CenterBridgePdb(CenterBridgeSpec spec = {});

    const CenterBridgeSpec& spec() const { return spec_; }
    uint8_t get(uint64_t rank) const;
    bool is_set(uint64_t rank) const;
    void set(uint64_t rank, uint8_t distance);
    void fill_unset();
    size_t bytes() const { return table_.size(); }

    const std::vector<uint8_t>& bytes_view() const { return table_; }
    std::vector<uint8_t>& bytes_view() { return table_; }

private:
    CenterBridgeSpec spec_;
    std::vector<uint8_t> table_;
};

bool center_bridge_spec_valid(const CenterBridgeSpec& spec);
uint64_t rank_center_bridge_projection(const FtoState& state, const CenterBridgeSpec& spec);
int center_bridge_pdb_distance(const FtoState& state, const CenterBridgePdb& pdb);
uint64_t center_bridge_moved_rank(const CenterBridgeSpec& spec, uint64_t rank, Move move);
std::vector<Move> shortest_center_bridge_scramble_from_pdb(const CenterBridgePdb& pdb, uint64_t rank);
CenterBridgeStats center_bridge_pdb_generate(
    CenterBridgePdb& pdb,
    int max_depth = -1,
    const CenterBridgeProgressCallback& progress = {});
CenterBridgeStats center_bridge_pdb_generate_cuda(
    CenterBridgePdb& pdb,
    int max_depth = -1,
    const CenterBridgeProgressCallback& progress = {});
CenterBridgeValidation center_bridge_pdb_validate(const CenterBridgePdb& pdb, int generated_depth = -1);
uint64_t center_bridge_pdb_checksum64(const CenterBridgePdb& pdb);
std::string center_bridge_pdb_checksum64_hex(uint64_t checksum);
std::string center_bridge_pdb_default_metadata_path(const std::string& pdb_path);
CenterBridgeMetadata center_bridge_pdb_make_metadata(
    const CenterBridgePdb& pdb,
    const std::string& table_path,
    const CenterBridgeStats& stats,
    const CenterBridgeValidation* validation = nullptr,
    const std::string& command = "");
std::string center_bridge_pdb_metadata_text(const CenterBridgeMetadata& metadata);
void center_bridge_pdb_save_metadata(const CenterBridgeMetadata& metadata, const std::string& path);
void center_bridge_pdb_save(const CenterBridgePdb& pdb, const std::string& path);
CenterBridgePdb center_bridge_pdb_load(const std::string& path, CenterBridgeSpec spec);
CenterBridgePdb center_bridge_pdb_load_auto(const std::string& path);

} // namespace fto
