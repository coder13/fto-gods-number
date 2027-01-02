#include "fto/ida.h"

#include <algorithm>
#include <limits>
#include <queue>
#include <stdexcept>

#include "fto/rank.h"

namespace fto {

namespace {

struct SearchCtx {
    HeuristicSet heuristics;
    IdaOptions options;
    std::vector<Move> path;
    uint64_t nodes = 0;
};

struct MoveCandidate {
    Move move = Move::R;
    int heuristic = 0;
    int order = 0;
};

bool should_prune_after(Move move, Move last, bool has_last, const IdaOptions& options) {
    if (!has_last) return false;
    const int face = move_face(move);
    const int last_face = move_face(last);
    if (face == last_face) return true;
    return options.commutation_pruning &&
           move_faces_commute(face, last_face) &&
           face < last_face;
}

struct VertexPdbData {
    std::vector<uint8_t> distance;
    int diameter = 0;
};

struct CenterPdbData {
    std::array<std::vector<uint8_t>, 2> distance;
    std::array<int, 2> diameter{};
};

struct CenterPairPdbData {
    std::array<std::vector<uint8_t>, kCenterPairProjectionCount> distance;
    std::array<int, kCenterPairProjectionCount> diameter{};
    std::array<std::array<uint8_t, 4>, 2> orbit_colors{};
};

const VertexPdbData& vertex_pdb_data() {
    static const VertexPdbData data = [] {
        VertexPdbData out;
        out.distance.assign(vertex_raw_count(), uint8_t{0xFF});

        const uint32_t solved_rank = rank_vertices_raw(FtoState::solved());
        std::queue<uint32_t> queue;
        out.distance[solved_rank] = 0;
        queue.push(solved_rank);

        while (!queue.empty()) {
            const uint32_t rank = queue.front();
            queue.pop();
            FtoState state = unrank_vertices_raw(rank);
            const uint8_t dist = out.distance[rank];
            out.diameter = std::max(out.diameter, static_cast<int>(dist));

            for (int mi = 0; mi < kNumMoves; ++mi) {
                FtoState child = state;
                apply_move(child, static_cast<Move>(mi));
                const uint32_t child_rank = rank_vertices_raw(child);
                if (out.distance[child_rank] == 0xFF) {
                    out.distance[child_rank] = static_cast<uint8_t>(dist + 1);
                    queue.push(child_rank);
                }
            }
        }

        return out;
    }();
    return data;
}

const CenterPdbData& center_pdb_data() {
    static const CenterPdbData data = [] {
        CenterPdbData out;
        const auto& orbits = center_orbits();
        const MoveTables& tables = move_tables();
        const FtoState solved = FtoState::solved();
        const std::array<uint32_t, 2> solved_ranks = rank_regular_centers(solved);

        std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> move_dst{};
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
                    if (local_dst < 0) {
                        throw std::runtime_error("center move leaves orbit");
                    }
                    move_dst[orbit][mi][src] = static_cast<uint8_t>(local_dst);
                }
            }
        }

        for (int orbit = 0; orbit < 2; ++orbit) {
            auto& dist = out.distance[orbit];
            dist.assign(kRegularCenterOrbitCount, uint8_t{0xFF});

            std::queue<uint32_t> queue;
            dist[solved_ranks[orbit]] = 0;
            queue.push(solved_ranks[orbit]);

            while (!queue.empty()) {
                const uint32_t rank = queue.front();
                queue.pop();
                const std::array<uint8_t, 12> state = unrank_regular_centers_orbit(rank);
                const uint8_t depth = dist[rank];
                out.diameter[orbit] = std::max(out.diameter[orbit], static_cast<int>(depth));

                for (int mi = 0; mi < kNumMoves; ++mi) {
                    std::array<uint8_t, 12> child{};
                    for (int src = 0; src < 12; ++src) {
                        child[move_dst[orbit][mi][src]] = state[src];
                    }
                    const uint32_t child_rank = rank_regular_centers_orbit(child);
                    if (dist[child_rank] == 0xFF) {
                        dist[child_rank] = static_cast<uint8_t>(depth + 1);
                        queue.push(child_rank);
                    }
                }
            }
        }

