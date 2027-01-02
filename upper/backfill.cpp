// Feasibility experiment: repair an ORW1 miss from the target side.
// Run in data/upper. Paths are in the moving pattern frame of device_tables.rs.
// Only the budget is tested. Results are not physical solution certificates.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using U = uint32_t;
using W = uint64_t;
namespace {
constexpr U Q = 37260, M = 369600, C = 11520, H = C * 81, N = 27 * M;
constexpr U PAT = 3 + 24 * 16 + 27 * 82 + 12 * 81, COR = PAT + 58 * Q, TREE = COR + C * 16,
            RANK = TREE + 2 * H, SYM = RANK + (1 << 24), END = SYM + 24 * M;
void check(bool ok) {
    if (!ok)
        throw std::runtime_error("failed check");
}
struct In {
    std::ifstream f;
    explicit In(const char *p) : f(p, std::ios::binary) {
        if (!f)
            throw std::runtime_error(p);
    }
    template <class T> void read(T *data, size_t n) {
        check(bool(f.read(reinterpret_cast<char *>(data), n * sizeof(T))));
    }
    U word() {
        U w;
        read(&w, 1);
        return w;
    }
    void end() { check(f.peek() == EOF && f.eof() && !f.bad()); }
};
struct State {
    U q, c, b;
};
struct Jump {
    uint16_t src, d, dst, pad;
    U code, high;
};
struct Probe {
    std::vector<U> t, anchors, offset, bMap;
    std::vector<uint16_t> rel, sym;
    std::vector<uint8_t> dist;
    std::vector<std::vector<Jump>> jumps;
    U sub[81][81]{};
    Probe(const char *trace, bool extras)
        : t(END), offset(N + 1), bMap(M), rel(C * C), sym(C * 24), dist(H), jumps(Q) {
        In a("anchors.bin"), r("relative.bin"), o(trace);
        a.read(t.data(), END);
        a.end();
        check(t[0] == 0x414e4331 && r.word() == 0x314c4552);
        r.read(sym.data(), sym.size());
        r.read(rel.data(), rel.size());
        r.read(dist.data(), H);
        r.end();
        U seen = 0;
        for (U b = 0; b < (1u << 24); ++b) {
            U v = t[RANK + b];
            if (v >= M)
                continue;
            // Some table versions use zero even for invalid multisets.
            U counts[4]{};
            for (U j = 0; j < 24; j += 2)
                ++counts[(b >> j) & 3];
            if (counts[0] == 3 && counts[1] == 3 && counts[2] == 3 && counts[3] == 3) {
                bMap[v] = b;
                ++seen;
            }
        }
        check(seen == M);
        for (U v = 0; v < M; ++v)
            check(t[RANK + bMap[v]] == v);
        for (U e = 0; e < 81; ++e)
            for (U b = 0; b < 81; ++b)
                for (U p = 1; p <= 27; p *= 3)
                    sub[e][b] += ((e / p % 3 + 3 - b / p % 3) % 3) * p;
        check(o.word() == 0x3157524f && o.word() == N && o.word() == 96 && o.word() == 16);
        anchors.reserve(160324319);
        for (U k = 0; k < N; ++k) {
            U n = o.word(), row[3 * 96];
            check(n <= 96);
            o.read(row, 3 * n);
            for (U j = 0; j < n; ++j) {
                U s = row[3 * j];
                check((s >> 20) <= 16 && (s & 0xfffff) < H && (!j || row[3 * j - 3] < s));
                anchors.push_back(s);
            }
            offset[k + 1] = anchors.size();
        }
        o.end();
        check(anchors.size() == 160324319);
        if (extras)
            for (U far = 0; far < 2; ++far) {
                In file(far ? "far5.bin" : "near5.bin");
                std::vector<Jump> rows(far ? 4443984 : 264384);
                file.read(rows.data(), rows.size());
                file.end();
                for (auto j : rows) {
                    check(j.src < Q && j.dst < Q && j.d >= 3 && j.d <= 5 && !j.high &&
                          !(j.code >> (4 * j.d)));
                    jumps[j.src].push_back(j);
                }
            }
        for (auto &row : jumps)
            std::sort(row.begin(), row.end(),
                      [](Jump a, Jump b) { return a.d < b.d || (a.d == b.d && a.code < b.code); });
    }
    State step(State s, U m, U q) const {
        U k = t[COR + s.c * 16 + m], i = (k >> 16) & 31, j = (k >> 21) & 31, l = k >> 26;
        U x = s.b >> i, y = s.b >> j, z = s.b >> l;
        U b = s.b ^ (((x ^ y) & 3) << i) ^ (((y ^ z) & 3) << j) ^ (((z ^ x) & 3) << l);
        return {q, k & 65535, b};
    }
    bool hit(State s, U fuel, W &tests) const {
        ++tests;
        U p = PAT + 58 * s.q, v = t[RANK + s.b], shape = t[p] >> 8;
        for (U way = 1; way <= (t[p] & 255); ++way) {
            U code = t[p + way], g = code >> 8, e = code & 255;
            U c = sym[s.c * 24 + g], key = shape * M + t[SYM + g * M + v];
            for (U a = offset[key]; a < offset[key + 1]; ++a) {
                U h = anchors[a] & 0xfffff, cost = anchors[a] >> 20;
                if (cost > fuel)
                    break;
                if (cost + dist[81 * rel[(h % C) * C + c] + sub[e][h / C]] <= fuel)
                    return true;
            }
        }
        return false;
    }
    // A trailing run of A turns can be absorbed in the exact subgroup distance.
    // Each probe tests one exact repair length. An unsuccessful probe has no
    // negative implication for the unrestricted puzzle.
    bool visit(State s, U last, U d, U fuel, W &tests) const {
        if (!d)
            return hit(s, fuel, tests);
        U p = PAT + 58 * s.q;
        U choices = t[p + 25 + last];
        if (d == 1)
            choices &= t[1];
        for (; choices; choices &= choices - 1) {
            U m = __builtin_ctz(choices), q = t[p + 42 + m] & 65535;
            check(q < Q);
            if (visit(step(s, m, q), m, d - 1, fuel, tests))
                return true;
        }
        if (d >= 3)
            for (auto j : jumps[s.q]) {
                if (j.d > d)
                    break;
                State x = s;
                for (U i = 0; i < j.d; ++i)
                    x = step(x, (j.code >> (4 * i)) & 15, j.dst);
                if (visit(x, (j.code >> (4 * (j.d - 1))) & 15, d - j.d, fuel, tests))
                    return true;
            }
        return false;
    }
};
#ifndef BACKFILL_LIBRARY
U pick(std::mt19937 &rng, U n) {
    W z;
    do
        z = rng();
    while (z >= (W(1) << 32) / n * n);
    return z % n;
}
#endif
} // namespace

