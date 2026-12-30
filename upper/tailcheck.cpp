// Exact ten-move test for the length-11 elements of the alternate-face subgroup.
// From the repository root:
//   c++ -O3 -std=c++17 upper/tailcheck.cpp -o data/tailcheck
//   data/tailcheck lean/Fto/Data.lean
// Words print one hexadecimal digit per move, indexed as in Data.lean.
// The expected summary for each mode is "within10 0 of 32".
//
// Two separate experiments. "sites" keeps all sixty sites distinct, so its
// witnesses can replace subgroup words on any scramble, up to a free rotation.
// "colours" only asks for a word reaching the same ordinary state from solved.
// This weaker test cannot justify an arbitrary substitution in a solver.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
using Byte = std::uint8_t;
using Row = std::array<Byte, 60>;
using Word = std::vector<int>;
void check(bool ok) {
    if (!ok)
        throw std::runtime_error("tailcheck invariant failed");
}

struct Hash {
    std::size_t operator()(const Row &p) const {
        // Exact equality in the map always checks every byte.
        std::uint64_t h = 0;
        for (int i = 0; i < 60; ++i)
            h = 131 * h + p[i];
        return h;
    }
};
Row compose(const Row &p, const Row &q) {
    Row r;
    for (int i = 0; i < 60; ++i)
        r[i] = p[q[i]];
    return r;
}
Row inverse(const Row &p) {
    Row r{};
    for (int i = 0; i < 60; ++i) {
        check(p[i] < 60);
        r[p[i]] = i;
    }
    return r;
}
int nibble(char c) {
    if (c >= '0' && c <= '9')
        return c - '0';
    check(c >= 'a' && c <= 'f');
    return c - 'a' + 10;
}

