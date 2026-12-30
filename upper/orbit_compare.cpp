// Run the GPU table decoder on the host and compare every edge lift
// against the original table. The two row orderings need not agree.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <tuple>
#include <vector>

using U = uint32_t;
using W = uint64_t;
constexpr U Q = 37260, WORDS = 0;
struct Jump {
    U cost, q;
    W word;
};
#define OK(x)                                                                                      \
    do {                                                                                           \
        if (!(x)) {                                                                                \
            fprintf(stderr, "check failed at %d: %s\n", __LINE__, #x);                             \
            exit(1);                                                                               \
        }                                                                                          \
    } while (0)
#define HD inline
#include "orbit_returns.cuh"

int main() {
    constexpr U limit = ORBIT_LEN >= 9 ? 8 : 7;
    std::vector<U> t(CODE);
    FILE *a = fopen("anchors.bin", "rb");
    OK(a && fread(t.data(), 4, 3 + 24 * 16, a) == 3 + 24 * 16 && !fclose(a));
    OK(t[0] == 0x414e4331);
    loadLong(t);

    FILE *f = fopen(limit == 7 ? "long-jumps.bin" : "eight-jumps.bin", "rb");
    U h[2];
    OK(f && fread(h, 4, 2, f) == 2 && h[0] == 0x46544f30 + limit);
    OK(h[1] == (limit == 7 ? 1985592u : 13949376u));
    std::vector<U> c(Q), l(81 * Q), off(461), old(2 * h[1]);
    for (auto p : {&c, &l, &off, &old})
        OK(fread(p->data(), 4, p->size(), f) == p->size());
    OK(fgetc(f) == EOF && !fclose(f));
    OK(off.front() == 0 && off.back() == h[1]);
    OK(std::equal(l.begin(), l.end(), t.begin() + LIFT));
    std::array<bool, 460> rows{};
    W count = 0;
    for (U q = 0; q < Q; ++q) {
        if (c[q] & 255)
            continue;
        U r = c[q] >> 8, code = t[CODE + q], row = longRow(code);
        OK(r < 460 && !rows[r] && off[r] <= off[r + 1] && off[r + 1] <= h[1]);
        rows[r] = true;
        std::array<U, 81> codes;
        for (U e = 0; e < 81; ++e) {
            U start = l[81 * q + e];
            OK(c[start] == (r << 8) + e);
            codes[e] = t[CODE + start];
            OK(codes[e] >> 8 == code >> 8);
        }
        // Match by length and move string, ignoring unused high nibbles.
        using Entry = std::tuple<U, U, U>;
        std::vector<Entry> before, after;
        for (U i = off[r]; i < off[r + 1]; ++i)
            before.emplace_back(old[2 * i] >> 16, old[2 * i + 1], old[2 * i] & 65535);
        for (U i = t[OFF + row]; i < t[OFF + row + 1]; ++i) {
            auto j = liftedJump(t.data(), code, i);
            if (j.cost > limit)
                break;
            after.emplace_back(j.cost, j.word & ((W(1) << (4 * j.cost)) - 1), i);
        }
        OK(before.size() == after.size());
        std::sort(before.begin(), before.end());
        std::sort(after.begin(), after.end());
        for (U k = 0; k < before.size(); ++k) {
            auto [n, w, dst] = before[k];
            auto [m, v, i] = after[k];
            OK(n == m && w == v && dst < Q);
            if (k)
                OK(n != std::get<0>(before[k - 1]) || w != std::get<1>(before[k - 1]));
            for (U e = 0; e < 81; ++e)
                OK(liftedJump(t.data(), codes[e], i).q == l[81 * dst + e]);
            count += 81;
        }
    }
    OK(count == W(h[1]) * 81 && std::all_of(rows.begin(), rows.end(), [](bool x) { return x; }));
    printf("table %u through %u rows 460 paths %u lifted destinations %llu identical\n", ORBIT_LEN,
           limit, h[1], (unsigned long long)count);
}
