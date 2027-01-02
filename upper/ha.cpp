// Class-A subgroup and right orbits in Chen's restricted trapezoid space.
// From repo root run
// c++ -std=c++17 -O3 -Inative/include upper/ha.cpp native/src/move.cpp -o data/ha && data/ha
// Rows "depth d" count canonical words ending in a B turn, not distinct
// positions. They test a possible strategy, not a bound on the full puzzle.
#include "fto/move.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>

namespace {
using namespace fto;
using Byte = uint8_t;
using Perm = std::array<Byte, 12>;
using Shape = std::array<Byte, 24>;
constexpr int a[] = {0, 1, 2, 5};
constexpr int b[] = {3, 4, 6, 7};
bool isA(int f) { return f == 0 || f == 1 || f == 2 || f == 5; }
void check(bool ok) {
    if (!ok)
        throw std::runtime_error("subgroup check failed");
}
template <size_t n>
std::array<Byte, n> compose(std::array<Byte, n> x, const std::array<Byte, n> &y) {
    std::array<Byte, n> z;
    for (size_t j = 0; j < n; ++j)
        z[j] = x[y[j]];
    return z;
}
template <size_t n> std::array<Byte, n> identity() {
    std::array<Byte, n> p;
    for (size_t j = 0; j < n; ++j)
        p[j] = Byte(j);
    return p;
}
struct Model {
    Perm cp[16], bp[16];
    Shape ae[16], start;
    Model() {
        const auto &mt = move_tables();
        const auto &centers = center_positions();
        const auto &slots = vertex_face_slots();
        std::array<int, 24> ai{}, bi{}, ci{};
        int na = 0, nb = 0;
        for (int j = 0; j < 24; ++j) {
            if (isA(centers[j].face)) {
                ai[j] = na;
                start[na++] = centers[j].face;
            } else {
                bi[j] = nb;
                int v = centers[j].vertex;
                for (int k = 0; k < 4; ++k)
                    if (slots[v][k] == centers[j].face)
                        ci[v * 4 + k] = nb;
                ++nb;
            }
        }
        check(na == 12 && nb == 12);
        for (int j = 0; j < 12; ++j) {
            int n = 0;
            for (int f : a)
                if (mt.edge_dst[f][j] != j) {
                    start[12 + j] = f;
                    n++;
                }
            check(n == 1);
        }
        for (int m = 0; m < 16; ++m) {
            for (int j = 0; j < 24; ++j) {
                int p = mt.center_dst[m][j];
                check(isA(centers[j].face) == isA(centers[p].face));
                if (isA(centers[j].face))
                    ae[m][ai[p]] = ai[j];
                else
                    bp[m][bi[p]] = bi[j];
                int v = j / 4;
                int d = 4 * mt.vertex_dst[m][v] + ((j + mt.vertex_ori_delta[m][v]) % 4);
                check(isA(slots[v][j % 4]) == isA(slots[d / 4][d % 4]));
                if (!isA(slots[v][j % 4]))
                    cp[m][ci[d]] = ci[j];
            }
            for (int j = 0; j < 12; ++j)
                ae[m][12 + mt.edge_dst[m][j]] = Byte(12 + j);
            if (isA(m % 8))
                check(cp[m] == bp[m]);
        }
    }
};

// Corner pullbacks form permutations of the twelve B corner stickers.
// The other twelve corner stickers follow with a one-slot offset. Each A
// generator has its own cyclic edge triple and cyclic A-centre triple.
// The four independent trits are low first in native face order R,L,U,B.
// See Fto.Algebra.sameRun for the site-by-site proof of this encoding.
void histogram(const Model &t) {
    std::vector<Perm> corners{identity<12>()};
    std::map<Perm, int> index{{corners[0], 0}};
    std::vector<std::array<int, 8>> next;
    for (size_t i = 0; i < corners.size(); ++i) {
        std::array<int, 8> row;
        for (int m = 0; m < 8; ++m) {
            auto p = compose(corners[i], t.cp[a[m % 4] + 8 * (m / 4)]);
            auto [j, added] = index.emplace(p, int(corners.size()));
            if (added)
                corners.push_back(p);
            row[m] = j->second;
        }
        next.push_back(row);
    }
    check(corners.size() == 11520);
    std::array<std::array<int, 8>, 81> turns;
    for (int e = 0; e < 81; ++e)
        for (int m = 0; m < 8; ++m) {
            constexpr int trit[] = {1, 3, 9, 27};
            int u = trit[m % 4], digit = e / u % 3;
            turns[e][m] = e + ((digit + 1 + m / 4) % 3 - digit) * u;
        }
    std::vector<int> queue{0};
    std::vector<int> d(81 * corners.size(), 99);
    d[0] = 0;
    for (size_t i = 0; i < queue.size(); ++i) {
        int v = queue[i];
        for (int m = 0; m < 8; ++m) {
            int j = next[v / 81][m] * 81 + turns[v % 81][m];
            if (d[j] == 99) {
                d[j] = d[v] + 1;
                queue.push_back(j);
            }
        }
    }
    check(queue.size() == 933120);
    std::map<int, int> hist, worst;
    for (int x : d)
        hist[x]++;
    Perm flip;
    for (int j = 0; j < 12; ++j) {
        const auto &center = center_positions();
        int v = center[3 * b[j / 3] + j % 3].vertex;
        for (int k = 0; k < 12; ++k)
            if (k != j && center[3 * b[k / 3] + k % 3].vertex == v)
                flip[j] = k;
    }
    for (size_t c = 0; c < corners.size(); ++c) {
        auto h = d.begin() + c * 81;
        int w = *std::max_element(h, h + 81);
        worst[w]++;
        check((w == 11) == (c == 0 || corners[c] == flip));
        check(compose(corners[c], flip) == compose(flip, corners[c]));
    }
    check(worst == std::map<int, int>{{8, 24}, {9, 10236}, {10, 1258}, {11, 2}});
    for (auto [k, n] : hist)
        std::cout << "subgroup depth " << k << " positions " << n << "\n";
    for (auto [k, n] : worst)
        std::cout << "worst " << k << " corners " << n << "\n";
}
bool allowed(const Model &t, const Shape &s, int m) {
    if (isA(m % 8))
        return true;
    for (int f : a) {
        int found[2] = {-1, -1};
        int moved = 0;
        for (int j = 0; j < 24; ++j)
            if (t.start[j] == f && t.ae[m][j] != j)
                ++moved;
        if (!moved)
            continue;
        check(moved == 3);
        for (int j = 0; j < 24; ++j)
            if (t.start[j] == f) {
                int &v = found[t.ae[m][j] != j];
                if (v == -1)
                    v = s[j];
                else if (v != s[j])
                    return false;
            }
    }
    return true;
}
// The restricted Chen move rule permits every A turn and a B turn only
// when the cut of every adjacent A hexagon has monochrome halves. A suffix
// of A turns leaves a state in the same H_A orbit. Opposite moves commute
// and the A face opposite a B cut cannot affect whether that cut is allowed.
// Count shortest-prefix candidates in the order B before opposite A, with
// no adjacent same-face turns. Includes the empty prefix. The final field
// is the sum of deficits against the orbit count per A-related shape family.
// Zero deficit alone provides no guarantee that every orbit is reached.
void countPaths(const Model &t) {
    std::vector<Shape> shapes{t.start};
    std::map<Shape, int> ids{{t.start, 0}};
    std::vector<std::array<int, 16>> edges;
    for (size_t i = 0; i < shapes.size(); ++i) {
        std::array<int, 16> row;
        for (int m = 0; m < 16; ++m) {
            if (!allowed(t, shapes[i], m)) {
                row[m] = -1;
                continue;
            }
            auto s = compose(shapes[i], t.ae[m]);
            auto [j, added] = ids.emplace(s, int(shapes.size()));
            if (added)
                shapes.push_back(s);
            row[m] = j->second;
        }
        edges.push_back(row);
    }
    std::cout << "trapezoid shapes " << shapes.size() << "\n";
    check(shapes.size() == 460);
    std::vector<int> label(460, -1), sizes;
    for (int j = 0; j < 460; ++j)
        if (label[j] < 0) {
            int k = int(sizes.size());
            std::vector<int> q{j};
            label[j] = k;
            for (size_t r = 0; r < q.size(); ++r)
                for (int f : a) {
                    int y = edges[q[r]][f];
                    check(y >= 0);
                    if (label[y] < 0) {
                        label[y] = k;
                        q.push_back(y);
                    }
                }
            sizes.push_back(int(q.size()));
        }
    std::cout << "shape classes " << sizes.size() << "\n";
    using U = uint64_t;
    using Paths = std::vector<std::array<U, 9>>;
    Paths counts(460);
    counts[0][8] = 1;
    std::vector<U> ends(sizes.size());
    ends[0] = 1;
    for (int depth = 1; depth <= 16; ++depth) {
        Paths plus(460);
        for (int x = 0; x < 460; ++x)
            for (int last = 0; last <= 8; ++last)
                if (counts[x][last]) {
                    for (int m = 0; m < 16; ++m) {
                        int f = m % 8, y = edges[x][m];
                        if (y < 0 || f == last)
                            continue;
                        if (last != 8 && isA(last) && move_faces_commute(last, f))
                            continue;
                        plus[y][f] += counts[x][last];
                        if (!isA(f))
                            ends[label[y]] += counts[x][last];
                    }
                }
        counts.swap(plus);
        U total = 0, mn = ~U(0), fail = 0;
        for (size_t i = 0; i < ends.size(); ++i) {
            total += ends[i];
            mn = std::min(mn, ends[i] / sizes[i]);
            if (ends[i] < 369600ULL * sizes[i])
                fail += 369600ULL * sizes[i] - ends[i];
        }
        std::cout << "prefix " << depth << " count " << total << " minimum per shape " << mn
                  << " deficit " << fail << "\n";
    }
}
} // namespace
int main() {
    Model t;
    histogram(t);
    countPaths(t);
}
