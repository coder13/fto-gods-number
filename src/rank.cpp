#include "fto/rank.h"

#include <algorithm>
#include <array>
#include <map>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <vector>

namespace fto {

namespace {

constexpr std::array<uint64_t, 13> kFact = {{
    1ull,
    1ull,
    2ull,
    6ull,
    24ull,
    120ull,
    720ull,
    5040ull,
    40320ull,
    362880ull,
    3628800ull,
    39916800ull,
    479001600ull,
}};

uint64_t count_suffix_with_parity(int suffix_len, int parity) {
    if (suffix_len <= 1) return parity == 0 ? 1ull : 0ull;
    return kFact[suffix_len] / 2ull;
}

std::array<uint8_t, kNumEdges> nth_permutation(uint64_t rank) {
    std::array<uint8_t, kNumEdges> out{};
    std::vector<uint8_t> remaining(kNumEdges);
    std::iota(remaining.begin(), remaining.end(), uint8_t{0});
    for (int pos = 0; pos < kNumEdges; ++pos) {
        const uint64_t block = kFact[kNumEdges - 1 - pos];
        const uint64_t idx = rank / block;
        rank %= block;
        out[pos] = remaining[static_cast<size_t>(idx)];
        remaining.erase(remaining.begin() + static_cast<std::ptrdiff_t>(idx));
    }
    return out;
}

int vertex_orientation_parity_bit(const std::array<uint8_t, kNumVertices>& perm) {
    int base_sum = 0;
    for (int pos = 0; pos < kNumVertices; ++pos) {
        const bool same_side = (pos < 3) == (perm[pos] < 3);
        if (!same_side) ++base_sum;
    }
    return (base_sum / 2) & 1;
}

uint8_t expected_orientation_low_bit(int pos, int piece) {
    const bool same_side = (pos < 3) == (piece < 3);
    return same_side ? 0 : 1;
}

struct VertexTables {
    std::vector<FtoState> raw_states;
    std::unordered_map<uint32_t, uint32_t> code_to_raw_rank;
    std::vector<uint32_t> canonical_reps;
    std::unordered_map<uint32_t, uint16_t> rep_to_rank;
};

uint32_t encode_vertices(const FtoState& state) {
    uint32_t code = 0;
    for (int pos = 0; pos < kNumVertices; ++pos) {
        if (state.vertex_perm[pos] >= kNumVertices || state.vertex_ori[pos] >= 4) {
            throw std::runtime_error("bad vertex coordinate");
        }
        const uint32_t item = (static_cast<uint32_t>(state.vertex_perm[pos]) << 2) |
                              static_cast<uint32_t>(state.vertex_ori[pos]);
        code |= item << (pos * 5);
    }
    return code;
}

FtoState decode_vertices(uint32_t code) {
    FtoState state = FtoState::solved();
    std::array<bool, kNumVertices> seen{};
    for (int pos = 0; pos < kNumVertices; ++pos) {
        const uint32_t item = (code >> (pos * 5)) & 0x1Fu;
        const uint8_t piece = static_cast<uint8_t>(item >> 2);
        const uint8_t ori = static_cast<uint8_t>(item & 3u);
        if (piece >= kNumVertices || seen[piece]) {
            throw std::runtime_error("bad encoded vertex permutation");
        }
        seen[piece] = true;
        state.vertex_perm[pos] = piece;
        state.vertex_ori[pos] = ori;
    }
    return state;
}

std::vector<std::array<int, 3>> rotation_group() {
    std::vector<std::array<int, 3>> rotations;
    const std::array<int, 3> axes = {0, 1, 2};
    std::array<int, 3> perm = axes;
    const auto local_apply_rotation = [](Vec3 v, const std::array<int, 3>& rot) {
        const int in[3] = {v.x, v.y, v.z};
        int out[3] = {0, 0, 0};
        for (int dst = 0; dst < 3; ++dst) {
            const int encoded = rot[dst];
            const int sign = encoded < 0 ? -1 : 1;
            const int src = std::abs(encoded) - 1;
            out[dst] = sign * in[src];
        }
        return Vec3{out[0], out[1], out[2]};
    };
    const auto local_find_vertex = [](Vec3 target) {
        const auto& vv = vertex_vectors();
        for (int i = 0; i < kNumVertices; ++i) {
            if (vv[i].x == target.x && vv[i].y == target.y && vv[i].z == target.z) return i;
        }
        throw std::runtime_error("rotated vertex not found");
    };
    do {
        for (int sx : {-1, 1}) {
            for (int sy : {-1, 1}) {
                for (int sz : {-1, 1}) {
                    const int inv = ((perm[0] > perm[1]) + (perm[0] > perm[2]) + (perm[1] > perm[2])) & 1;
                    const int det = (inv ? -1 : 1) * sx * sy * sz;
                    if (det == 1) {
                        std::array<int, 3> rot{sx * (perm[0] + 1), sy * (perm[1] + 1), sz * (perm[2] + 1)};
                        std::array<uint8_t, kNumVertices> vertex_perm{};
                        for (int v = 0; v < kNumVertices; ++v) {
                            vertex_perm[v] = static_cast<uint8_t>(
                                local_find_vertex(local_apply_rotation(vertex_vectors()[v], rot)));
                        }
                        if (permutation_parity(vertex_perm.data(), kNumVertices) == 0) {
                            rotations.push_back(rot);
                        }
                    }
                }
            }
        }
    } while (std::next_permutation(perm.begin(), perm.end()));
    return rotations;
}

Vec3 apply_rotation(Vec3 v, const std::array<int, 3>& rot) {
    const int in[3] = {v.x, v.y, v.z};
    int out[3] = {0, 0, 0};
    for (int dst = 0; dst < 3; ++dst) {
        const int encoded = rot[dst];
        const int sign = encoded < 0 ? -1 : 1;
        const int src = std::abs(encoded) - 1;
        out[dst] = sign * in[src];
    }
    return Vec3{out[0], out[1], out[2]};
}

int find_vertex_for_rank(Vec3 target) {
    const auto& vv = vertex_vectors();
    for (int i = 0; i < kNumVertices; ++i) {
        if (vv[i].x == target.x && vv[i].y == target.y && vv[i].z == target.z) return i;
    }
    throw std::runtime_error("rotated vertex not found");
}

std::array<uint8_t, 4> rotated_slot_faces(int vertex, const std::array<int, 3>& rot) {
    const auto& fv = face_vectors();
    const auto& slots = vertex_face_slots();
    std::array<uint8_t, 4> out{};
    const int dst_vertex = find_vertex_for_rank(apply_rotation(vertex_vectors()[vertex], rot));
    const auto& dst_slots = slots[dst_vertex];
    for (int k = 0; k < 4; ++k) {
        const Vec3 rf = apply_rotation(fv[slots[vertex][k]], rot);
        int face_id = -1;
        for (int f = 0; f < kNumFaces; ++f) {
            if (fv[f].x == rf.x && fv[f].y == rf.y && fv[f].z == rf.z) {
                face_id = f;
                break;
            }
        }
        auto it = std::find(dst_slots.begin(), dst_slots.end(), face_id);
        if (it == dst_slots.end()) throw std::runtime_error("rotated slot not found");
        out[k] = static_cast<uint8_t>(it - dst_slots.begin());
    }
    return out;
}

FtoState rotate_vertices_only(const FtoState& state, const std::array<int, 3>& rot) {
    FtoState out = FtoState::solved();
    const auto& slot_faces = vertex_face_slots();
    for (int src_pos = 0; src_pos < kNumVertices; ++src_pos) {
        const int dst_pos = find_vertex_for_rank(apply_rotation(vertex_vectors()[src_pos], rot));
        const auto slot_map = rotated_slot_faces(src_pos, rot);

        const int src_piece = state.vertex_perm[src_pos];
        const int dst_piece_home = find_vertex_for_rank(apply_rotation(vertex_vectors()[src_piece], rot));

        std::array<uint8_t, 4> stickers{};
        for (int src_slot = 0; src_slot < 4; ++src_slot) {
            const uint8_t home_face = slot_faces[src_piece][(src_slot + 4 - state.vertex_ori[src_pos]) % 4];
            Vec3 rotated_face = apply_rotation(face_vectors()[home_face], rot);
            int rotated_face_id = -1;
            for (int f = 0; f < kNumFaces; ++f) {
                if (face_vectors()[f].x == rotated_face.x &&
                    face_vectors()[f].y == rotated_face.y &&
                    face_vectors()[f].z == rotated_face.z) {
                    rotated_face_id = f;
                    break;
                }
            }
            stickers[slot_map[src_slot]] = static_cast<uint8_t>(rotated_face_id);
        }

        int dst_ori = -1;
        for (int o = 0; o < 4; ++o) {
            bool ok = true;
            for (int k = 0; k < 4; ++k) {
                if (stickers[k] != slot_faces[dst_piece_home][(k + 4 - o) % 4]) {
                    ok = false;
                    break;
                }
            }
            if (ok) {
                dst_ori = o;
                break;
            }
        }
        if (dst_ori < 0) throw std::runtime_error("could not rotate vertex coordinate");
        out.vertex_perm[dst_pos] = static_cast<uint8_t>(dst_piece_home);
        out.vertex_ori[dst_pos] = static_cast<uint8_t>(dst_ori);
    }
    return out;
}

uint32_t canonical_vertex_rep(const FtoState& state) {
    bool found_fixed_orientation = false;
    uint32_t best = UINT32_MAX;
    for (const auto& rot : rotation_group()) {
        const FtoState rotated = rotate_vertices_only(state, rot);
        const uint32_t code = encode_vertices(rotated);
        if (rotated.vertex_perm[0] == 0 && rotated.vertex_ori[0] == 0) {
            found_fixed_orientation = true;
            best = std::min(best, code);
        } else if (!found_fixed_orientation) {
            best = std::min(best, code);
        }
    }
    return best;
}

const VertexTables& vertex_tables() {
    static const VertexTables tables = [] {
        VertexTables out;
        out.raw_states.reserve(23040);

        std::vector<size_t> queue;
        queue.reserve(23040);
        FtoState solved = FtoState::solved();
        out.code_to_raw_rank[encode_vertices(solved)] = 0;
        out.raw_states.push_back(solved);
        queue.push_back(0);

        for (size_t head = 0; head < queue.size(); ++head) {
            const FtoState cur = out.raw_states[queue[head]];
            for (int mi = 0; mi < kNumMoves; ++mi) {
                FtoState next = cur;
                apply_move(next, static_cast<Move>(mi));
                const uint32_t code = encode_vertices(next);
                if (out.code_to_raw_rank.find(code) == out.code_to_raw_rank.end()) {
                    const uint32_t raw_rank = static_cast<uint32_t>(out.raw_states.size());
                    out.code_to_raw_rank[code] = raw_rank;
                    out.raw_states.push_back(next);
                    queue.push_back(raw_rank);
                }
            }
        }

        std::vector<std::pair<uint8_t, uint8_t>> reference_keys;
        for (const FtoState& state : out.raw_states) {
            for (int pos = 0; pos < kNumVertices; ++pos) {
                if (state.vertex_perm[pos] == 0) {
                    std::pair<uint8_t, uint8_t> key{static_cast<uint8_t>(pos), state.vertex_ori[pos]};
                    if (std::find(reference_keys.begin(), reference_keys.end(), key) == reference_keys.end()) {
                        reference_keys.push_back(key);
                    }
                    break;
                }
            }
        }
        std::sort(reference_keys.begin(), reference_keys.end());
        if (reference_keys.size() != 12) {
            throw std::runtime_error("expected 12 vertex reference orientations");
        }

        std::array<std::vector<uint32_t>, 12> buckets;
        for (const FtoState& state : out.raw_states) {
            std::pair<uint8_t, uint8_t> key{};
            for (int pos = 0; pos < kNumVertices; ++pos) {
                if (state.vertex_perm[pos] == 0) {
                    key = {static_cast<uint8_t>(pos), state.vertex_ori[pos]};
                    break;
                }
            }
            const auto it = std::find(reference_keys.begin(), reference_keys.end(), key);
            const int bucket = static_cast<int>(it - reference_keys.begin());
            buckets[bucket].push_back(encode_vertices(state));
        }

        for (auto& bucket : buckets) {
            std::sort(bucket.begin(), bucket.end());
            if (bucket.size() != kCanonicalVertexCount) {
                throw std::runtime_error("vertex reference bucket is not size 960");
            }
        }

        out.canonical_reps = buckets[0];
        for (const auto& bucket : buckets) {
            for (uint16_t i = 0; i < bucket.size(); ++i) {
                out.rep_to_rank[bucket[i]] = i;
            }
        }
        return out;
    }();
    return tables;
}

uint64_t multinomial_count(const std::array<int, 4>& counts) {
    const int n = counts[0] + counts[1] + counts[2] + counts[3];
    uint64_t denom = 1;
    for (int c : counts) denom *= kFact[c];
    return kFact[n] / denom;
}

int choose_int(int n, int k) {
    if (k < 0 || k > n) return 0;
    if (k == 0 || k == n) return 1;
    int result = 1;
    for (int i = 1; i <= k; ++i) {
        result = result * (n - k + i) / i;
    }
    return result;
}

} // namespace

int permutation_parity(const uint8_t* values, int n) {
    int parity = 0;
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            if (values[i] > values[j]) parity ^= 1;
        }
    }
    return parity;
}