#ifndef BACKFILL_LIBRARY
int main(int argc, char **argv) {
    if (argc != 7) {
        std::cerr << "usage: backfill words.bin count seed budget maxDepth extras(0/1)\n";
        return 2;
    }
    U n = std::stoul(argv[2]), seed = std::stoul(argv[3]), budget = std::stoul(argv[4]),
      maxDepth = std::stoul(argv[5]), extras = std::stoul(argv[6]);
    check(n && budget >= 18 && budget <= 23 && maxDepth <= 10 && extras <= 1);
    Probe a(argv[1], extras != 0);
    std::mt19937 rng(seed);
    std::vector<State> open;
    for (U i = 0; i < n; ++i)
        open.push_back({pick(rng, Q), pick(rng, C), a.bMap[pick(rng, M)]});
    std::cout << "sample " << n << " seed " << seed << " budget " << budget << " excursions "
              << extras << std::endl;
    W total = 0;
    for (U d = 0; d <= maxDepth; ++d) {
        W tests = 0;
        std::vector<State> rest;
        for (State s : open)
            if (!a.visit(s, 16, d, budget - d, tests))
                rest.push_back(s);
        total += tests;
        std::cout << "depth " << d << " solved " << open.size() - rest.size() << " open "
                  << rest.size() << " probes " << tests << " cumulative " << total << std::endl;
        open.swap(rest);
        if (open.empty())
            break;
    }
    for (U i = 0; i < std::min<size_t>(4, open.size()); ++i) {
        State s = open[i];
        std::cout << "example " << s.q << " " << s.c << " " << s.b << "\n";
    }
}
#endif
