#pragma once

#include <array>
#include <cstdint>

#include "fto/move.h"

namespace fto {

struct FtoState {
    std::array<uint8_t, kNumVertices> vertex_perm{};
    std::array<uint8_t, kNumVertices> vertex_ori{};
    std::array<uint8_t, kNumEdges> edge_perm{};
    std::array<uint8_t, kNumCenters> center_color{};

    static FtoState solved();
    bool is_solved() const;
    bool operator==(const FtoState& other) const;
    bool operator!=(const FtoState& other) const { return !(*this == other); }
};

void apply_move(FtoState& state, Move move);
FtoState moved(FtoState state, Move move);

} // namespace fto