        return out;
    }();
    return data;
}

const CenterPairPdbData& center_pair_pdb_data() {
    static const CenterPairPdbData data = [] {
        CenterPairPdbData out;
        const auto& orbits = center_orbits();
        const MoveTables& tables = move_tables();
        const FtoState solved = FtoState::solved();

        std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> move_dst{};
        for (int orbit = 0; orbit < 2; ++orbit) {
            std::array<uint8_t, 12> solved_colors{};
            for (int local = 0; local < 12; ++local) {
                solved_colors[local] = solved.center_color[orbits[orbit].slots[local]];
            }
            std::sort(solved_colors.begin(), solved_colors.end());
            int color_count = 0;
            for (uint8_t color : solved_colors) {
                if (color_count == 0 || out.orbit_colors[orbit][color_count - 1] != color) {
                    if (color_count >= 4) throw std::runtime_error("center orbit has too many colors");
                    out.orbit_colors[orbit][color_count++] = color;
                }
            }
            if (color_count != 4) throw std::runtime_error("center orbit must have four colors");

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

        auto move_mask = [&](int orbit, int mi, uint16_t mask) {
            uint16_t child = 0;
            for (int src = 0; src < 12; ++src) {
                if ((mask & (uint16_t{1} << src)) != 0) {
                    child |= static_cast<uint16_t>(uint16_t{1} << move_dst[orbit][mi][src]);
                }
            }
            return child;
        };

        for (int color0 = 0; color0 < 4; ++color0) {
            for (int color1 = 0; color1 < 4; ++color1) {
                const int projection = color0 * 4 + color1;
                auto& dist = out.distance[projection];
                dist.assign(kCenterPairProjectionStates, uint8_t{0xFF});

                uint16_t solved_mask0 = 0;
                uint16_t solved_mask1 = 0;
                for (int local = 0; local < 12; ++local) {
                    const uint8_t c0 = solved.center_color[orbits[0].slots[local]];
                    const uint8_t c1 = solved.center_color[orbits[1].slots[local]];
                    if (c0 == out.orbit_colors[0][color0]) {
                        solved_mask0 |= static_cast<uint16_t>(uint16_t{1} << local);
                    }
                    if (c1 == out.orbit_colors[1][color1]) {
                        solved_mask1 |= static_cast<uint16_t>(uint16_t{1} << local);
                    }
                }
                const uint32_t solved_rank =
                    rank_center_mask3(solved_mask0) * kCenterMask3Count +
                    rank_center_mask3(solved_mask1);

                std::queue<uint32_t> queue;
                dist[solved_rank] = 0;
                queue.push(solved_rank);

                while (!queue.empty()) {
                    const uint32_t rank = queue.front();
                    queue.pop();
                    const uint8_t depth = dist[rank];
                    out.diameter[projection] =
                        std::max(out.diameter[projection], static_cast<int>(depth));

                    const uint16_t mask0 = unrank_center_mask3(rank / kCenterMask3Count);
                    const uint16_t mask1 = unrank_center_mask3(rank % kCenterMask3Count);
                    for (int mi = 0; mi < kNumMoves; ++mi) {
                        const uint16_t child0 = move_mask(0, mi, mask0);
                        const uint16_t child1 = move_mask(1, mi, mask1);
                        const uint32_t child_rank =
                            rank_center_mask3(child0) * kCenterMask3Count +
                            rank_center_mask3(child1);
                        if (dist[child_rank] == 0xFF) {
                            dist[child_rank] = static_cast<uint8_t>(depth + 1);
                            queue.push(child_rank);
                        }
                    }
                }
            }
        }

        return out;
    }();
    return data;
}

bool dfs(
    FtoState& state,
    int remaining,
    Move last,
    bool has_last,
    SearchCtx& ctx,
    int known_heuristic = -1) {
    ++ctx.nodes;
    if (state.is_solved()) return true;
    if (remaining == 0) return false;
    const int h = known_heuristic >= 0
        ? known_heuristic
        : admissible_heuristic_bounded(state, ctx.heuristics, remaining);
    if (h > remaining) return false;

    std::array<MoveCandidate, kNumMoves> ordered{};
    int candidate_count = 0;
    for (int i = 0; i < kNumMoves; ++i) {
        Move move = static_cast<Move>(i);
        if (should_prune_after(move, last, has_last, ctx.options)) {
            continue;
        }

        int child_h = 0;
        if (ctx.options.move_ordering) {
            apply_move(state, move);
            child_h = state.is_solved()
                ? 0
                : admissible_heuristic_bounded(state, ctx.heuristics, remaining - 1);
            apply_move(state, invert_move(move));
            if (child_h > remaining - 1) {
                continue;
            }
        }
        ordered[candidate_count++] = MoveCandidate{move, child_h, i};
    }

    if (ctx.options.move_ordering) {
        std::sort(ordered.begin(), ordered.begin() + candidate_count,
                  [](const MoveCandidate& a, const MoveCandidate& b) {
                      if (a.heuristic != b.heuristic) return a.heuristic < b.heuristic;
                      return a.order < b.order;
                  });
    }

    for (int i = 0; i < candidate_count; ++i) {
        const Move move = ordered[i].move;

        apply_move(state, move);
        ctx.path.push_back(move);
        if (dfs(
                state,
                remaining - 1,
                move,
                true,
                ctx,
                ctx.options.move_ordering ? ordered[i].heuristic : -1)) {
            return true;
        }
        ctx.path.pop_back();
        apply_move(state, invert_move(move));
    }
    return false;
}

} // namespace

