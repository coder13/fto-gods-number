// Try a short prefix from a residual position, a shortest A-only bridge,
// then a known native solution. Only full, independently replayable words
// are emitted. Run from data/upper. No negative result is conclusive.
#define main native_search_entry
#include "key_search.cpp"
#undef main
#include <sstream>

namespace reverse_search {
struct Anchor {
    W solve;
    U disp, next;
};
std::vector<Anchor> anchors;
std::vector<U> ranks(1 << 24, ~0u), head(27 * M, ~0u);
std::unordered_map<Ring, U, Hash> vertex;
std::unordered_map<Corner, U, Hash> cornerId;
Bytes<16> undoMap[288];
U length(W w) { return (63 - __builtin_clzll(w)) / 4; }
U colourCode(Byte x) {
    switch (x) {
    case 39:
        return 0;
    case 40:
        return 1;
    case 42:
        return 2;
    case 43:
        return 3;
    default:
        throw std::runtime_error("invalid B colour");
    }
}
U index(U k, const Colours &b) {
    U code = 0;
    for (U i = 0; i < 12; ++i)
        code = 4 * code + colourCode(b[i]);
    require(code < ranks.size() && ranks[code] < M && k < 27);
    return k * M + ranks[code];
}

void setup() {
    Colours b{39, 39, 39, 40, 40, 40, 42, 42, 42, 43, 43, 43};
    U count = 0;
    do {
        U v = 0;
        for (auto x : b)
            v = 4 * v + colourCode(x);
        require(ranks[v] == ~0u);
        ranks[v] = count++;
    } while (std::next_permutation(b.begin(), b.end()));
    require(count == M);
    for (U g = 0; g < 288; g++)
        for (U m = 0; m < 16; m++)
            undoMap[g][syms[g].m[m]] = m;
    std::vector<State> nodes{solved};
    for (U q = 0; q < graph.size(); q++) {
        require(vertex.emplace(ring(nodes.at(q)), q).second);
        for (U a = graph[q].valid; a;) {
            U m = bit(a);
            if (graph[q].next[m] == nodes.size()) {
                State y;
                for (U j = 0; j < 60; j++)
                    y[j] = nodes[q][moves[m][j]];
                nodes.push_back(y);
            }
        }
    }
    require(nodes.size() == graph.size());
    for (U i = 0; i < C; i++)
        cornerId.emplace(corners[i], i);
}

void readAnchors(const std::string &path, int fixed = -1) {
    std::ifstream f(path, std::ios::binary);
    if (!f)
        throw std::runtime_error("missing " + path);
    while (f.peek() != EOF) {
        Byte k = fixed < 0 ? f.get() : fixed;
        Colours b;
        Word w;
        load(f, b);
        load(f, w.shift);
        load(f, w.solve);
        load(f, w.frame);
        if (fixed < 0) {
            U mask;
            load(f, mask);
        }
        require(w.shift && w.solve && length(w.shift) <= 11 && length(w.solve) <= 14);
        U id = index(k, b);
        U c = 0;
        for (int s = 4 * int(length(w.shift)) - 4; s >= 0; s -= 4) {
            U m = (w.shift >> s) & 15;
            require(A >> m & 1);
            c = cn[c][m];
        }
        U p = 81 * c + wordEdge(w.shift);
        require(tree[nodeOf[p]].word == w.shift);
        U *link = &head[id];
        while (*link != ~0u && anchors[*link].disp != p)
            link = &anchors[*link].next;
        if (*link != ~0u) {
            auto &v = anchors[*link];
            if (length(w.solve) < length(v.solve))
                v.solve = w.solve;
        } else {
            *link = anchors.size();
            anchors.push_back({w.solve, p, ~0u});
        }
    }
}

U firstSym, depthLimit, jumpMax;
W probes = 0, tests = 0;
std::vector<Byte> result;
void append(W w, U sym) {
    for (int s = 4 * int(length(w)) - 4; s >= 0; s -= 4)
        result.push_back(undoMap[firstSym][undoMap[sym][(w >> s) & 15]]);
}

bool connect(U q, U c, const Colours &b, U d, W path) {
    ++probes;
    for (auto a : graph[q].images) {
        auto &g = syms[a.sym];
        U u = symC[c][a.sym];
        Colours y;
        for (U j = 0; j < 12; ++j) {
            auto site = g.p[bs[inverseB[u][j]]];
            y[j] = g.c[b[site < 51 ? site - 45 : site - 48]];
        }
        for (U z = head[index(a.k, y)]; z != ~0u; z = anchors[z].next) {
            auto &v = anchors[z];
            U size = d + length(v.solve);
            if (size > 22)
                continue;
            ++tests;
            W w = tree[nodeOf[v.disp]].word;
            U bridge = 81 * deltaCorner(u, w) + diffEdge[v.disp % 81][a.d];
            if (size + cost[bridge] > 22)
                continue;
            result.clear();
            for (int j = 4 * int(d) - 4; j >= 0; j -= 4)
                result.push_back(undoMap[firstSym][(path >> j) & 15]);
            append(tree[nodeOf[bridge]].word, a.sym);
            append(v.solve, a.sym);
            require(result.size() <= 22);
            return true;
        }
    }
    return false;
}

bool visit(U q, U c, const Colours &b, U last, U node, U d, W path) {
    if ((!d || (B >> last & 1)) && connect(q, c, b, d, path))
        return true;
    if (d == depthLimit)
        return false;
    auto &t = tree[node];
    U allowedNext = t.accept & allowed[last];
    U next = allowedNext & graph[q].valid;
    if (d + 1 == depthLimit)
        next &= B;
    while (next) {
        U m = bit(next), nq = graph[q].next[m], nn = 0;
        if (A >> m & 1) {
            if (d + 2 == depthLimit && !(graph[nq].valid & B))
                continue;
            nn = t.first + __builtin_popcount(t.children & ((1u << m) - 1));
        }
        Colours y;
        for (U j = 0; j < 12; ++j)
            y[j] = b[bn[m][j]];
        if (visit(nq, cn[c][m], y, m, nn, d + 1, (path << 4) | m))
            return true;
    }
    if (jumpMax && d + 3 <= depthLimit) {
        bool hit = false;
        native_returns::iterate(q, std::min(jumpMax, depthLimit - d), [&](U dst, U n, W word) {
            if (hit || !(allowedNext >> (word >> (4 * (n - 1))) & 1))
                return;
            U nc = c;
            Colours y = b;
            for (int s = 4 * int(n) - 4; s >= 0; s -= 4) {
                U m = word >> s & 15;
                nc = cn[nc][m];
                auto x = y;
                for (U j = 0; j < 12; ++j)
                    y[j] = x[bn[m][j]];
            }
            hit = visit(dst, nc, y, word & 15, 0, d + n, (path << (4 * n)) | word);
        });
        return hit;
    }
    return false;
}

bool search(const State &s) {
    for (U i = 0; i < 288; ++i) {
        auto &g = syms[i];
        State y;
        for (U j = 0; j < 60; ++j)
            y[j] = g.c[s[g.p[j]]];
        auto it = vertex.find(ring(y));
        if (it == vertex.end())
            continue;
        Corner h;
        std::copy_n(y.begin(), 24, h.begin());
        Colours b;
        for (U j = 0; j < 12; ++j)
            b[j] = y[bs[j]];
        firstSym = i;
        return visit(it->second, cornerId.at(h), b, 16, 0, 0, 1);
    }
    throw std::runtime_error("outside the native search graph");
}

U replay(State s) {
    for (auto m : result) {
        auto x = s;
        for (U j = 0; j < 60; ++j)
            s[j] = x[moves[m][j]];
    }
    U f = std::find(frames, frames + 12, s) - frames;
    require(f < 12);
    return f;
}
} // namespace reverse_search