uint64_t rank_edges_even_12(const std::array<uint8_t, kNumEdges>& edges) {
    if (permutation_parity(edges.data(), kNumEdges) != 0) {
        throw std::runtime_error("edge permutation is odd; expected even coordinate");
    }

    std::vector<uint8_t> remaining(kNumEdges);
    std::iota(remaining.begin(), remaining.end(), uint8_t{0});
    uint64_t rank = 0;
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        auto it = std::find(remaining.begin(), remaining.end(), edges[pos]);
        if (it == remaining.end()) throw std::runtime_error("bad edge permutation");
        const int actual_idx = static_cast<int>(it - remaining.begin());
        const int suffix_len = kNumEdges - pos - 1;

        for (int idx = 0; idx < actual_idx; ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            rank += count_suffix_with_parity(suffix_len, needed_suffix_parity);
        }

        prefix_parity ^= (actual_idx & 1);
        remaining.erase(it);
    }

    return rank;
}

std::array<uint8_t, kNumEdges> unrank_edges_even_12(uint64_t rank) {
    if (rank >= kEvenEdgeCount) throw std::out_of_range("edge rank out of range");

    std::array<uint8_t, kNumEdges> out{};
    std::vector<uint8_t> remaining(kNumEdges);
    std::iota(remaining.begin(), remaining.end(), uint8_t{0});
    int prefix_parity = 0;

    for (int pos = 0; pos < kNumEdges; ++pos) {
        const int suffix_len = kNumEdges - pos - 1;
        for (int idx = 0; idx < static_cast<int>(remaining.size()); ++idx) {
            const int needed_suffix_parity = prefix_parity ^ (idx & 1);
            const uint64_t count = count_suffix_with_parity(suffix_len, needed_suffix_parity);
            if (rank >= count) {
                rank -= count;
                continue;
            }
            out[pos] = remaining[idx];
            prefix_parity ^= (idx & 1);
            remaining.erase(remaining.begin() + idx);
            break;
        }
    }

    return out;
}