int vertex_pdb_distance(const FtoState& state) {
    const auto& pdb = vertex_pdb_data();
    const uint32_t rank = rank_vertices_raw(state);
    const uint8_t distance = pdb.distance[rank];
    if (distance == 0xFF) {
        throw std::runtime_error("vertex PDB missing reachable state");
    }
    return static_cast<int>(distance);
}

int vertex_pdb_diameter() {
    return vertex_pdb_data().diameter;
}

std::array<int, 2> center_orbit_pdb_distances(const FtoState& state) {
    const auto& pdb = center_pdb_data();
    const auto ranks = rank_regular_centers(state);
    std::array<int, 2> out{};
    for (int orbit = 0; orbit < 2; ++orbit) {
        const uint8_t distance = pdb.distance[orbit][ranks[orbit]];
        if (distance == 0xFF) {
            throw std::runtime_error("center PDB missing reachable state");
        }
        out[orbit] = static_cast<int>(distance);
    }
    return out;
}

int center_pdb_distance_bounded(const FtoState& state, int cutoff) {
    const auto distances = center_orbit_pdb_distances(state);
    int h = 0;
    for (int distance : distances) {
        h = std::max(h, distance);
        if (h > cutoff) return h;
    }
    return h;
}

int center_pdb_distance(const FtoState& state) {
    return center_pdb_distance_bounded(state, std::numeric_limits<int>::max());
}

std::array<int, 2> center_orbit_pdb_diameters() {
    return center_pdb_data().diameter;
}

namespace {

ProjectionPdbSummary summarize_projection_pdb(const std::vector<uint8_t>& distances) {
    ProjectionPdbSummary summary;
    summary.entries = static_cast<uint64_t>(distances.size());
    for (uint8_t distance : distances) {
        if (distance == 0xFF) {
            ++summary.unset_entries;
            continue;
        }
        ++summary.set_entries;
        ++summary.distance_counts[distance];
        summary.max_distance = std::max(summary.max_distance, distance);
    }
    return summary;
}

} // namespace

std::array<ProjectionPdbSummary, 2> center_orbit_pdb_summaries() {
    const auto& pdb = center_pdb_data();
    std::array<ProjectionPdbSummary, 2> summaries{};
    for (int orbit = 0; orbit < 2; ++orbit) {
        summaries[orbit] = summarize_projection_pdb(pdb.distance[orbit]);
    }
    return summaries;
}

