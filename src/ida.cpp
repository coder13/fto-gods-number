#include "fto/ida.h"

#include <algorithm>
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

struct VertexPdbData {
    std::vector<uint8_t> distance;
    int diameter = 0;
};

struct CenterPdbData {
    std::array<std::vector<uint8_t>, 2> distance;
    std::array<int, 2> diameter{};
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

bool dfs(FtoState& state, int remaining, Move last, bool has_last, SearchCtx& ctx) {
    ++ctx.nodes;
    if (state.is_solved()) return true;
    if (remaining == 0) return false;
    if (admissible_heuristic(state, ctx.heuristics) > remaining) return false;

    std::array<MoveCandidate, kNumMoves> ordered{};
    int candidate_count = 0;
    for (int i = 0; i < kNumMoves; ++i) {
        Move move = static_cast<Move>(i);
        if (has_last && move_face(move) == move_face(last)) {
            continue;
        }

        int child_h = 0;
        if (ctx.options.move_ordering) {
            apply_move(state, move);
            child_h = state.is_solved() ? 0 : admissible_heuristic(state, ctx.heuristics);
            apply_move(state, invert_move(move));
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
        if (dfs(state, remaining - 1, move, true, ctx)) return true;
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

int center_pdb_distance(const FtoState& state) {
    const auto& pdb = center_pdb_data();
    const auto ranks = rank_regular_centers(state);
    int h = 0;
    for (int orbit = 0; orbit < 2; ++orbit) {
        const uint8_t distance = pdb.distance[orbit][ranks[orbit]];
        if (distance == 0xFF) {
            throw std::runtime_error("center PDB missing reachable state");
        }
        h = std::max(h, static_cast<int>(distance));
    }
    return h;
}

std::array<int, 2> center_orbit_pdb_diameters() {
    return center_pdb_data().diameter;
}

int admissible_heuristic(const FtoState& state, const HeuristicSet& heuristics) {
    int h = 0;
    if (heuristics.edge_pdb != nullptr) {
        const uint64_t edge_rank = rank_edges_even_12(state.edge_perm);
        if (heuristics.edge_pdb->is_set(edge_rank)) {
            h = std::max(h, static_cast<int>(heuristics.edge_pdb->get(edge_rank)));
        }
    }
    if (heuristics.vertex_pdb) {
        h = std::max(h, vertex_pdb_distance(state));
    }
    if (heuristics.center_pdb) {
        h = std::max(h, center_pdb_distance(state));
    }
    return h;
}

IdaProof ida_search(
    const FtoState& start,
    int max_depth,
    const HeuristicSet& heuristics,
    const IdaOptions& options) {

    SearchCtx ctx;
    ctx.heuristics = heuristics;
    ctx.options = options;
    IdaProof proof;

    for (int depth = 0; depth <= max_depth; ++depth) {
        FtoState state = start;
        ctx.path.clear();
        const uint64_t before = ctx.nodes;
        proof.max_depth_searched = depth;
        if (dfs(state, depth, Move::R, false, ctx)) {
            proof.found = true;
            proof.solution = ctx.path;
            proof.nodes = ctx.nodes;
            proof.depth = depth;
            proof.nodes_by_depth.push_back(ctx.nodes - before);
            return proof;
        }
        proof.nodes_by_depth.push_back(ctx.nodes - before);
    }

    proof.nodes = ctx.nodes;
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
