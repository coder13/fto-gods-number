#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <vector>

#include "fto/move.h"
#include "fto/pdb.h"
#include "fto/state.h"

namespace fto {

struct HeuristicSet {
    const EdgePdb* edge_pdb = nullptr;
    bool vertex_pdb = true;
    bool center_pdb = true;
};

struct IdaOptions {
    bool move_ordering = true;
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

int vertex_pdb_distance(const FtoState& state);
int vertex_pdb_diameter();
int center_pdb_distance(const FtoState& state);
std::array<int, 2> center_orbit_pdb_diameters();
int admissible_heuristic(const FtoState& state, const HeuristicSet& heuristics);
IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics);
IdaProof ida_search(
    const FtoState& start,
    int max_depth,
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
