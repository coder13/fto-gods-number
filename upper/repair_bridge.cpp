// Recover a missing ORW1 anchor for a specific key and shift using one
// ten-turn first return. Try a + 10 + b with a+b <= 6. The emitted word
// must be independently checked by anchors --repair-replay.
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include <map>
#include <set>
#include <string>
#define ORBIT_LEN 10
#include "repair_returns.hpp"

namespace {
// The orbit-10 partial table is only a source of guesses. Score all
// normalizations of a small BRF1 remainder, counting distinct input rows
// hit by a score. The candidate word is reconstructed independently below.
struct Request {
    U row, c, e;
};
using Candidate = std::pair<U, U>;
std::vector<Candidate> suggest(const Probe &a, const char *front, const char *partial,
                               bool common) {
    In f(front), p(partial);
    check(f.word() == 0x31465242);
    U ring = f.word(), lo = f.word(), hi = f.word(), budget = f.word(), count = f.word();
    check(ring < 27 && lo < hi && hi <= M && (budget == 21 || budget == 22) && count);
    std::map<U, std::vector<Request>> keys;
    std::set<U> groups;
    U row = 0;
    for (U i = 0; i < 81; ++i) {
        U q = f.word(), n = f.word(), base = PAT + 58 * q;
        check(q < Q && groups.insert(q).second && (a.t[base] >> 8) == ring && n <= count - row);
        for (U j = 0; j < n; ++j, ++row) {
            U b = f.word(), c = f.word();
            check(b < (1u << 24) && c < C);
            U v = a.t[RANK + b];
            check(v >= lo && v < hi && a.bMap[v] == b);
            for (U w = 1; w <= (a.t[base] & 255); ++w) {
                U z = a.t[base + w], g = z >> 8, e = z & 255;
                check(g < 24 && e < 81);
                keys[ring * M + a.t[SYM + g * M + v]].push_back({row, a.sym[c * 24 + g], e});
            }
        }
    }
    f.end();
    check(row == count && p.word() == 0x31545250 && p.word() == N && p.word() == 96);
    std::vector<Candidate> out;
    std::vector<bool> hit(count);
    U last = 0;
    while (p.f.peek() != EOF) {
        U k = p.word(), n = p.word(), scores[96];
        check(last <= k && k < N && n && n <= 96);
        last = k + 1;
        p.read(scores, n);
        auto entries = keys.find(k);
        if (entries == keys.end())
            continue;
        for (U j = 0; j < n; ++j) {
            U s = scores[j], h = s & 0xfffff, d = s >> 20;
            check(h < H && d >= 10 && d <= 16 && (!j || s > scores[j - 1]));
            U hits = 0, prev = count;
            for (auto r : entries->second) {
                if (prev == r.row ||
                    d + a.dist[81 * a.rel[(h % C) * C + r.c] + a.sub[r.e][h / C]] > budget)
                    continue;
                hit[r.row] = true;
                prev = r.row;
                ++hits;
            }
            if (hits && (!common || hits == count)) {
                out.emplace_back(k, s);
                if (!common)
                    std::cout << k << " " << s << " " << hits << "\n";
            }
        }
    }
    p.end();
    std::cerr << "rows " << count << " normalized keys " << keys.size() << " potential hits "
              << std::count(hit.begin(), hit.end(), true) << " candidates " << out.size()
              << std::endl;
    return out;
}

struct Path {
    State end;
    W word;
};
using Layer = std::vector<Path>;
struct Bridge {
    const Probe &a;
    std::vector<U> image, lift, offset, index;
    explicit Bridge(const Probe &p) : a(p), image(24 * Q, Q), lift(81 * Q, Q), offset(27 * Q + 1) {
        // For every relabelling and every symmetry invert the permutation
        // on configurations. Bucket ten-turn arcs by representative and end.
        const auto &t = a.t;
        for (U q = 0; q < Q; ++q) {
            for (U g = 0; g < 24; ++g) {
                auto &z = image[24 * t[extra::IMAGE + 24 * q + g] + g];
                check(z == Q);
                z = q;
            }
            for (U e = 0; e < 81; ++e) {
                auto &z = lift[81 * t[extra::LIFT + 81 * q + e] + e];
                check(z == Q);
                z = q;
            }
        }
        auto foreach = [&](auto take) {
            for (U r = 0; r < 27; ++r)
                for (U i = t[extra::OFF + r]; i < t[extra::OFF + r + 1]; ++i) {
                    U h = t[extra::JUMPS + 2 * i];
                    if (((h >> 16) & 15) == 10)
                        take(r * Q + (h & 65535), i);
                }
        };
        foreach ([&](U k, U) { ++offset[k + 1]; })
            ;
        for (U i = 1; i < offset.size(); ++i)
            offset[i] += offset[i - 1];
        index.resize(offset.back());
        auto pos = offset;
        foreach ([&](U k, U i) { index[pos[k]++] = i; })
            ;
    }
    State apply(State s, U q, W w, U d) const {
        for (U j = 0; j < d; ++j)
            s = a.step(s, (w >> (4 * j)) & 15, q);
        return s;
    }
    void paths(State x, U d, U n, W w, U last, Layer &out) const {
        if (n == d) {
            out.push_back({x, w});
            return;
        }
        auto extend = [&](U q, W u, U cost) {
            if (last != 16 && last / 2 == (u & 15) / 2)
                return;
            W word = u & ((W(1) << (4 * cost)) - 1);
            paths(apply(x, q, word, cost), d, n + cost, w | (word << (4 * n)),
                  (word >> (4 * cost - 4)) & 15, out);
        };
        for (U m = 0; m < 16; ++m) {
            U v = a.t[PAT + 58 * x.q + 42 + m] & 65535;
            if (v < Q)
                extend(v, m, 1);
        }
        for (auto j : a.jumps[x.q]) {
            if (j.d > d - n)
                break;
            extend(j.dst, j.code, j.d);
        }
        if (d - n == 6) {
            U code = a.t[extra::CODE + x.q], r = extra::longRow(code);
            for (U i = a.t[extra::OFF + r]; i < a.t[extra::OFF + r + 1]; ++i) {
                auto j = extra::liftedJump(a.t.data(), code, i);
                if (j.len != 6)
                    break;
                extend(j.q, j.word, j.len);
            }
        }
    }
    bool search(U key, U score) const {
        U h = score & 0xfffff, n = score >> 20;
        check(key < N && h < H && n >= 10 && n <= 16);
        U root = Q;
        for (U q = 0; q < Q; ++q) {
            U p = PAT + 58 * q;
            if ((a.t[p] >> 8) != key / M)
                continue;
            for (U j = 1; j <= (a.t[p] & 255); ++j) {
                U z = a.t[p + j], sym = z >> 8;
                if ((z & 255) != h / C)
                    continue;
                bool id = true;
                for (U k = 0; k < 16; ++k)
                    id &= a.t[3 + 16 * sym + k] == k;
                if (id) {
                    check(root == Q);
                    root = q;
                }
            }
        }
        check(root < Q);
        for (U d = 0; d <= n - 10; ++d) {
            Layer left, right;
            U b = n - 10 - d;
            paths({0, 0, a.t[2]}, d, 0, 0, 16, left);
            paths({root, h % C, a.bMap[key % M]}, b, 0, 0, 16, right);
            std::cerr << "split " << d << " + 10 + " << b << " sides " << left.size() << " "
                      << right.size() << std::endl;
            for (auto x : left) {
                U code = a.t[extra::CODE + x.end.q], s = (code >> 8) & 255, e = code & 255;
                for (auto y : right) {
                    U u = lift[81 * y.end.q + e], q = image[24 * u + s];
                    U k = extra::longRow(code) * Q + q;
                    for (U i = offset[k]; i < offset[k + 1]; ++i) {
                        auto j = extra::liftedJump(a.t.data(), code, index[i]);
                        check(j.q == y.end.q && j.len == 10);
                        State z = apply(x.end, j.q, j.word, 10);
                        if (z.c != y.end.c || z.b != y.end.b)
                            continue;
                        W word = 0;
                        auto append = [&](W code, U len) {
                            for (U m = 0; m < len; ++m)
                                word = 16 * word + ((code >> (4 * m)) & 15);
                        };
                        append(x.word, d);
                        append(j.word, 10);
                        for (U m = b; m > 0; --m)
                            word = 16 * word + (((y.word >> (4 * m - 4)) & 15) ^ 1);
                        std::cout << key << " " << score << " " << word << std::endl;
                        return true;
                    }
                }
            }
        }
        return false;
    }
};
} // namespace
int main(int argc, char **argv) {
    if (argc != 4 &&
        !(argc == 5 && (std::string(argv[2]) == "--find" || std::string(argv[2]) == "--suggest"))) {
        std::cerr << "bridge words.bin key score | bridge words.bin --find|--suggest final.brf "
                     "orbit10.partial\n";
        return 2;
    }
    Probe a(argv[1], true);
    std::vector<Candidate> candidates;
    if (argc == 5) {
        bool common = std::string(argv[2]) == "--find";
        candidates = suggest(a, argv[3], argv[4], common);
        if (!common)
            return 0;
        if (candidates.empty())
            return 1;
    } else
        candidates.emplace_back(std::stoul(argv[2]), std::stoul(argv[3]));
    extra::loadLong(a.t);
    Bridge search(a);
    for (auto [key, score] : candidates)
        if (search.search(key, score))
            return 0;
    return 1;
}
