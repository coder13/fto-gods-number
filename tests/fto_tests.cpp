#include <algorithm>
#include <array>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <queue>
#include <random>
#include <stdexcept>
#include <unordered_map>
#include <vector>

#include "fto/alg.h"
#include "fto/center_bridge.h"
#include "fto/ida.h"
#include "fto/pdb.h"
#include "fto/rank.h"

using namespace fto;

namespace {

void require(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

int dot(Vec3 a, Vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

bool same_vec(Vec3 a, Vec3 b) {
    return a.x == b.x && a.y == b.y && a.z == b.z;
}

Vec3 rotate_around_axis_120(Vec3 p, Vec3 axis, int dir) {
    Vec3 q{axis.x * p.x, axis.y * p.y, axis.z * p.z};
    Vec3 r{};
    if (dir == 1) {
        r = Vec3{q.z, q.x, q.y};
    } else {
        r = Vec3{q.y, q.z, q.x};
    }
    return Vec3{axis.x * r.x, axis.y * r.y, axis.z * r.z};
}

int find_face(Vec3 face) {
    const auto& faces = face_vectors();
    for (int i = 0; i < kNumFaces; ++i) {
        if (same_vec(faces[i], face)) return i;
    }
    throw std::runtime_error("baby FTO face not found");
}

int find_vertex(Vec3 vertex) {
    const auto& vertices = vertex_vectors();
    for (int i = 0; i < kNumVertices; ++i) {
        if (same_vec(vertices[i], vertex)) return i;
    }
    throw std::runtime_error("baby FTO vertex not found");
}

struct BabyState {
    std::array<uint8_t, kNumFaces> face_centers{};
    std::array<uint8_t, kNumVertices * 4> corner_stickers{};

    bool operator==(const BabyState& other) const {
        return face_centers == other.face_centers &&
               corner_stickers == other.corner_stickers;
    }
};

struct BabyStateHash {
    size_t operator()(const BabyState& state) const noexcept {
        uint64_t h = 1469598103934665603ull;
        for (uint8_t x : state.face_centers) {
            h ^= x;
            h *= 1099511628211ull;
        }
        for (uint8_t x : state.corner_stickers) {
            h ^= x;
            h *= 1099511628211ull;
        }
        return static_cast<size_t>(h);
    }
};

struct BabyMove {
    std::array<uint8_t, kNumFaces> face_dst{};
    std::array<bool, kNumFaces> face_moved{};
    std::array<uint8_t, kNumVertices> vertex_dst{};
    std::array<bool, kNumVertices> vertex_moved{};
    std::array<std::array<uint8_t, 4>, kNumVertices> sticker_slot_dst{};
};

std::array<BabyMove, 8> build_baby_moves() {
    static constexpr std::array<Vec3, 4> axes = {{
        { 1,  1,  1},
        { 1, -1, -1},
        {-1,  1, -1},
        {-1, -1,  1},
    }};

    std::array<BabyMove, 8> moves{};
    const auto& faces = face_vectors();
    const auto& vertices = vertex_vectors();
    const auto& slots = vertex_face_slots();

    int mi = 0;
    for (Vec3 axis : axes) {
        for (int dir : {1, -1}) {
            BabyMove move{};
            for (int f = 0; f < kNumFaces; ++f) {
                move.face_moved[f] = dot(faces[f], axis) > 0;
                move.face_dst[f] = static_cast<uint8_t>(
                    find_face(rotate_around_axis_120(faces[f], axis, dir)));
            }

            for (int v = 0; v < kNumVertices; ++v) {
                move.vertex_moved[v] = dot(vertices[v], axis) > 0;
                const int dst_vertex = find_vertex(rotate_around_axis_120(vertices[v], axis, dir));
                move.vertex_dst[v] = static_cast<uint8_t>(dst_vertex);

                for (int slot = 0; slot < 4; ++slot) {
                    const int src_face = slots[v][slot];
                    const int dst_face = find_face(rotate_around_axis_120(faces[src_face], axis, dir));
                    const auto& dst_slots = slots[dst_vertex];
                    auto it = std::find(dst_slots.begin(), dst_slots.end(), dst_face);
                    if (it == dst_slots.end()) {
                        throw std::runtime_error("baby FTO sticker destination missing");
                    }
                    move.sticker_slot_dst[v][slot] = static_cast<uint8_t>(it - dst_slots.begin());
                }
            }

            moves[mi++] = move;
        }
    }

    return moves;
}

BabyState baby_solved() {
    BabyState state{};
    const auto& slots = vertex_face_slots();
    for (int f = 0; f < kNumFaces; ++f) {
        state.face_centers[f] = static_cast<uint8_t>(f);
    }
    for (int v = 0; v < kNumVertices; ++v) {
        for (int slot = 0; slot < 4; ++slot) {
            state.corner_stickers[v * 4 + slot] = slots[v][slot];
        }
    }
    return state;
}

BabyState baby_apply_move(const BabyState& state, const BabyMove& move) {
    BabyState out = state;

    for (int f = 0; f < kNumFaces; ++f) {
        if (move.face_moved[f]) {
            out.face_centers[move.face_dst[f]] = state.face_centers[f];
        }
    }

    for (int v = 0; v < kNumVertices; ++v) {
        if (!move.vertex_moved[v]) continue;
        const int dst_vertex = move.vertex_dst[v];
        for (int slot = 0; slot < 4; ++slot) {
            const int dst_slot = move.sticker_slot_dst[v][slot];
            out.corner_stickers[dst_vertex * 4 + dst_slot] =
                state.corner_stickers[v * 4 + slot];
        }
    }

    return out;
}

void test_baby_fto_regression() {
    constexpr int expected_states = 138240;
    const std::array<int, 11> expected_layers = {{
        1, 8, 48, 288, 1632, 8568, 36114, 74799, 16547, 220, 15,
    }};

    const auto moves = build_baby_moves();
    std::vector<BabyState> states;
    states.reserve(expected_states);
    std::unordered_map<BabyState, int, BabyStateHash> ids;
    ids.reserve(expected_states * 2);
    std::vector<std::array<int, 8>> adjacency;
    adjacency.reserve(expected_states);
    std::queue<int> queue;

    states.push_back(baby_solved());
    ids.emplace(states.front(), 0);
    queue.push(0);

    while (!queue.empty()) {
        const int id = queue.front();
        queue.pop();

        if (static_cast<int>(adjacency.size()) <= id) {
            adjacency.resize(static_cast<size_t>(id + 1));
        }

        for (int mi = 0; mi < 8; ++mi) {
            BabyState next = baby_apply_move(states[id], moves[mi]);
            auto it = ids.find(next);
            int next_id = -1;
            if (it == ids.end()) {
                next_id = static_cast<int>(states.size());
                states.push_back(next);
                ids.emplace(next, next_id);
                queue.push(next_id);
            } else {
                next_id = it->second;
            }
            adjacency[id][mi] = next_id;
        }
    }

    require(states.size() == expected_states, "Baby FTO state count must be 138240");

    std::vector<int> dist(states.size(), -1);
    std::vector<int> layers;
    dist[0] = 0;
    queue.push(0);
    while (!queue.empty()) {
        const int id = queue.front();
        queue.pop();
        if (static_cast<int>(layers.size()) <= dist[id]) {
            layers.resize(static_cast<size_t>(dist[id] + 1), 0);
        }
        ++layers[dist[id]];
        for (int mi = 0; mi < 8; ++mi) {
            const int next_id = adjacency[id][mi];
            if (dist[next_id] < 0) {
                dist[next_id] = dist[id] + 1;
                queue.push(next_id);
            }
        }
    }

    require(layers.size() == expected_layers.size(), "Baby FTO diameter must be 10");
    for (size_t i = 0; i < expected_layers.size(); ++i) {
        require(layers[i] == expected_layers[i], "Baby FTO depth distribution changed");
    }
}

void test_moves() {
    for (int mi = 0; mi < kNumMoves; ++mi) {
        FtoState s = FtoState::solved();
        Move m = static_cast<Move>(mi);
        apply_move(s, m);
        apply_move(s, invert_move(m));
        require(s.is_solved(), "move followed by inverse must solve");

        s = FtoState::solved();
        apply_move(s, m);
        apply_move(s, m);
        apply_move(s, m);
        require(s.is_solved(), "move^3 must solve");
    }

    for (int a = 0; a < kNumFaces; ++a) {
        for (int b = a + 1; b < kNumFaces; ++b) {
            FtoState ab = FtoState::solved();
            FtoState ba = FtoState::solved();
            apply_move(ab, make_move(a, false));
            apply_move(ab, make_move(b, false));
            apply_move(ba, make_move(b, false));
            apply_move(ba, make_move(a, false));
            require((ab == ba) == move_faces_commute(a, b),
                    "commuting face predicate must match generated move tables");
        }
    }
}

void test_alg() {
    const auto alg = parse_alg("R U F' BR BL'");
    require(format_alg(alg) == "R U F' BR BL'", "algorithm format round trip");

    FtoState s = FtoState::solved();
    for (Move m : alg) apply_move(s, m);
    for (Move m : invert_alg(alg)) apply_move(s, m);
    require(s.is_solved(), "scramble plus inverse must solve");
}

void test_random_scramble_invariants() {
    std::mt19937 rng(20260504);
    std::uniform_int_distribution<int> move_dist(0, kNumMoves - 1);

    for (int trial = 0; trial < 100; ++trial) {
        std::vector<Move> scramble;
        FtoState state = FtoState::solved();
        const int length = 1 + (trial % 40);
        for (int i = 0; i < length; ++i) {
            Move move = static_cast<Move>(move_dist(rng));
            scramble.push_back(move);
            apply_move(state, move);
        }

        const uint64_t edge_rank = rank_edges_even_12(state.edge_perm);
        require(unrank_edges_even_12(edge_rank) == state.edge_perm,
                "random edge rank/unrank should round trip");
        require(rank_vertices_raw(state) < vertex_raw_count(),
                "random vertex state should be reachable");
        require(rank_vertices(state) < kCanonicalVertexCount,
                "random vertex canonical rank should be in range");
        canonicalize_regular_centers(state);
        const auto center_ranks = rank_regular_centers(state);
        (void)center_ranks;

        for (Move move : invert_alg(scramble)) {
            apply_move(state, move);
        }
        require(state.is_solved(), "random scramble plus inverse should solve");
    }
}

void test_edge_rank() {
    std::mt19937 rng(1234);
    std::array<uint8_t, kNumEdges> p{};
    for (int i = 0; i < kNumEdges; ++i) p[i] = static_cast<uint8_t>(i);

    require(rank_edges_even_12(p) == 0, "solved edge rank should be zero");
    require(unrank_edges_even_12(0) == p, "edge unrank zero should solve");

    for (int i = 0; i < 200; ++i) {
        std::shuffle(p.begin(), p.end(), rng);
        if (permutation_parity(p.data(), kNumEdges) != 0) std::swap(p[0], p[1]);
        const uint64_t rank = rank_edges_even_12(p);
        require(rank < kEvenEdgeCount, "edge rank range");
        require(unrank_edges_even_12(rank) == p, "edge rank/unrank round trip");
    }
}

void test_vertex_rank() {
    require(vertex_raw_count() == 11520, "raw vertex count should be 11520");
    require(vertex_canonical_count() == kCanonicalVertexCount, "canonical vertex count should be 960");
    for (uint32_t raw = 0; raw < vertex_raw_count(); raw += 37u) {
        FtoState s = unrank_vertices_raw(raw);
        require(rank_vertices_raw(s) == raw, "raw vertex rank round trip");
        const uint16_t cr = rank_vertices(s);
        require(cr < kCanonicalVertexCount, "canonical vertex rank range");
        require(rank_vertices(unrank_vertices(cr)) == cr, "canonical vertex unrank round trip");
    }
}

void test_centers() {
    const auto& orbits = center_orbits();
    require(orbits[0].slots.size() == 12, "center orbit size");
    require(orbits[1].slots.size() == 12, "center orbit size");

    FtoState s = FtoState::solved();
    canonicalize_regular_centers(s);
    const auto ranks = rank_regular_centers(s);
    (void)ranks;

    const auto orbit = unrank_regular_centers_orbit(0);
    require(rank_regular_centers_orbit(orbit) == 0, "center orbit rank round trip zero");
    require(kRegularCenterOrbitCount == 369600u, "regular center orbit count");
    for (uint32_t rank = 0; rank < kRegularCenterOrbitCount; rank += 12347u) {
        require(rank_regular_centers_orbit(unrank_regular_centers_orbit(rank)) == rank,
                "center orbit rank round trip sample");
    }
}

void test_center_pdb() {
    FtoState solved = FtoState::solved();
    require(center_pdb_distance(solved) == 0, "solved center PDB distance");
    require(center_orbit_pdb_distances(solved)[0] == 0 &&
                center_orbit_pdb_distances(solved)[1] == 0,
            "solved center orbit PDB distances");
    require(center_pair_pdb_distance(solved) == 0, "solved center pair PDB distance");
    const auto diameters = center_orbit_pdb_diameters();
    require(diameters[0] > 0 && diameters[1] > 0, "center PDB diameters should be nontrivial");
    const auto pair_diameters = center_pair_pdb_diameters();
    for (int diameter : pair_diameters) {
        require(diameter > 0, "center pair PDB diameters should be nontrivial");
    }

    for (int mi = 0; mi < kNumMoves; ++mi) {
        FtoState one = solved;
        apply_move(one, static_cast<Move>(mi));
        require(center_pdb_distance(one) <= 1, "one-move center PDB distance should be at most one");
        const auto center_orbit_distances = center_orbit_pdb_distances(one);
        require(center_orbit_distances[0] <= 1 && center_orbit_distances[1] <= 1,
                "one-move center orbit PDB distances should be at most one");
        require(center_pair_pdb_distance(one) <= 1,
                "one-move center pair PDB distance should be at most one");
    }

    FtoState scramble = solved;
    int depth = 0;
    for (Move move : parse_alg("R U F BR")) {
        apply_move(scramble, move);
        ++depth;
        require(center_pdb_distance(scramble) <= depth,
                "center PDB distance should not exceed generating scramble length");
        require(center_pair_pdb_distance(scramble) <= depth,
                "center pair PDB distance should not exceed generating scramble length");
    }

    HeuristicSet with_pair;
    with_pair.center_pair_pdb = true;
    HeuristicSet without_pair;
    without_pair.center_pair_pdb = false;
    require(admissible_heuristic(scramble, with_pair) >= admissible_heuristic(scramble, without_pair),
            "center pair PDB should not weaken heuristic");
}

void test_center_bridge_pdb() {
    CenterBridgeSpec spec;
    spec.full_orbit = 0;
    spec.mask_orbit = 1;
    spec.mask_color = 0;
    CenterBridgePdb pdb(spec);
    const CenterBridgeStats stats = center_bridge_pdb_generate(pdb, 1);
    require(stats.visited > 1, "center bridge shallow PDB should visit non-solved states");
    require(center_bridge_pdb_distance(FtoState::solved(), pdb) == 0,
            "solved center bridge PDB distance");

    for (int mi = 0; mi < kNumMoves; ++mi) {
        FtoState one = moved(FtoState::solved(), static_cast<Move>(mi));
        const int distance = center_bridge_pdb_distance(one, pdb);
        require(distance >= 0 && distance <= 1,
                "one-move center bridge state should be at most one");

        const uint64_t solved_rank = rank_center_bridge_projection(FtoState::solved(), spec);
        const uint64_t moved_rank = center_bridge_moved_rank(spec, solved_rank, static_cast<Move>(mi));
        require(moved_rank == rank_center_bridge_projection(one, spec),
                "center bridge moved rank should match state move projection");
    }

    CenterBridgeValidation validation = center_bridge_pdb_validate(pdb, 1);
    require(validation.ok, "shallow center bridge PDB validation should pass");
    const CenterBridgeMetadata metadata =
        center_bridge_pdb_make_metadata(pdb, "data/bridges/test_bridge.pdb", stats, &validation, "test command");
    const std::string metadata_text = center_bridge_pdb_metadata_text(metadata);
    require(metadata_text.find("artifact_kind=center_bridge_pdb") != std::string::npos,
            "center bridge metadata should declare artifact kind");
    require(metadata_text.find("command=test command") != std::string::npos,
            "center bridge metadata should record command");

    HeuristicSet without_bridge;
    without_bridge.center_bridge_pdb = nullptr;
    HeuristicSet with_bridge;
    with_bridge.center_bridge_pdb = &pdb;
    with_bridge.center_bridge_pdbs.push_back(&pdb);
    FtoState scramble = FtoState::solved();
    for (Move move : parse_alg("R U F")) apply_move(scramble, move);
    require(admissible_heuristic(scramble, with_bridge) >=
                admissible_heuristic(scramble, without_bridge),
            "center bridge PDB should not weaken heuristic");
}

void test_pdb_shallow() {
    EdgePdb pdb(PdbFormat::Nibble4);
    const EdgePdbStats stats = edge_pdb_generate(pdb, 2);
    require(stats.visited > 1, "shallow edge PDB should visit more than solved");
    require(stats.layers.size() == 2, "depth-two edge PDB should record two layer stats");
    require(stats.layers[0].depth == 1, "first edge PDB layer should be depth one");
    require(stats.layers[0].expanded_frontier == 1, "first edge PDB layer should expand solved state");
    require(stats.layers[0].new_states == 16, "first edge PDB layer should discover sixteen moves");
    require(stats.layers[0].visited == 17, "first edge PDB layer visited total");
    require(pdb.get(rank_edges_even_12(FtoState::solved().edge_perm)) == 0, "solved edge PDB distance");
    const EdgePdbValidation validation = edge_pdb_validate(pdb, 2);
    require(validation.ok, "shallow edge PDB validation should pass");

    FtoState solved = FtoState::solved();
    for (int mi = 0; mi < kNumMoves; ++mi) {
        FtoState one = solved;
        apply_move(one, static_cast<Move>(mi));
        const uint64_t one_rank = rank_edges_even_12(one.edge_perm);
        require(pdb.is_set(one_rank), "depth-one edge state should be in shallow PDB");
        require(pdb.get(one_rank) <= 1, "depth-one edge distance should be at most one");

        for (int mj = 0; mj < kNumMoves; ++mj) {
            FtoState two = one;
            apply_move(two, static_cast<Move>(mj));
            const uint64_t two_rank = rank_edges_even_12(two.edge_perm);
            require(pdb.is_set(two_rank), "depth-two edge state should be in shallow PDB");
            require(pdb.get(two_rank) <= pdb.get(one_rank) + 1,
                    "edge PDB distances must be locally monotone");
        }
    }

    bool threw = false;
    try {
        EdgePdb too_deep(PdbFormat::Nibble4);
        (void)edge_pdb_generate(too_deep, 16);
    } catch (const std::exception&) {
        threw = true;
    }
    require(threw, "4-bit edge PDB should reject depths beyond 15");

    EdgePdb byte_pdb(PdbFormat::Byte);
    const EdgePdbStats byte_stats = edge_pdb_generate(byte_pdb, 1);
    const char* path = "test_edge_d1.pdb";
    const char* meta_path = "test_edge_d1.pdb.meta.txt";
    edge_pdb_save(byte_pdb, path);
    const EdgePdbMetadata metadata = edge_pdb_make_metadata(byte_pdb, path, byte_stats);
    edge_pdb_save_metadata(metadata, meta_path);
    EdgePdb loaded = edge_pdb_load_auto(path);
    std::ifstream meta_in(meta_path, std::ios::binary);
    std::string meta_text(
        (std::istreambuf_iterator<char>(meta_in)),
        std::istreambuf_iterator<char>());
    std::remove(path);
    std::remove(meta_path);
    require(loaded.format() == PdbFormat::Byte, "auto PDB loader should detect byte tables");
    require(loaded.get(rank_edges_even_12(FtoState::solved().edge_perm)) == 0,
            "loaded byte PDB solved distance");
    require(edge_pdb_checksum64(loaded) == metadata.checksum64,
            "loaded byte PDB checksum should match metadata");
    require(meta_text.find("format=byte") != std::string::npos,
            "edge PDB metadata should record byte format");
    require(meta_text.find("checksum64=0x") != std::string::npos,
            "edge PDB metadata should record checksum");
    require(meta_text.find("layer_count=1") != std::string::npos,
            "edge PDB metadata should record layer count");
    require(meta_text.find("layer depth=1") != std::string::npos,
            "edge PDB metadata should record layer stats");

    const std::filesystem::path checkpoint_dir = "test_edge_checkpoint";
    std::filesystem::remove_all(checkpoint_dir);
    EdgePdbGenerationOptions stop_options;
    stop_options.max_depth = 3;
    stop_options.stop_after_depth = 1;
    stop_options.checkpoint_dir = checkpoint_dir.string();
    stop_options.checkpoint_every_layer = true;
    EdgePdb stopped(PdbFormat::Byte);
    const EdgePdbStats stopped_stats = edge_pdb_generate(stopped, stop_options);
    require(stopped_stats.max_depth_completed == 1, "checkpoint stop depth should be honored");
    require(std::filesystem::exists(checkpoint_dir / "checkpoint.meta.txt"),
            "checkpoint metadata should be written");
    require(std::filesystem::exists(checkpoint_dir / "edge_table.pdb"),
            "checkpoint table should be written");
    require(std::filesystem::exists(checkpoint_dir / "frontier.bin"),
            "checkpoint frontier should be written");

    EdgePdbGenerationOptions resume_options;
    resume_options.max_depth = 3;
    resume_options.checkpoint_dir = checkpoint_dir.string();
    resume_options.checkpoint_every_layer = true;
    resume_options.resume = true;
    EdgePdb resumed(PdbFormat::Byte);
    const EdgePdbStats resumed_stats = edge_pdb_generate(resumed, resume_options);

    EdgePdb uninterrupted(PdbFormat::Byte);
    const EdgePdbStats uninterrupted_stats = edge_pdb_generate(uninterrupted, 3);
    require(resumed_stats.max_depth_completed == uninterrupted_stats.max_depth_completed,
            "resumed PDB should complete the same depth as uninterrupted generation");
    require(resumed_stats.visited == uninterrupted_stats.visited,
            "resumed PDB should visit the same number of states");
    require(edge_pdb_checksum64(resumed) == edge_pdb_checksum64(uninterrupted),
            "resumed PDB checksum should match uninterrupted generation");
    std::filesystem::remove_all(checkpoint_dir);
}

void test_ida_shallow() {
    FtoState s = FtoState::solved();
    apply_move(s, Move::R);
    auto result = ida_solve_optimal(s, 1, HeuristicSet{});
    require(result.has_value(), "IDA* should solve depth-one state");
    require(result->solution.size() == 1, "IDA* should return one move");
    require(vertex_pdb_distance(s) == 1, "vertex PDB should know a one-move vertex state");
    require(vertex_pdb_diameter() > 1, "vertex PDB should have nontrivial diameter");

    FtoState depth_three = FtoState::solved();
    for (Move move : parse_alg("R U F")) apply_move(depth_three, move);
    auto too_shallow = ida_solve_optimal(depth_three, 2, HeuristicSet{});
    require(!too_shallow.has_value(), "IDA* should prove R U F has no depth-two solution");
    auto exact = ida_solve_optimal(depth_three, 3, HeuristicSet{});
    require(exact.has_value(), "IDA* should solve R U F at depth three");
    require(exact->solution.size() == 3, "IDA* should return a depth-three solution");

    HeuristicSet with_vertex;
    with_vertex.vertex_pdb = true;
    HeuristicSet without_vertex;
    without_vertex.vertex_pdb = false;
    IdaProof proof_with_vertex = ida_search(depth_three, 3, with_vertex);
    IdaProof proof_without_vertex = ida_search(depth_three, 3, without_vertex);
    require(proof_with_vertex.found && proof_without_vertex.found,
            "IDA* should solve with and without vertex PDB");
    require(proof_with_vertex.nodes <= proof_without_vertex.nodes,
            "vertex PDB should not increase IDA* node count on shallow test");

    HeuristicSet with_centers;
    with_centers.center_pdb = true;
    HeuristicSet without_centers;
    without_centers.center_pdb = false;
    without_centers.center_pair_pdb = false;
    IdaProof proof_with_centers = ida_search(depth_three, 3, with_centers);
    IdaProof proof_without_centers = ida_search(depth_three, 3, without_centers);
    require(proof_with_centers.found && proof_without_centers.found,
            "IDA* should solve with and without center PDB");
    require(proof_with_centers.nodes <= proof_without_centers.nodes,
            "center PDB should not increase IDA* node count on shallow test");

    IdaOptions ordered_options;
    ordered_options.move_ordering = true;
    IdaOptions unordered_options;
    unordered_options.move_ordering = false;
    IdaProof ordered = ida_search(depth_three, 3, HeuristicSet{}, ordered_options);
    IdaProof unordered = ida_search(depth_three, 3, HeuristicSet{}, unordered_options);
    require(ordered.found && unordered.found, "IDA* should solve with and without move ordering");
    require(ordered.depth == unordered.depth, "move ordering must preserve optimal depth");
    require(ordered.nodes <= unordered.nodes,
            "move ordering should not increase node count on shallow inverse-solution test");

    IdaOptions canonical_options;
    canonical_options.commutation_pruning = true;
    IdaOptions duplicate_options;
    duplicate_options.commutation_pruning = false;
    IdaProof canonical = ida_search(depth_three, 3, HeuristicSet{}, canonical_options);
    IdaProof duplicates = ida_search(depth_three, 3, HeuristicSet{}, duplicate_options);
    require(canonical.found && duplicates.found,
            "IDA* should solve with and without commutation pruning");
    require(canonical.depth == duplicates.depth,
            "commutation pruning must preserve optimal depth");
    require(canonical.nodes <= duplicates.nodes,
            "commutation pruning should not increase node count on shallow test");

    FtoState verify_ordered = depth_three;
    for (Move move : ordered.solution) apply_move(verify_ordered, move);
    require(verify_ordered.is_solved(), "ordered IDA* solution should solve state");
}

} // namespace

int main() {
    try {
        test_baby_fto_regression();
        test_moves();
        test_alg();
        test_random_scramble_invariants();
        test_edge_rank();
        test_vertex_rank();
        test_centers();
        test_center_pdb();
        test_center_bridge_pdb();
        test_pdb_shallow();
        test_ida_shallow();
    } catch (const std::exception& e) {
        std::cerr << "FAIL: " << e.what() << "\n";
        return 1;
    }

    std::cout << "All FTO foundation tests passed.\n";
    return 0;
}