int main(int argc, char **argv) {
    using namespace reverse_search;
    if (argc < 5)
        throw std::runtime_error("reverse depth max-return targets.txt words.tsv [extra.bin ...]");
    depthLimit = std::stoul(argv[1]);
    jumpMax = std::stoul(argv[2]);
    require(depthLimit <= 12 && (!jumpMax || (jumpMax >= 3 && jumpMax <= 8)));
    std::ifstream src("native-key.bin", std::ios::binary);
    load(src, solved);
    load(src, moves);
    load(src, frames);
    load(src, sites);
    load(src, bs);
    load(src, base);
    load(src, syms);
    require(src.peek() == EOF);
    build_graph();
    build_shifts();
    prepareMetric();
    if (jumpMax)
        native_returns::build(jumpMax);
    setup();
    anchors.reserve(6200000);
    for (U k = 1; k <= 11; ++k) {
        readAnchors("key" + std::to_string(k) + "-12.bin", k);
        readAnchors("ret7-key" + std::to_string(k) + "-12.bin", k);
    }
    for (int i = 5; i < argc; i++)
        readAnchors(argv[i]);
    std::cout << "anchors " << anchors.size() << std::endl;
    std::ifstream input(argv[3]);
    std::ofstream output(argv[4]);
    require(input && output);
    std::string raw, b, hex;
    U r, k, j, total = 0, found = 0;
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream row(line);
        require(bool(row >> raw >> r >> k >> b >> j >> hex));
        require((row >> std::ws).eof());
        require((hex + b).find_first_not_of("0123456789abcdef") == std::string::npos);
        require(hex.size() == 120 && b.size() == 24 && k < 27 && j < 32 && r < 12);
        State s;
        for (U l = 0; l < 60; ++l)
            s[l] = std::stoul(hex.substr(2 * l, 2), nullptr, 16);
        require(*std::max_element(s.begin(), s.end()) < 60);
        if (search(s)) {
            U f = replay(s);
            output << k << '\t' << b << '\t' << j << '\t' << f << '\t';
            for (auto m : result)
                output << "0123456789abcdef"[m];
            output << '\n';
            ++found;
        }
        ++total;
    }
    output.flush();
    require(input.eof() && output && total > 0);
    std::cout << "requests " << total << " solved " << found << " left " << total - found
              << " endpoints " << probes << " tests " << tests << std::endl;
}
