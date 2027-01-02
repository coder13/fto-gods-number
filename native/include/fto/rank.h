#pragma once

#include <array>
#include <cstdint>
#include <vector>

#include "fto/move.h"
#include "fto/state.h"

namespace fto {

constexpr uint32_t kRegularCenterOrbitCount = 369600u;
constexpr uint32_t kCenterMask3Count = 220u;

int permutation_parity(const uint8_t* values, int n);

uint64_t rank_edges_even_12(const std::array<uint8_t, kNumEdges>& edges);
std::array<uint8_t, kNumEdges> unrank_edges_even_12(uint64_t rank);

uint32_t rank_vertices_raw(const FtoState& state);
FtoState unrank_vertices_raw(uint32_t raw_rank);
uint16_t rank_vertices(const FtoState& state);
FtoState unrank_vertices(uint16_t rank);
size_t vertex_raw_count();
size_t vertex_canonical_count();

struct CenterOrbitInfo {
    std::array<uint8_t, 12> slots{};
};

const std::array<CenterOrbitInfo, 2>& center_orbits();
uint32_t rank_regular_centers_orbit(const std::array<uint8_t, 12>& colors);
std::array<uint8_t, 12> unrank_regular_centers_orbit(uint32_t rank);
uint32_t rank_center_mask3(uint16_t mask);
uint16_t unrank_center_mask3(uint32_t rank);
std::array<uint32_t, 2> rank_regular_centers(const FtoState& state);
void canonicalize_regular_centers(FtoState& state);

} // namespace fto
