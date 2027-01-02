// Turn the existing count file into an exact list of missing shifts.
// Every emitted row belongs to the selected ring and to the identity
// normalization of one of its 81 edge patterns. The other normalizations
// can be tested as zero-length repairs. Input files as for backfill.cpp.
#ifndef REPAIR_LIBRARY
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#endif
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <memory>
#include <numeric>
#include <set>
#include <utility>
namespace {
using Bits = __uint128_t;
constexpr Bits all = (Bits(1) << 81) - 1;
struct Pair {
    U b, c;
};
static_assert(sizeof(Pair) == 8);
struct Masks {
    std::vector<Bits> masks;
    Masks(const Probe &a) : masks(6 * H) {
        for (U b = 0; b < 81; ++b)
            for (U c = 0; c < C; ++c) {
                Bits layers[12]{};
                for (U e = 0; e < 81; ++e)
                    layers[a.dist[c * 81 + a.sub[e][b]]] |= Bits(1) << e;
                Bits live = all;
                for (U d = 0; d < 11; ++d) {
                    live &= ~layers[d];
                    if (d >= 5)
                        masks[(d - 5) * H + b * C + c] = live;
                }
            }
    }
    Bits missing(const Probe &a, U k, U c, U budget) const {
        Bits live = all;
        for (U i = a.offset[k]; i < a.offset[k + 1] && live; ++i) {
            U x = a.anchors[i], h = x & 0xfffff, d = budget - (x >> 20);
            if (d >= 11)
                return 0;
            live &= masks[(d - 5) * H + (h / C) * C + a.rel[(h % C) * C + c]];
        }
        return live;
    }
};
struct Counts {
    U n, s, l, d;
};
} // namespace
#ifndef REPAIR_LIBRARY
int main(int argc, char **argv) {
    if (argc != 8) {
        std::cerr << "usage: repair_front words.bin counts.bin budget ring first end output\n";
        return 2;
    }
    U budget = std::stoul(argv[3]), ring = std::stoul(argv[4]), first = std::stoul(argv[5]),
      end = std::stoul(argv[6]);
    check((budget == 21 || budget == 22) && ring < 27 && first < end && end <= M);
    Probe a(argv[1], false);
    Masks masks(a);
    In f(argv[2]);
    f.f.seekg(16ull * (ring * M + first));
    std::vector<Counts> counts(end - first);
    f.read(counts.data(), counts.size());
    U identity = 24;
    for (U g = 0; g < 24; ++g) {
        bool id = true;
        for (U m = 0; m < 16; ++m)
            id &= a.t[3 + 16 * g + m] == m;
        if (id) {
            check(identity == 24);
            identity = g;
        }
    }
    check(identity < 24);
    std::array<U, 81> patterns;
    patterns.fill(Q);
    for (U q = 0; q < Q; ++q) {
        U p = PAT + 58 * q;
        if ((a.t[p] >> 8) != ring)
            continue;
        for (U i = 1; i <= (a.t[p] & 255); ++i) {
            U z = a.t[p + i];
            if ((z >> 8) != identity)
                continue;
            U e = z & 255;
            check(e < 81 && patterns[e] == Q);
            patterns[e] = q;
        }
    }
    for (U e = 0; e < 81; ++e)
        check(patterns[e] < Q);
    for (U c = 0; c < C; ++c)
        check(a.sym[24 * c + identity] == c);
    for (U v = 0; v < M; ++v)
        check(a.t[SYM + identity * M + v] == v);
    W expected = 0, open = 0;
    for (auto row : counts) {
        check(row.n <= H);
        expected += row.n;
        open += row.n > 0;
    }
    std::cout << "ring " << ring << " keys [" << first << "," << end << ") budget " << budget
              << " partial or empty " << open << " expected shifts " << expected << std::endl;
    check(expected <= 250000000);
    // Optional full audit of the zero counts. Nonzero counts are always
    // verified one key at a time while generating the output.
    if (std::getenv("FTO_CHECK_ZERO")) {
        W checked = 0;
#pragma omp parallel for schedule(dynamic, 64) reduction(+ : checked)
        for (U v = first; v < end; ++v) {
            if (counts[v - first].n)
                continue;
            U k = ring * M + v;
            for (U c = 0; c < C; ++c)
                check(!masks.missing(a, k, c, budget));
            ++checked;
        }
        check(checked + open == end - first);
        std::cout << "verified complete keys " << checked << std::endl;
    }
    std::vector<std::vector<Pair>> out(81);
    for (auto &row : out)
        row.reserve(expected / 81 + 1024);
    W total = 0;
    for (U v = first; v < end; ++v) {
        Counts row = counts[v - first];
        if (!row.n)
            continue; // Complete keys rely on the full independent replay.
        U k = ring * M + v;
        W before = total;
        for (U c = 0; c < C; ++c) {
            for (Bits x = masks.missing(a, k, c, budget); x; x &= x - 1) {
                U e = W(x) ? __builtin_ctzll(W(x)) : 64 + __builtin_ctzll(W(x >> 64));
                out[e].push_back({a.bMap[v], c});
                ++total;
            }
        }
        check(total - before == row.n);
    }
    check(total == expected);
    FILE *g = fopen(argv[7], "wbx");
    check(g);
    U head[] = {0x31465242, ring, first, end, budget, U(total)};
    check(fwrite(head, 4, 6, g) == 6);
    for (U e = 0; e < 81; ++e) {
        U h[] = {patterns[e], U(out[e].size())};
        check(fwrite(h, 4, 2, g) == 2 && fwrite(out[e].data(), 8, h[1], g) == h[1]);
    }
    check(!fclose(g));
    std::cout << "matched " << total << " open shifts of " << W(end - first) * H << std::endl;
}
#endif
