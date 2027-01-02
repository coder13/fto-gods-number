#include "fto/state.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <map>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace fto {

namespace {

int dot(Vec3 a, Vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

Vec3 cross(Vec3 a, Vec3 b) {
    return Vec3{
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x,
    };
}

bool eq(Vec3 a, Vec3 b) {
    return a.x == b.x && a.y == b.y && a.z == b.z;
}

Vec3 add(Vec3 a, Vec3 b) {
    return Vec3{a.x + b.x, a.y + b.y, a.z + b.z};
}

Vec3 mul(Vec3 a, int s) {
    return Vec3{a.x * s, a.y * s, a.z * s};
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

int find_vec(const std::array<Vec3, kNumFaces>& values, Vec3 target) {
    for (int i = 0; i < static_cast<int>(values.size()); ++i) {
        if (eq(values[i], target)) return i;
    }
    throw std::runtime_error("vector not found");
}

int find_vertex(Vec3 target) {
    const auto& vv = vertex_vectors();
    for (int i = 0; i < kNumVertices; ++i) {
        if (eq(vv[i], target)) return i;
    }
    throw std::runtime_error("vertex not found");
}

int find_edge(uint8_t a, uint8_t b) {
    if (a > b) std::swap(a, b);
    const auto& edges = edge_positions();
    for (int i = 0; i < kNumEdges; ++i) {
        if (edges[i].a == a && edges[i].b == b) return i;
    }
    throw std::runtime_error("edge not found");
}

int find_center(uint8_t face, uint8_t vertex) {
    const auto& centers = center_positions();
    for (int i = 0; i < kNumCenters; ++i) {
        if (centers[i].face == face && centers[i].vertex == vertex) return i;
    }
    throw std::runtime_error("center not found");
}

Vec3 axis_for_face(int face) {
    static const std::array<Vec3, 8> axes = {{
        { 1, -1, -1}, // R
        {-1,  1, -1}, // L
        { 1,  1,  1}, // U
        {-1, -1, -1}, // D
        { 1,  1, -1}, // F
        {-1, -1,  1}, // B
        { 1, -1,  1}, // BR
        {-1,  1,  1}, // BL
    }};
    return axes[face];
}

using CornerStickers = std::array<std::array<uint8_t, 4>, kNumVertices>;

CornerStickers solved_corner_stickers() {
    CornerStickers stickers{};
    const auto& slots = vertex_face_slots();
    for (int v = 0; v < kNumVertices; ++v) {
        stickers[v] = slots[v];
    }
    return stickers;
}

CornerStickers apply_corner_sticker_move(const CornerStickers& in, Move move) {
    CornerStickers out = in;
    const int face = move_face(move);
    const int dir = is_prime(move) ? -1 : 1;
    const Vec3 axis = axis_for_face(face);
    const auto& vv = vertex_vectors();
    const auto& fv = face_vectors();
    const auto& slots = vertex_face_slots();

    for (int src_v = 0; src_v < kNumVertices; ++src_v) {
        if (dot(vv[src_v], axis) <= 0) continue;
        const Vec3 dst_vec = rotate_around_axis_120(vv[src_v], axis, dir);
        const int dst_v = find_vertex(dst_vec);
        for (int src_slot = 0; src_slot < 4; ++src_slot) {
            const int src_face = slots[src_v][src_slot];
            const Vec3 dst_face_vec = rotate_around_axis_120(fv[src_face], axis, dir);
            const int dst_face = find_vec(fv, dst_face_vec);
            const auto& dst_slots = slots[dst_v];
            const auto dst_it = std::find(dst_slots.begin(), dst_slots.end(), dst_face);
            if (dst_it == dst_slots.end()) {
                throw std::runtime_error("rotated corner sticker has no destination slot");
            }
            const int dst_slot = static_cast<int>(dst_it - dst_slots.begin());
            out[dst_v][dst_slot] = in[src_v][src_slot];
        }
    }
    return out;
}

std::pair<std::array<uint8_t, kNumVertices>, std::array<uint8_t, kNumVertices>>
corner_stickers_to_coords(const CornerStickers& stickers) {
    std::array<uint8_t, kNumVertices> perm{};
    std::array<uint8_t, kNumVertices> ori{};
    const auto& slots = vertex_face_slots();

    for (int pos = 0; pos < kNumVertices; ++pos) {
        bool found = false;
        std::array<uint8_t, 4> sorted_here = stickers[pos];
        std::sort(sorted_here.begin(), sorted_here.end());

        for (int piece = 0; piece < kNumVertices && !found; ++piece) {
            std::array<uint8_t, 4> sorted_home = slots[piece];
            std::sort(sorted_home.begin(), sorted_home.end());
            if (sorted_home != sorted_here) continue;

            for (int o = 0; o < 4; ++o) {
                bool match = true;
                for (int k = 0; k < 4; ++k) {
                    if (stickers[pos][k] != slots[piece][(k + 4 - o) % 4]) {
                        match = false;
                        break;
                    }
                }
                if (match) {
                    perm[pos] = static_cast<uint8_t>(piece);
                    ori[pos] = static_cast<uint8_t>(o);
                    found = true;
                    break;
                }
            }
        }

        if (!found) {
            throw std::runtime_error("corner sticker state is not coordinate-encodable");
        }
    }
    return {perm, ori};
}

MoveTables build_move_tables() {
    MoveTables tables{};
    const auto& vv = vertex_vectors();
    const auto& fv = face_vectors();
    const auto& edges = edge_positions();
    const auto& centers = center_positions();

    for (int mi = 0; mi < kNumMoves; ++mi) {
        const Move move = static_cast<Move>(mi);
        const int face = move_face(move);
        const int dir = is_prime(move) ? -1 : 1;
        const Vec3 axis = axis_for_face(face);

        for (int v = 0; v < kNumVertices; ++v) {
            if (dot(vv[v], axis) > 0) {
                tables.vertex_dst[mi][v] =
                    static_cast<uint8_t>(find_vertex(rotate_around_axis_120(vv[v], axis, dir)));
            } else {
                tables.vertex_dst[mi][v] = static_cast<uint8_t>(v);
            }
        }

        const auto moved_stickers = apply_corner_sticker_move(solved_corner_stickers(), move);
        const auto [perm, ori] = corner_stickers_to_coords(moved_stickers);
        for (int dst = 0; dst < kNumVertices; ++dst) {
            const int src = perm[dst];
            tables.vertex_ori_delta[mi][src] = ori[dst];
        }

        for (int e = 0; e < kNumEdges; ++e) {
            const Vec3 mid = add(vv[edges[e].a], vv[edges[e].b]);
            if (dot(mid, axis) > 1) {
                const int a = find_vertex(rotate_around_axis_120(vv[edges[e].a], axis, dir));
                const int b = find_vertex(rotate_around_axis_120(vv[edges[e].b], axis, dir));
                tables.edge_dst[mi][e] = static_cast<uint8_t>(find_edge(static_cast<uint8_t>(a), static_cast<uint8_t>(b)));
            } else {
                tables.edge_dst[mi][e] = static_cast<uint8_t>(e);
            }
        }

        for (int c = 0; c < kNumCenters; ++c) {
            const Vec3 p = add(fv[centers[c].face], mul(vv[centers[c].vertex], 3));
            if (dot(p, axis) > 2) {
                const int dst_face = find_vec(fv, rotate_around_axis_120(fv[centers[c].face], axis, dir));
                const int dst_vertex = find_vertex(rotate_around_axis_120(vv[centers[c].vertex], axis, dir));
                tables.center_dst[mi][c] =
                    static_cast<uint8_t>(find_center(static_cast<uint8_t>(dst_face), static_cast<uint8_t>(dst_vertex)));
            } else {
                tables.center_dst[mi][c] = static_cast<uint8_t>(c);
            }
        }
    }
    return tables;
}

} // namespace

const std::array<Vec3, kNumFaces>& face_vectors() {
    static const std::array<Vec3, kNumFaces> values = {{
        { 1, -1, -1}, // R
        {-1,  1, -1}, // L
        { 1,  1,  1}, // U
        {-1, -1, -1}, // D
        { 1,  1, -1}, // F
        {-1, -1,  1}, // B
        { 1, -1,  1}, // BR
        {-1,  1,  1}, // BL
    }};
    return values;
}

const std::array<Vec3, kNumVertices>& vertex_vectors() {
    static const std::array<Vec3, kNumVertices> values = {{
        { 1, 0, 0},
        {-1, 0, 0},
        {0,  1, 0},
        {0, -1, 0},
        {0, 0,  1},
        {0, 0, -1},
    }};
    return values;
}

const std::array<EdgePos, kNumEdges>& edge_positions() {
    static const std::array<EdgePos, kNumEdges> values = [] {
        std::array<EdgePos, kNumEdges> out{};
        int n = 0;
        const auto& vv = vertex_vectors();
        for (int a = 0; a < kNumVertices; ++a) {
            for (int b = a + 1; b < kNumVertices; ++b) {
                if (dot(vv[a], vv[b]) == 0) {
                    out[n++] = EdgePos{static_cast<uint8_t>(a), static_cast<uint8_t>(b)};
                }
            }
        }
        if (n != kNumEdges) throw std::runtime_error("bad edge geometry");
        return out;
    }();
    return values;
}

const std::array<CenterPos, kNumCenters>& center_positions() {
    static const std::array<CenterPos, kNumCenters> values = [] {
        std::array<CenterPos, kNumCenters> out{};
        int n = 0;
        const auto& fv = face_vectors();
        const auto& vv = vertex_vectors();
        for (int f = 0; f < kNumFaces; ++f) {
            for (int v = 0; v < kNumVertices; ++v) {
                if (dot(fv[f], vv[v]) > 0) {
                    out[n++] = CenterPos{static_cast<uint8_t>(f), static_cast<uint8_t>(v)};
                }
            }
        }
        if (n != kNumCenters) throw std::runtime_error("bad center geometry");
        return out;
    }();
    return values;
}

const std::array<std::array<uint8_t, 4>, kNumVertices>& vertex_face_slots() {
    static const std::array<std::array<uint8_t, 4>, kNumVertices> values = [] {
        std::array<std::array<uint8_t, 4>, kNumVertices> out{};
        const auto& fv = face_vectors();
        const auto& vv = vertex_vectors();

        for (int v = 0; v < kNumVertices; ++v) {
            Vec3 ref = (vv[v].z == 0) ? Vec3{0, 0, 1} : Vec3{0, 1, 0};
            Vec3 u = cross(ref, vv[v]);
            Vec3 w = cross(vv[v], u);
            std::vector<std::pair<double, uint8_t>> angles;
            for (int f = 0; f < kNumFaces; ++f) {
                if (dot(vv[v], fv[f]) <= 0) continue;
                const Vec3 proj = add(fv[f], mul(vv[v], -dot(fv[f], vv[v])));
                const double angle = std::atan2(static_cast<double>(dot(proj, w)),
                                                static_cast<double>(dot(proj, u)));
                angles.push_back({angle, static_cast<uint8_t>(f)});
            }
            if (angles.size() != 4) throw std::runtime_error("bad vertex face slots");
            std::sort(angles.begin(), angles.end(),
                      [](const auto& a, const auto& b) { return a.first < b.first; });
            for (int i = 0; i < 4; ++i) out[v][i] = angles[i].second;
        }
        return out;
    }();
    return values;
}

const MoveTables& move_tables() {
    static const MoveTables tables = build_move_tables();
    return tables;
}

Move invert_move(Move move) {
    const int idx = move_index(move);
    return static_cast<Move>((idx + 8) % 16);
}

int move_index(Move move) {
    return static_cast<int>(move);
}

int move_face(Move move) {
    return move_index(move) % 8;
}

bool is_prime(Move move) {
    return move_index(move) >= 8;
}

bool move_faces_commute(int face_a, int face_b) {
    if (face_a < 0 || face_a >= kNumFaces || face_b < 0 || face_b >= kNumFaces) {
        throw std::runtime_error("bad move face");
    }
    if (face_a == face_b) return true;
    const Vec3 a = face_vectors()[static_cast<size_t>(face_a)];
    const Vec3 b = face_vectors()[static_cast<size_t>(face_b)];
    return dot(a, b) == -3;
}

bool moves_commute(Move a, Move b) {
    return move_faces_commute(move_face(a), move_face(b));
}

Move make_move(int face, bool prime) {
    if (face < 0 || face >= 8) throw std::runtime_error("bad move face");
    return static_cast<Move>(face + (prime ? 8 : 0));
}

std::string move_name(Move move) {
    static const std::array<std::string, kNumMoves> names = {{
        "R", "L", "U", "D", "F", "B", "BR", "BL",
        "R'", "L'", "U'", "D'", "F'", "B'", "BR'", "BL'",
    }};
    return names[move_index(move)];
}

Move parse_move_token(const std::string& token) {
    for (int i = 0; i < kNumMoves; ++i) {
        Move move = static_cast<Move>(i);
        if (move_name(move) == token) return move;
    }
    throw std::runtime_error("bad FTO move token: " + token);
}

FtoState FtoState::solved() {
    FtoState state;
    for (int i = 0; i < kNumVertices; ++i) {
        state.vertex_perm[i] = static_cast<uint8_t>(i);
        state.vertex_ori[i] = 0;
    }
    for (int i = 0; i < kNumEdges; ++i) {
        state.edge_perm[i] = static_cast<uint8_t>(i);
    }
    const auto& centers = center_positions();
    for (int i = 0; i < kNumCenters; ++i) {
        state.center_color[i] = centers[i].face;
    }
    return state;
}

bool FtoState::is_solved() const {
    return *this == FtoState::solved();
}

bool FtoState::operator==(const FtoState& other) const {
    return vertex_perm == other.vertex_perm &&
           vertex_ori == other.vertex_ori &&
           edge_perm == other.edge_perm &&
           center_color == other.center_color;
}

void apply_move(FtoState& state, Move move) {
    const MoveTables& tables = move_tables();
    const int mi = move_index(move);
    FtoState old = state;

    for (int src = 0; src < kNumVertices; ++src) {
        const int dst = tables.vertex_dst[mi][src];
        state.vertex_perm[dst] = old.vertex_perm[src];
        state.vertex_ori[dst] = static_cast<uint8_t>(
            (old.vertex_ori[src] + tables.vertex_ori_delta[mi][src]) & 3);
    }

    for (int src = 0; src < kNumEdges; ++src) {
        state.edge_perm[tables.edge_dst[mi][src]] = old.edge_perm[src];
    }

    for (int src = 0; src < kNumCenters; ++src) {
        state.center_color[tables.center_dst[mi][src]] = old.center_color[src];
    }
}

FtoState moved(FtoState state, Move move) {
    apply_move(state, move);
    return state;
}

} // namespace fto
