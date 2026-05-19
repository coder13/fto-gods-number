#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <vector>

#include "fto/center_bridge.h"
#include "fto/move.h"
#include "fto/pdb.h"
#include "fto/state.h"

namespace fto {

constexpr int kCenterPairProjectionCount = 16;
constexpr int kCenterPairProjectionStates = kCenterMask3Count * kCenterMask3Count;

struct HeuristicSet {
    const EdgePdb* edge_pdb = nullptr;
    bool vertex_pdb = true;
    bool center_pdb = true;
    bool center_pair_pdb = true;
    const CenterBridgePdb* center_bridge_pdb = nullptr;
    std::vector<const CenterBridgePdb*> center_bridge_pdbs;
};

struct IdaOptions {
    bool move_ordering = true;
    bool commutation_pruning = true;
};

struct IdaResult {
    std::vector<Move> solution;
    uint64_t nodes = 0;
    int depth = 0;
};

struct IdaProof {
    std::vector<Move> solution;
    std::vector<uint64_t> nodes_by_depth;
    uint64_t nodes = 0;
    int depth = -1;
    int max_depth_searched = 0;
    bool found = false;
};

struct IdaSearchPrefix {
    FtoState state;
    std::vector<Move> moves;
    Move last_move = Move::R;
    bool has_last_move = false;
};

struct ProjectionPdbSummary {
    uint64_t entries = 0;
    uint64_t set_entries = 0;
    uint64_t unset_entries = 0;
    uint8_t max_distance = 0;
    std::array<uint64_t, 256> distance_counts{};
};

int vertex_pdb_distance(const FtoState& state);
int vertex_pdb_diameter();
std::array<int, 2> center_orbit_pdb_distances(const FtoState& state);
int center_pdb_distance_bounded(const FtoState& state, int cutoff);
int center_pdb_distance(const FtoState& state);
std::array<int, 2> center_orbit_pdb_diameters();
std::array<ProjectionPdbSummary, 2> center_orbit_pdb_summaries();
int center_pair_pdb_distance_bounded(const FtoState& state, int cutoff);
int center_pair_pdb_distance(const FtoState& state);
std::array<int, 16> center_pair_pdb_diameters();
std::array<ProjectionPdbSummary, 16> center_pair_pdb_summaries();
const std::vector<uint8_t>& vertex_pdb_distance_table();
const std::array<std::vector<uint8_t>, 2>& center_orbit_pdb_distance_tables();
const std::array<std::vector<uint8_t>, kCenterPairProjectionCount>& center_pair_pdb_distance_tables();
std::array<uint32_t, kCenterPairProjectionCount> rank_center_pair_projections(const FtoState& state);
int center_bridge_heuristic_distance(const FtoState& state, const CenterBridgePdb& pdb);
int admissible_heuristic(const FtoState& state, const HeuristicSet& heuristics);
int admissible_heuristic_bounded(
    const FtoState& state,
    const HeuristicSet& heuristics,
    int cutoff);
IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics);
IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options);
IdaProof ida_search_depth_range(
    const FtoState& start,
    int min_depth,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options);
IdaProof ida_search_prefixes_at_depth(
    const std::vector<IdaSearchPrefix>& prefixes,
    int total_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options);
std::optional<IdaResult> ida_solve_optimal(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics);
std::optional<IdaResult> ida_solve_optimal(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options);

} // namespace fto