uint32_t rank_vertices_raw(const FtoState& state) {
    const uint32_t code = encode_vertices(state);
    const auto& tables = vertex_tables();
    auto it = tables.code_to_raw_rank.find(code);
    if (it == tables.code_to_raw_rank.end()) {
        throw std::runtime_error("vertex state is not reachable");
    }
    return it->second;
}

FtoState unrank_vertices_raw(uint32_t raw_rank) {
    const auto& tables = vertex_tables();
    if (raw_rank >= tables.raw_states.size()) throw std::out_of_range("raw vertex rank out of range");
    return tables.raw_states[raw_rank];
}

uint16_t rank_vertices(const FtoState& state) {
    const uint32_t rep = encode_vertices(state);
    const auto& tables = vertex_tables();
    auto it = tables.rep_to_rank.find(rep);
    if (it == tables.rep_to_rank.end()) {
        throw std::runtime_error("canonical vertex representative missing");
    }
    return it->second;
}

FtoState unrank_vertices(uint16_t rank) {
    const auto& tables = vertex_tables();
    if (rank >= tables.canonical_reps.size()) throw std::out_of_range("vertex rank out of range");
    return decode_vertices(tables.canonical_reps[rank]);
}

size_t vertex_raw_count() {
    return vertex_tables().raw_states.size();
}