struct Model {
    Row id, solved;
    std::array<Row, 16> move;
    std::array<Row, 12> frame;
    std::array<int, 24> orient;
    explicit Model(const char *path) {
        std::iota(id.begin(), id.end(), 0);
        std::ifstream f(path);
        check(bool(f));
        std::vector<Row> data;
        std::string line;
        while (std::getline(f, line)) {
            const auto n = line.find("0x");
            if (n == std::string::npos)
                continue;
            const std::string x = line.substr(n + 2, 120);
            check(x.size() == 120);
            Row p;
            for (int i = 0; i < 60; ++i)
                p[i] = 16 * nibble(x[118 - 2 * i]) + nibble(x[119 - 2 * i]);
            data.push_back(p);
        }
        check(data.size() == 29);
        solved = data[0];
        std::copy_n(data.begin() + 1, 16, move.begin());
        std::copy_n(data.begin() + 17, 12, frame.begin());
        orient.fill(-1);
        check(frame[0] == id);
        for (int m = 0; m < 16; ++m) {
            check(inverse(move[m]) == move[m ^ 8]);
            check(compose(move[m], move[m ^ 8]) == id);
        }
        for (int i = 0; i < 12; ++i) {
            const Row &r = frame[i];
            check(compose(r, inverse(r)) == id);
            check(r[0] < 24 && orient[r[0]] < 0);
            orient[r[0]] = i;
            for (const Row &t : frame)
                index(frame, compose(r, t));
            for (const Row &g : move)
                index(move, compose(compose(r, g), inverse(r)));
        }
        // The marked sticker lies in a twelve-element orbit. Its position
        // is recoverable even from ordinary colours via the entire corner.
        auto verifyCorners = [&](const Row &g) {
            for (int i = 0; i < 24; ++i) {
                check(g[i] < 24 && (orient[i] < 0) == (orient[g[i]] < 0));
                check(g[4 * (i / 4) + (i + 1) % 4] == 4 * (g[i] / 4) + (g[i] + 1) % 4);
            }
        };
        for (const Row &g : move)
            verifyCorners(g);
        for (const Row &r : frame)
            verifyCorners(r);
        for (int i = 0; i < 24; ++i)
            if (orient[i] >= 0) {
                int matches = 0;
                for (int j = 0; j < 24; ++j)
                    if (orient[j] >= 0) {
                        bool same = true;
                        for (int k = 0; k < 4; ++k)
                            same &= solved[4 * (i / 4) + (i + k) % 4] ==
                                    solved[4 * (j / 4) + (j + k) % 4];
                        matches += same;
                    }
                check(matches == 1);
            }
    }
    template <size_t N> static int index(const std::array<Row, N> &list, const Row &r) {
        auto i = std::find(list.begin(), list.end(), r);
        check(i != list.end());
        return int(i - list.begin());
    }
    int normalize(const Row &p) const {
        auto site = std::find(p.begin(), p.begin() + 24, 0) - p.begin();
        check(site < 24 && orient[site] >= 0);
        return orient[site];
    }
    Row play(const Word &w) const {
        Row p = id;
        for (int m : w)
            p = compose(p, move[m]);
        return p;
    }
};
struct Node {
    Row p;
    int parent;
    Byte m, d;
};
struct Ball {
    std::vector<Node> nodes;
    Ball(const Model &t, const Word &generators, int bound, size_t reserve) {
        nodes.reserve(reserve);
        nodes.push_back({t.id, -1, 0, 0});
        std::unordered_map<Row, int, Hash> seen;
        seen.reserve(reserve);
        seen.emplace(t.id, 0);
        for (size_t i = 0; i < nodes.size() && nodes[i].d < bound; ++i) {
            const Node n = nodes[i];
            for (int m : generators) {
                Row q = compose(n.p, t.move[m]);
                if (seen.emplace(q, int(nodes.size())).second)
                    nodes.push_back({q, int(i), Byte(m), Byte(1 + n.d)});
            }
        }
    }
    Word word(int i) const {
        Word w;
        for (; i; i = nodes[i].parent)
            w.push_back(nodes[i].m);
        std::reverse(w.begin(), w.end());
        return w;
    }
};
std::vector<Word> targets(const Model &t) {
    Ball h(t, {0, 1, 2, 5, 8, 9, 10, 13}, 12, 933120);
    check(h.nodes.size() == 933120 && h.nodes.back().d == 11);
    std::vector<Word> out;
    for (int i = 0; i < int(h.nodes.size()); ++i)
        if (h.nodes[i].d == 11)
            out.push_back(h.word(i));
    check(out.size() == 32);
    return out;
}
struct Answer {
    int distance = 11;
    Word word;
    int frame = -1;
};
// Store every prefix u of length <=5, normalized so that the marked
// corner sticker is in slot zero. Deduplication keeps a shortest word.
struct Search {
    const Model &t;
    const Ball &ball;
    Row labels;
    std::unordered_map<Row, int, Hash> table;
    Search(const Model &t, const Ball &ball, const Row &labels) : t(t), ball(ball), labels(labels) {
        table.reserve(ball.nodes.size());
        for (int i = 0; i < int(ball.nodes.size()); ++i) {
            const auto &p = ball.nodes[i].p;
            table.emplace(compose(labels, compose(p, t.frame[t.normalize(p)])), i);
        }
    }
    Answer find(const Row &target) const {
        Answer ans;
        for (int j = 0; j < int(ball.nodes.size()); ++j) {
            const Node &x = ball.nodes[j];
            if (x.d >= ans.distance)
                break;
            // Compare u U = target x V. Here U and V are the unique
            // rotations putting the same marked sticker in slot zero.
            const Row y = compose(target, x.p);
            const Row &v = t.frame[t.normalize(y)];
            auto hit = table.find(compose(labels, compose(y, v)));
            if (hit == table.end())
                continue;
            int i = hit->second;
            const Node &u = ball.nodes[i];
            if (u.d + x.d >= ans.distance)
                continue;
            // u = target x R, with R = V U^-1. Thus append R^-1 x^-1 R.
            // The frame group normalizes the move set, checked above.
            const Row r = compose(v, inverse(t.frame[t.normalize(u.p)]));
            Word w = ball.word(i);
            for (int k = j; k; k = ball.nodes[k].parent) {
                const Row &g = t.move[ball.nodes[k].m ^ 8];
                w.push_back(Model::index(t.move, compose(inverse(r), compose(g, r))));
            }
            check(w.size() == size_t(u.d + x.d));
            check(compose(labels, t.play(w)) == compose(labels, compose(target, r)));
            ans = {int(w.size()), w, Model::index(t.frame, r)};
        }
        // Conversely a <=10 word equal to target R splits as u z. Use
        // x = R z^-1 R^-1. It has length <=5 and u = target x R, so this
        // search examines the match. The same holds after applying labels.
        return ans;
    }
};
std::string spell(const Word &w) {
    std::string s;
    for (int m : w)
        s.push_back("0123456789abcdef"[m]);
    return s;
}
} // namespace
int main(int argc, char **argv) {
    check(argc == 2);
    Model t(argv[1]);
    std::cout << std::unitbuf;
    auto tail = targets(t);
    Word all(16);
    std::iota(all.begin(), all.end(), 0);
    Ball small(t, all, 5, 600000);
    std::cout << "radius5_full " << small.nodes.size() << " targets " << tail.size() << "\n";
    for (bool colours : {false, true}) {
        const char *mode = colours ? "colours" : "sites";
        Search s(t, small, colours ? t.solved : t.id);
        int hits = 0;
        std::cout << mode << " radius5_normalized " << s.table.size() << "\n";
        // All 12 frames should collapse to one target for a one-turn test.
        for (const auto &r : t.frame)
            check(s.find(compose(t.move[4], r)).distance == 1);
        // Positive control for a ten-turn word in a nontrivial frame.
        auto w = tail[0];
        w.pop_back();
        check(s.find(compose(t.play(w), t.frame[7])).distance <= 10);
        for (const auto &w : tail) {
            Answer ans = s.find(t.play(w));
            std::cout << mode << " target " << spell(w) << " distance " << ans.distance;
            if (ans.distance <= 10) {
                ++hits;
                std::cout << " frame " << ans.frame << " witness " << spell(ans.word);
            }
            std::cout << "\n";
        }
        std::cout << mode << " within10 " << hits << " of " << tail.size() << "\n";
    }
}
