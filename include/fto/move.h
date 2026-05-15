#pragma once

#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace fto {

enum class Move : uint8_t {
    R, L, U, D, F, B, BR, BL,
    Rp, Lp, Up, Dp, Fp, Bp, BRp, BLp
};

constexpr int kNumMoves = 16;
constexpr int kNumFaces = 8;
constexpr int kNumVertices = 6;
constexpr int kNumEdges = 12;
constexpr int kNumCenters = 24;
constexpr int kCanonicalVertexCount = 960;
constexpr uint64_t kEvenEdgeCount = 239500800ull;

struct Vec3 {
    int x = 0;
    int y = 0;
    int z = 0;
};

struct EdgePos {
    uint8_t a = 0;
    uint8_t b = 0;
};

struct CenterPos {
    uint8_t face = 0;
    uint8_t vertex = 0;
};

struct MoveTables {
    uint8_t vertex_dst[kNumMoves][kNumVertices]{};
    uint8_t vertex_ori_delta[kNumMoves][kNumVertices]{};
    uint8_t edge_dst[kNumMoves][kNumEdges]{};
    uint8_t center_dst[kNumMoves][kNumCenters]{};
};

const std::array<Vec3, kNumFaces>& face_vectors();
const std::array<Vec3, kNumVertices>& vertex_vectors();
const std::array<EdgePos, kNumEdges>& edge_positions();
const std::array<CenterPos, kNumCenters>& center_positions();
const std::array<std::array<uint8_t, 4>, kNumVertices>& vertex_face_slots();
const MoveTables& move_tables();

Move invert_move(Move move);
int move_index(Move move);
int move_face(Move move);
bool is_prime(Move move);
bool move_faces_commute(int face_a, int face_b);
bool moves_commute(Move a, Move b);
Move make_move(int face, bool prime);
std::string move_name(Move move);
Move parse_move_token(const std::string& token);

} // namespace fto