size_t vertex_canonical_count() {
    return vertex_tables().canonical_reps.size();
}

const std::array<CenterOrbitInfo, 2>& center_orbits() {
    static const std::array<CenterOrbitInfo, 2> orbits = [] {
        std::array<int, kNumCenters> comp{};
        comp.fill(-1);
        std::array<CenterOrbitInfo, 2> result{};
        int comp_count = 0;
        for (int start = 0; start < kNumCenters; ++start) {
            if (comp[start] >= 0) continue;
            if (comp_count >= 2) throw std::runtime_error("too many center orbits");
            std::vector<int> stack{start};
            comp[start] = comp_count;
            int n = 0;
            while (!stack.empty()) {
                int cur = stack.back();
                stack.pop_back();
                result[comp_count].slots[n++] = static_cast<uint8_t>(cur);
                for (int mi = 0; mi < kNumMoves; ++mi) {
                    const int dst = move_tables().center_dst[mi][cur];
                    if (comp[dst] < 0) {
                        comp[dst] = comp_count;
                        stack.push_back(dst);
                    }
                }
            }
            if (n != 12) throw std::runtime_error("center orbit is not size 12");
            std::sort(result[comp_count].slots.begin(), result[comp_count].slots.end());
            ++comp_count;
        }
        if (comp_count != 2) throw std::runtime_error("expected two center orbits");
        return result;
    }();
    return orbits;
}

