// Native 60-site short anchors. This search may miss witnesses. Its output
// contains complete words from a key, suitable for independent Lean replay.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using U = uint32_t;
using W = uint64_t;
using Byte = uint8_t;
template <size_t N> using Bytes = std::array<Byte, N>;
using State = Bytes<60>;
using Ring = Bytes<24>;
using Corner = Bytes<24>;
using Colours = Bytes<12>;
constexpr U C = 11520, H = 81 * C, A = 0x2727, B = 65535 ^ A, M = 369600;
struct Hash {
    template <size_t N> size_t operator()(const Bytes<N> &v) const {
        W x = 0;
        for (auto b : v)
            x = x * 257 + b;
        return x ^ (x >> 32);
    }
};
void require(bool ok) {
    if (!ok)
        throw std::runtime_error("key search invariant");
}
template <class T> void load(std::ifstream &f, T &x) {
    require(bool(f.read(reinterpret_cast<char *>(&x), sizeof(x))));
}
struct Sym {
    State p, c;
    Bytes<16> m;
    Byte frame;
};
static_assert(sizeof(Sym) == 137);
State solved, moves[16], frames[12], base[27];
Ring sites;
Colours bs;
Sym syms[288];
struct Image {
    uint16_t sym;
    Byte k, d;
};
struct Node {
    std::array<U, 16> next{};
    U valid = 0;
    std::vector<Image> images;
};
std::vector<Node> graph;
std::vector<U> fixers;
std::array<U, 17> allowed;
inline U bit(U &a) {
    U i = __builtin_ctz(a);
    a &= a - 1;
    return i;
}
Ring ring(const State &x, U e = 0) {
    Ring y;
    for (U j = 0; j < 24; ++j) {
        U a = j / 3 % 4, t = e / (a == 0 ? 1 : a == 1 ? 3 : a == 2 ? 9 : 27);
        y[j] = x[sites[j / 3 * 3 + (j % 3 + t) % 3]];
    }
    return y;
}
void build_graph() {
    std::unordered_map<Ring, std::vector<Image>, Hash> targets;
    targets.reserve(450000);
    for (U k = 0; k < 27; ++k)
        for (U d = 0; d < 81; ++d) {
            auto x = ring(base[k], d);
            for (U g = 0; g < 288; ++g) {
                auto &a = syms[g];
                State inverse{}, y{};
                for (U j = 0; j < 60; ++j)
                    inverse[a.c[j]] = j;
                for (U j = 0; j < 24; ++j)
                    y[a.p[sites[j]]] = inverse[x[j]];
                targets[ring(y)].push_back({uint16_t(g), Byte(k), Byte(d)});
            }
        }
    require(targets.size() == 447120);
    std::unordered_map<Ring, U, Hash> seen;
    std::vector<Ring> q{ring(solved)};
    seen[q[0]] = 0;
    for (U i = 0; i < q.size(); ++i) {
        State s{};
        for (U j = 0; j < 24; ++j)
            s[sites[j]] = q[i][j];
        Node n;
        n.images = targets.at(q[i]);
        for (U m = 0; m < 16; ++m) {
            Ring t;
            for (U j = 0; j < 24; ++j)
                t[j] = s[moves[m][sites[j]]];
            if (!targets.count(t))
                continue;
            auto [it, newEntry] = seen.emplace(t, q.size());
            if (newEntry)
                q.push_back(t);
            n.valid |= 1u << m;
            n.next[m] = it->second;
        }
        require((n.valid & A) == A);
        graph.push_back(std::move(n));
    }
    require(graph.size() == 37260);
    for (U g = 0; g < 288; ++g)
        if (!syms[g].frame)
            fixers.push_back(g);
    require(fixers.size() == 24);
    for (U i = 0; i <= 16; ++i)
        for (U j = 0; j < 16; ++j) {
            bool allow = true;
            if (i < 16) {
                if (i % 8 == j % 8)
                    allow = false;
                if ((B >> j) & 1) {
                    bool commute = true;
                    for (U k = 0; k < 60; ++k)
                        commute &= moves[i][moves[j][k]] == moves[j][moves[i][k]];
                    if (commute)
                        allow = false;
                }
            }
            if (allow)
                allowed[i] |= 1u << j;
        }
}
struct Tree {
    U first = 0, children = 0, accept = B;
    W word = 0;
};
std::vector<Tree> tree(H);
std::vector<Corner> corners;
std::vector<std::array<uint16_t, 16>> cn;
std::vector<Colours> inverseB, bn(16), perms;
std::vector<std::array<uint16_t, 288>> symC(C);
std::vector<U> nodeOf(H, ~0u);
U stepEdge(U e, U m) {
    U p = 1u;
    for (U i = 0; i < m % 8; i++)
        if (A >> i & 1)
            p *= 3;
    U d = e / p % 3;
    return e - d * p + ((d + 1 + m / 8) % 3) * p;
}
void build_shifts() {
    std::unordered_map<Corner, U, Hash> id;
    Corner x;
    std::copy_n(solved.begin(), 24, x.begin());
    corners.push_back(x);
    id[x] = 0;
    Colours start;
    for (U j = 0; j < 12; ++j)
        start[j] = j;
    perms = {start};
    for (U m = 0; m < 16; ++m)
        for (U j = 0; j < 12; ++j) {
            bn[m][j] = std::find(bs.begin(), bs.end(), moves[m][bs[j]]) - bs.begin();
            require(bn[m][j] < 12);
        }
    for (U i = 0; i < corners.size(); ++i) {
        for (U v = A; v;) {
            U m = bit(v);
            Corner t;
            Colours b;
            for (U j = 0; j < 24; ++j)
                t[j] = corners[i][moves[m][j]];
            for (U j = 0; j < 12; ++j)
                b[j] = perms[i][bn[m][j]];
            auto [it, ok] = id.emplace(t, corners.size());
            if (ok) {
                corners.push_back(t);
                perms.push_back(b);
            }
            require(perms[it->second] == b);
        }
    }
    require(corners.size() == C);
    cn.resize(C);
    inverseB.resize(C);
    for (U i = 0; i < C; ++i) {
        for (U j = 0; j < 12; ++j)
            inverseB[i][perms[i][j]] = j;
        for (U m = 0; m < 16; ++m) {
            Corner t;
            for (U j = 0; j < 24; ++j)
                t[j] = corners[i][moves[m][j]];
            cn[i][m] = id.at(t);
        }
        for (U g = 0; g < 288; ++g) {
            Corner t;
            for (U j = 0; j < 24; ++j)
                t[j] = syms[g].c[corners[i][syms[g].p[j]]];
            symC[i][g] = id.at(t);
        }
    }
    std::vector<U> q{0};
    tree[0].word = 1;
    nodeOf[0] = 0;
    for (U i = 0; i < q.size(); ++i) {
        U x = q[i];
        auto &t = tree[i];
        t.first = q.size();
        for (U v = A; v;) {
            U m = bit(v), z = 81 * cn[x / 81][m] + stepEdge(x % 81, m);
            if (nodeOf[z] != ~0u) {
                if (__builtin_clzll(tree[nodeOf[z]].word) > __builtin_clzll(t.word))
                    t.accept &= allowed[m];
                continue;
            }
            nodeOf[z] = q.size();
            tree[q.size()].word = (t.word << 4) | m;
            q.push_back(z);
            t.children |= 1u << m;
        }
        t.accept |= t.children;
    }
    require(q.size() == H && tree.back().word >> 44 == 1);
}
struct Word {
    W shift, solve;
    Byte frame;
};
std::array<std::unordered_map<Colours, Word, Hash>, 27> cert;
U top = 11, lo = 1, hi = 11;
W hits[15] = {};
State applyWord(State s, W w);
#include "native_returns.hpp"
#include "key_tails.hpp"
#include "key_thirteen.hpp"
void hit(U r, U c, const Colours &b, U d, W raw) {
    ++hits[d];
    if (thirteen::active && d != top)
        return;
    for (auto a : graph[r].images) {
        if (a.k < lo || a.k > hi)
            continue;
        const auto &g = syms[a.sym];
        U t = symC[c][a.sym];
        Colours y;
        for (U j = 0; j < 12; ++j) {
            auto s = g.p[bs[inverseB[t][j]]];
            y[j] = g.c[b[s < 51 ? s - 45 : s - 48]];
        }
        if (thirteen::active) {
            thirteen::visit(a.k, y, t, a.d, g, raw);
            continue;
        }
        if (tailMode) {
            if (d >= 12)
                checkTail(a.k, y, t, a.d, g, d, raw);
            continue;
        }
        auto &entry = cert[a.k][y];
        if (entry.solve && entry.solve < (W(1) << (4 * (d + 1))))
            continue;
        W sol = 1, w = raw;
        for (U i = 0; i < d; ++i, w >>= 4)
            sol = (sol << 4) | (g.m[w & 15] ^ 8);
        entry = {tree[nodeOf[81 * t + a.d]].word, sol, g.frame};
    }
}
U jumpLimit = 0;
// With returns enabled, search just the extra paths. At a first return
// both endpoints of the word are B moves, so the A subtree restarts.
void walk(U r, U c, const Colours &b, U node, U last, U d, U stab, W raw, bool used) {
    if ((used || !jumpLimit) && (!d || (B >> last & 1)))
        hit(r, c, b, d, raw);
    if (d == top)
        return;
    if (jumpLimit && d + 3 <= top) {
        native_returns::iterate(r, std::min(jumpLimit, top - d), [&](U dst, U n, W word) {
            U first = word >> (4 * (n - 1));
            if (!(allowed[last] >> first & 1))
                return;
            U nc = c;
            Colours y = b;
            for (U i = n; i; --i) {
                U m = (word >> (4 * (i - 1))) & 15;
                nc = cn[nc][m];
                Colours z = y;
                for (U j = 0; j < 12; ++j)
                    y[j] = z[bn[m][j]];
            }
            walk(dst, nc, y, 0, word & 15, d + n, 0, (raw << (4 * n)) | word, true);
        });
    }
    if (jumpLimit && !used && d + 3 >= top)
        return;
    auto &t = tree[node];
    U choices = t.accept & graph[r].valid & allowed[last];
    if (d + 1 == top)
        choices &= B;
    while (choices) {
        U m = bit(choices), next = 0;
        for (U rem = stab; rem;) {
            U i = bit(rem), n = syms[fixers[i]].m[m];
            if (n == m)
                next |= 1u << i;
            else
                choices &= ~(1u << n);
        }
        U nr = graph[r].next[m], nn = 0;
        if (A >> m & 1) {
            if (d + 2 == top && !(graph[nr].valid & B))
                continue;
            nn = t.first + __builtin_popcount(t.children & ((1u << m) - 1));
        }
        Colours y;
        for (U j = 0; j < 12; ++j)
            y[j] = b[bn[m][j]];
        walk(nr, cn[c][m], y, nn, m, d + 1, next, (raw << 4) | m, used);
    }
}
State applyWord(State s, W w) {
    W tag = 1;
    while (w > 1) {
        tag = (tag << 4) | (w & 15);
        w >>= 4;
    }
    require(w == 1);
    for (; tag > 1; tag >>= 4) {
        auto x = s;
        for (U i = 0; i < 60; ++i)
            s[i] = x[moves[tag & 15][i]];
    }
    return s;
}
int main(int argc, char **argv) {
    if (argc > 1)
        top = std::stoul(argv[1]);
    if (argc > 3) {
        lo = std::stoul(argv[2]);
        hi = std::stoul(argv[3]);
    }
    tailMode = argc > 4 && std::string(argv[4]) == "--tails";
    thirteen::extend = argc > 4 && std::string(argv[4]) == "--new14";
    thirteen::active = thirteen::extend || (argc > 4 && std::string(argv[4]) == "--new13");
    if (argc == 6 && (tailMode || thirteen::active || std::string(argv[4]) == "--returns")) {
        jumpLimit = std::stoul(argv[5]);
        require(jumpLimit >= 3 && jumpLimit <= 8);
    }
    require(argc <= 4 || (argc == 5 && (tailMode || thirteen::active)) || jumpLimit);
    require((thirteen::active ? top == (thirteen::extend ? 14u : 13u)
             : tailMode       ? top >= 12 && top <= 14
                              : top <= 12) &&
            lo <= hi && hi <= 26);
    std::ifstream in("native-key.bin", std::ios::binary);
    load(in, solved);
    load(in, moves);
    load(in, frames);
    load(in, sites);
    load(in, bs);
    load(in, base);
    load(in, syms);
    require(in.peek() == EOF);
    build_graph();
    build_shifts();
    if (jumpLimit)
        native_returns::build(jumpLimit);
    std::cout << "patterns " << graph.size() << " corners " << corners.size() << " shifts "
              << tree.size() << std::endl;
    if (tailMode)
        prepareTails();
    if (thirteen::active) {
        prepareMetric();
        thirteen::prepare();
    }
    Colours start;
    for (U j = 0; j < 12; ++j)
        start[j] = solved[bs[j]];
    // Both intersection modes include ordinary and return-containing paths.
    walk(0, 0, start, 0, 16, 0, (1u << 24) - 1, 1, tailMode || thirteen::active);
    std::cout << "terminal prefixes";
    for (U i = 0; i <= top; ++i)
        std::cout << " " << hits[i];
    std::cout << std::endl;
    if (thirteen::active) {
        thirteen::report();
        return 0;
    }
    if (tailMode) {
        reportTails();
        return 0;
    }
    W total = 0;
    for (U k = lo; k <= hi; ++k) {
        std::string prefix = jumpLimit ? "ret" + std::to_string(jumpLimit) + "-" : "";
        std::ofstream out(prefix + "key" + std::to_string(k) + "-" + std::to_string(top) + ".bin",
                          std::ios::binary);
        std::vector<Colours> keys;
        for (auto &x : cert[k])
            keys.push_back(x.first);
        std::sort(keys.begin(), keys.end());
        for (auto &b : keys) {
            auto v = cert[k].at(b);
            State s = base[k];
            std::copy_n(solved.begin(), 24, s.begin());
            for (U j = 0; j < 12; ++j)
                s[bs[j]] = b[j];
            require(applyWord(applyWord(s, v.shift), v.solve) == frames[v.frame]);
            out.write((char *)b.data(), 12);
            out.write((char *)&v.shift, 8);
            out.write((char *)&v.solve, 8);
            out.put(v.frame);
        }
        require(bool(out) && keys.size() <= M);
        std::cout << "ring " << k << " distinct keys " << keys.size() << std::endl;
        total += keys.size();
    }
    std::cout << "keys " << total << " shifts " << total * H << std::endl;
    return 0;
}