int center_pair_pdb_distance_bounded(const FtoState& state, int cutoff) {
    const auto& pdb = center_pair_pdb_data();
    const auto& orbits = center_orbits();
    int h = 0;

    for (int color0 = 0; color0 < 4; ++color0) {
        for (int color1 = 0; color1 < 4; ++color1) {
            uint16_t mask0 = 0;
            uint16_t mask1 = 0;
            for (int local = 0; local < 12; ++local) {
                if (state.center_color[orbits[0].slots[local]] == pdb.orbit_colors[0][color0]) {
                    mask0 |= static_cast<uint16_t>(uint16_t{1} << local);
                }
                if (state.center_color[orbits[1].slots[local]] == pdb.orbit_colors[1][color1]) {
                    mask1 |= static_cast<uint16_t>(uint16_t{1} << local);
                }
            }
            const uint32_t rank =
                rank_center_mask3(mask0) * kCenterMask3Count +
                rank_center_mask3(mask1);
            const int projection = color0 * 4 + color1;
            const uint8_t distance = pdb.distance[projection][rank];
            if (distance == 0xFF) {
                throw std::runtime_error("center pair PDB missing reachable state");
            }
            h = std::max(h, static_cast<int>(distance));
            if (h > cutoff) return h;
        }
    }

    return h;
}

int center_pair_pdb_distance(const FtoState& state) {
    return center_pair_pdb_distance_bounded(state, std::numeric_limits<int>::max());
}

std::array<int, 16> center_pair_pdb_diameters() {
    return center_pair_pdb_data().diameter;
}

std::array<ProjectionPdbSummary, 16> center_pair_pdb_summaries() {
    const auto& pdb = center_pair_pdb_data();
    std::array<ProjectionPdbSummary, 16> summaries{};
    for (int projection = 0; projection < 16; ++projection) {
        summaries[projection] = summarize_projection_pdb(pdb.distance[projection]);
    }
    return summaries;
}

const std::vector<uint8_t>& vertex_pdb_distance_table() {
    return vertex_pdb_data().distance;
}

const std::array<std::vector<uint8_t>, 2>& center_orbit_pdb_distance_tables() {
    return center_pdb_data().distance;
}

const std::array<std::vector<uint8_t>, kCenterPairProjectionCount>&
center_pair_pdb_distance_tables() {
    return center_pair_pdb_data().distance;
}

std::array<uint32_t, kCenterPairProjectionCount> rank_center_pair_projections(
    const FtoState& state) {

    const auto& pdb = center_pair_pdb_data();
    const auto& orbits = center_orbits();
    std::array<uint32_t, kCenterPairProjectionCount> ranks{};
    for (int color0 = 0; color0 < 4; ++color0) {
        for (int color1 = 0; color1 < 4; ++color1) {
            uint16_t mask0 = 0;
            uint16_t mask1 = 0;
            for (int local = 0; local < 12; ++local) {
                if (state.center_color[orbits[0].slots[local]] == pdb.orbit_colors[0][color0]) {
                    mask0 |= static_cast<uint16_t>(uint16_t{1} << local);
                }
                if (state.center_color[orbits[1].slots[local]] == pdb.orbit_colors[1][color1]) {
                    mask1 |= static_cast<uint16_t>(uint16_t{1} << local);
                }
            }
            ranks[static_cast<size_t>(color0 * 4 + color1)] =
                rank_center_mask3(mask0) * kCenterMask3Count +
                rank_center_mask3(mask1);
        }
    }
    return ranks;
}

int center_bridge_heuristic_distance(const FtoState& state, const CenterBridgePdb& pdb) {
    return center_bridge_pdb_distance(state, pdb);
}