uint32_t rank_regular_centers_orbit(const std::array<uint8_t, 12>& colors) {
    std::array<uint8_t, 12> sorted = colors;
    std::sort(sorted.begin(), sorted.end());
    std::array<uint8_t, 4> labels{};
    int label_count = 0;
    for (uint8_t c : sorted) {
        if (label_count == 0 || labels[label_count - 1] != c) {
            if (label_count >= 4) throw std::runtime_error("center orbit has too many colors");
            labels[label_count++] = c;
        }
    }
    if (label_count != 4) throw std::runtime_error("center orbit must contain four colors");

    std::array<int, 4> counts{0, 0, 0, 0};
    std::array<uint8_t, 12> compressed{};
    for (int i = 0; i < 12; ++i) {
        auto it = std::find(labels.begin(), labels.end(), colors[i]);
        const int label = static_cast<int>(it - labels.begin());
        compressed[i] = static_cast<uint8_t>(label);
        ++counts[label];
    }
    for (int c : counts) {
        if (c != 3) throw std::runtime_error("regular center orbit needs 3 of each color");
    }

    uint32_t rank = 0;
    for (int pos = 0; pos < 12; ++pos) {
        const int actual = compressed[pos];
        for (int v = 0; v < actual; ++v) {
            if (counts[v] == 0) continue;
            --counts[v];
            rank += static_cast<uint32_t>(multinomial_count(counts));
            ++counts[v];
        }
        --counts[actual];
    }
    return rank;
}

std::array<uint8_t, 12> unrank_regular_centers_orbit(uint32_t rank) {
    if (rank >= kRegularCenterOrbitCount) throw std::out_of_range("center orbit rank out of range");
    std::array<uint8_t, 12> out{};
    std::array<int, 4> counts{3, 3, 3, 3};
    for (int pos = 0; pos < 12; ++pos) {
        for (int v = 0; v < 4; ++v) {
            if (counts[v] == 0) continue;
            --counts[v];
            const uint32_t count = static_cast<uint32_t>(multinomial_count(counts));
            if (rank >= count) {
                rank -= count;
                ++counts[v];
                continue;
            }
            out[pos] = static_cast<uint8_t>(v);
            break;
        }
    }
    return out;
}

uint32_t rank_center_mask3(uint16_t mask) {
    if (mask >= (1u << 12)) throw std::out_of_range("center mask out of range");
    int remaining = 3;
    uint32_t rank = 0;
    for (int pos = 0; pos < 12; ++pos) {
        if ((mask & (uint16_t{1} << pos)) == 0) continue;
        if (remaining <= 0) throw std::runtime_error("center mask has too many bits");
        rank += static_cast<uint32_t>(choose_int(12 - pos - 1, remaining));
        --remaining;
    }
    if (remaining != 0) throw std::runtime_error("center mask must have exactly three bits");
    return rank;
}

uint16_t unrank_center_mask3(uint32_t rank) {
    if (rank >= kCenterMask3Count) throw std::out_of_range("center mask rank out of range");
    uint16_t mask = 0;
    int remaining = 3;
    for (int pos = 0; pos < 12 && remaining > 0; ++pos) {
        const uint32_t count_without = static_cast<uint32_t>(choose_int(12 - pos - 1, remaining));
        if (rank >= count_without) {
            rank -= count_without;
            mask |= static_cast<uint16_t>(uint16_t{1} << pos);
            --remaining;
        }
    }
    if (remaining != 0) throw std::runtime_error("could not unrank center mask");
    return mask;
}

std::array<uint32_t, 2> rank_regular_centers(const FtoState& state) {
    std::array<uint32_t, 2> ranks{};
    const auto& orbits = center_orbits();
    for (int o = 0; o < 2; ++o) {
        std::array<uint8_t, 12> colors{};
        for (int i = 0; i < 12; ++i) colors[i] = state.center_color[orbits[o].slots[i]];
        ranks[o] = rank_regular_centers_orbit(colors);
    }
    return ranks;
}

void canonicalize_regular_centers(FtoState& state) {
    std::array<int, kNumFaces> counts{};
    for (uint8_t color : state.center_color) {
        if (color >= kNumFaces) throw std::runtime_error("bad center color");
        ++counts[color];
    }
    for (int c : counts) {
        if (c != 3) throw std::runtime_error("regular FTO center colors must appear exactly three times");
    }
}

} // namespace fto
