// CPU search for a sparse BRF1 frontier. The output uses the same
// ordered traces as repair.cu. Validate with anchors --repair-replay.
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include <chrono>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <omp.h>
#include <set>
#include <string>
#define ORBIT_LEN 10
#include "repair_returns.hpp"
namespace {
constexpr W absent = ~W(0);
struct Node {
    U b, c;
};
static_assert(sizeof(Node) == 8);

// A detour may use short returns anywhere, and one optional long return.
// Append only the used nibbles after renaming. The unpruned unrestricted
// choice of moves at a return can duplicate words and does not affect hits.
template <bool leap>
W findPath(const Probe &a, State x, U last, U remaining, U spent, U fuel, W prefix, W &calls) {
    if (!remaining) {
        if (a.hit(x, fuel, calls))
            return prefix | (W(x.q) << 48);
        return absent;
    }
    U p = PAT + 58 * x.q;
    U allowed = a.t[p + 25 + last];
    if (remaining == 1)
        allowed &= a.t[1];
    for (; allowed; allowed &= allowed - 1) {
        U m = __builtin_ctz(allowed), q = a.t[p + 42 + m] & 65535;
        W ans = findPath<leap>(a, a.step(x, m, q), m, remaining - 1, spent + 1, fuel,
                               prefix | (W(m) << (4 * spent)), calls);
        if (ans != absent)
            return ans;
    }
    if (remaining >= 3)
        for (auto j : a.jumps[x.q]) {
            if (j.d > remaining)
                break;
            State y = x;
            for (U i = 0; i < j.d; ++i)
                y = a.step(y, (j.code >> (4 * i)) & 15, j.dst);
            W ans = findPath<leap>(a, y, (j.code >> (4 * j.d - 4)) & 15, remaining - j.d,
                                   spent + j.d, fuel, prefix | (W(j.code) << (4 * spent)), calls);
            if (ans != absent)
                return ans;
        }
    if constexpr (leap) {
        if (remaining >= 6) {
            U code = a.t[extra::CODE + x.q], r = extra::longRow(code);
            for (U u = a.t[extra::OFF + r]; u < a.t[extra::OFF + r + 1]; ++u) {
                auto j = extra::liftedJump(a.t.data(), code, u);
                if (j.len > remaining)
                    break;
                j.word &= (W(1) << (4 * j.len)) - 1;
                State y = x;
                for (U i = 0; i < j.len; ++i)
                    y = a.step(y, (j.word >> (4 * i)) & 15, j.q);
                W ans =
                    findPath<false>(a, y, j.word >> (4 * j.len - 4), remaining - j.len,
                                    spent + j.len, fuel, prefix | (j.word << (4 * spent)), calls);
                if (ans != absent)
                    return ans;
            }
        }
    }
    return absent;
}
struct Part {
    U q, start;
    std::vector<Node> rows;
};
} // namespace
#ifndef LABEL_REPAIR_LIBRARY
int main(int argc, char **argv) {
    if (argc != 7) {
        std::cerr << "label_repair words.bin input.brf lo hi output.brf paths.bin\n";
        return 2;
    }
    U lo = std::stoul(argv[3]), hi = std::stoul(argv[4]);
    check(lo <= hi && hi <= 11);
    auto start = std::chrono::steady_clock::now();
    Probe a(argv[1], hi >= 3);
    if (hi >= 6)
        extra::loadLong(a.t);
    In file(argv[2]);
    U head[6];
    file.read(head, 6);
    check(head[0] == 0x31465242 && head[1] < 27 && head[2] < head[3] && head[3] <= M &&
          head[4] == 22);
    U size = head[5], seen = 0;
    std::array<Part, 81> parts;
    std::set<U> unique;
    for (auto &p : parts) {
        U q = p.q = file.word(), n = file.word();
        check(q < Q && a.t[PAT + 58 * q] >> 8 == head[1] && unique.insert(q).second &&
              n <= size - seen);
        p.start = seen;
        seen += n;
        p.rows.resize(n);
        file.read(p.rows.data(), n);
        W previous = 0;
        for (auto row : p.rows) {
            check(row.b < (1u << 24) && row.c < C);
            U v = a.t[RANK + row.b];
            check(v >= head[2] && v < head[3] && a.bMap[v] == row.b);
            W code = W(v) * C + row.c + 1;
            check(code > previous);
            previous = code;
        }
    }
    file.end();
    check(seen == size);
    std::cout << "shape " << head[1] << " from " << lo << " through " << hi << " rows " << size
              << std::endl;
    std::vector<W> plans(size, absent);
    std::vector<std::vector<U>> left(81);
    for (U e = 0; e < 81; ++e) {
        left[e].resize(parts[e].rows.size());
        std::iota(left[e].begin(), left[e].end(), 0u);
    }
    for (U d = lo; d <= hi && seen; ++d) {
        W calls = 0;
        U misses = 0;
        for (U e = 0; e < 81; ++e) {
            const auto &p = parts[e];
            auto &rows = left[e];
            if (rows.empty())
                continue;
            int chunk = rows.size() < 4096 ? 1 : 32;
#pragma omp parallel for schedule(dynamic, chunk) reduction(+ : calls)
            for (U k = 0; k < rows.size(); ++k) {
                U i = rows[k];
                auto row = p.rows[i];
                State x{p.q, row.c, row.b};
                W ans = d >= 6 ? findPath<true>(a, x, 16, d, 0, 22 - d, 0, calls)
                               : findPath<false>(a, x, 16, d, 0, 22 - d, 0, calls);
                if (ans != absent) {
                    check((ans >> 48) < Q && ((ans & ((W(1) << 48) - 1)) >> (4 * d)) == 0);
                    plans[p.start + i] = ans | (W(d) << 44);
                }
            }
            U n = 0;
            for (U i : rows)
                if (plans[p.start + i] == absent)
                    rows[n++] = i;
            rows.resize(n);
            misses += n;
        }
        std::cout << "depth " << d << " covered " << seen - misses << " open " << misses
                  << " probes " << calls << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                  << std::endl;
        seen = misses;
    }
    FILE *out = fopen(argv[5], "wbx");
    check(out);
    head[5] = seen;
    check(fwrite(head, 4, 6, out) == 6);
    for (U e = 0; e < 81; ++e) {
        U header[] = {parts[e].q, U(left[e].size())};
        check(fwrite(header, 4, 2, out) == 2);
        for (auto i : left[e])
            check(fwrite(&parts[e].rows[i], 8, 1, out) == 1);
    }
    check(!fclose(out));
    FILE *f = fopen(argv[6], "wbx");
    check(f);
    check(fwrite(plans.data(), 8, size, f) == size && !fclose(f));
}
#endif