int admissible_heuristic_bounded(
    const FtoState& state,
    const HeuristicSet& heuristics,
    int cutoff) {
    int h = 0;
    auto raise = [&](int value) {
        h = std::max(h, value);
        return h > cutoff;
    };

    if (heuristics.edge_pdb != nullptr) {
        const uint64_t edge_rank = rank_edges_even_12(state.edge_perm);
        if (heuristics.edge_pdb->is_set(edge_rank)) {
            if (raise(static_cast<int>(heuristics.edge_pdb->get(edge_rank)))) return h;
        }
    }
    if (heuristics.vertex_pdb) {
        if (raise(vertex_pdb_distance(state))) return h;
    }
    if (heuristics.center_pdb) {
        if (raise(center_pdb_distance_bounded(state, cutoff))) return h;
    }
    if (heuristics.center_pair_pdb) {
        if (raise(center_pair_pdb_distance_bounded(state, cutoff))) return h;
    }
    if (heuristics.center_bridge_pdb != nullptr) {
        const int bridge_h = center_bridge_pdb_distance(state, *heuristics.center_bridge_pdb);
        if (bridge_h >= 0) {
            if (raise(bridge_h)) return h;
        }
    }
    for (const CenterBridgePdb* pdb : heuristics.center_bridge_pdbs) {
        if (pdb == nullptr || pdb == heuristics.center_bridge_pdb) continue;
        const int bridge_h = center_bridge_pdb_distance(state, *pdb);
        if (bridge_h >= 0) {
            if (raise(bridge_h)) return h;
        }
    }
    return h;
}

int admissible_heuristic(const FtoState& state, const HeuristicSet& heuristics) {
    return admissible_heuristic_bounded(state, heuristics, std::numeric_limits<int>::max());
}

IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options) {
    return ida_search_depth_range(start, 0, max_depth, heuristics, options);
}

IdaProof ida_search_depth_range(
    const FtoState& start,
    int min_depth,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options) {

    SearchCtx ctx;
    ctx.heuristics = heuristics;
    ctx.options = options;
    IdaProof proof;

    if (min_depth < 0 || max_depth < min_depth) {
        throw std::runtime_error("bad IDA depth range");
    }

    for (int depth = min_depth; depth <= max_depth; ++depth) {
        FtoState state = start;
        ctx.path.clear();
        const uint64_t before = ctx.nodes;
        proof.max_depth_searched = depth;
        if (dfs(state, depth, Move::R, false, ctx)) {
            proof.found = true;
            proof.solution = ctx.path;
            proof.nodes = ctx.nodes;
            // A range can start above the actual solution length.
            proof.depth = static_cast<int>(ctx.path.size());
            proof.nodes_by_depth.push_back(ctx.nodes - before);
            return proof;
        }
        proof.nodes_by_depth.push_back(ctx.nodes - before);
    }

    proof.nodes = ctx.nodes;
    return proof;
}

IdaProof ida_search_prefixes_at_depth(
    const std::vector<IdaSearchPrefix>& prefixes,
    int total_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options) {

    SearchCtx ctx;
    ctx.heuristics = heuristics;
    ctx.options = options;

    IdaProof proof;
    proof.max_depth_searched = total_depth;

    for (const IdaSearchPrefix& prefix : prefixes) {
        if (static_cast<int>(prefix.moves.size()) > total_depth) continue;

        FtoState state = prefix.state;
        ctx.path = prefix.moves;
        const int remaining = total_depth - static_cast<int>(prefix.moves.size());
        if (dfs(state, remaining, prefix.last_move, prefix.has_last_move, ctx)) {
            proof.found = true;
            proof.solution = ctx.path;
            proof.nodes = ctx.nodes;
            proof.depth = static_cast<int>(ctx.path.size());
            proof.nodes_by_depth.push_back(ctx.nodes);
            return proof;
        }
    }

    proof.nodes = ctx.nodes;
    proof.nodes_by_depth.push_back(ctx.nodes);
    return proof;
}

IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics) {

    return ida_search(start, max_depth, heuristics, IdaOptions{});
}

std::optional<IdaResult> ida_solve_optimal(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options) {

    IdaProof proof = ida_search(start, max_depth, heuristics, options);
    if (proof.found) {
        IdaResult result;
        result.solution = proof.solution;
        result.nodes = proof.nodes;
        result.depth = proof.depth;
        return result;
    }
    return std::nullopt;
}

std::optional<IdaResult> ida_solve_optimal(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics) {

    return ida_solve_optimal(start, max_depth, heuristics, IdaOptions{});
}

} // namespace fto
