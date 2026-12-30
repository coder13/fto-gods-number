// For keys outside the two length-12 lists, intersect exact translates
// of the depth-nine miss set. Only store the misses of an actual pair.
// This is a search aid. Individual solution words are replayed on export.
namespace thirteen {
constexpr U T = 2489;
struct Set {
    W ref = 0;
    std::vector<uint16_t> left;
    U words = 0;
};
std::array<std::unordered_map<Colours, Set, Hash>, 27> pool;
std::vector<std::vector<uint16_t>> overlap(H);
std::vector<U> offsets;
std::vector<uint16_t> rowOf(C, 65535), product;
std::ofstream result;
bool active = false, extend = false;
// A zero word count with a nonzero reference identifies a thirteen-turn
// anchor outside the corner-separated set. Seek a fourteen-turn solution
// whose radius-nine ball contains both exceptional corner rows in full.
std::array<bool, C> safe;
std::ofstream mixed;
W pending = 0, paired = 0;
void prepare() {
    std::vector<U> support;
    std::unordered_map<Colours, U, Hash> index;
    for (U i = 0; i < C; ++i) {
        index.emplace(perms[i], i);
        for (U e = 0; e < 81; ++e)
            if (cost[81 * i + e] > 9) {
                if (rowOf[i] == 65535) {
                    rowOf[i] = support.size();
                    support.push_back(i);
                }
                offsets.push_back(81 * i + e);
            }
    }
    require(offsets.size() == T && support.size() == 1260);
    // delta = v u^-1. Store u, so the residual indices are relative
    // to the first anchor. Strictly increasing order is preserved.
    for (U i = 0; i < T; ++i) {
        U u = offsets[i];
        for (U v : offsets) {
            Colours d;
            for (U j = 0; j < 12; ++j)
                d[j] = perms[v / 81][inverseB[u / 81][j]];
            U delta = 81 * index.at(d) + diffEdge[v % 81][u % 81];
            overlap[delta].push_back(i);
        }
    }
    U empty = 0;
    for (auto &a : overlap)
        empty += a.empty();
    require(empty == 63732 && overlap[0].size() == T);
    // The third and later anchor tests usually touch just a handful
    // of entries. Cache only the 1,260 possible right factors.
    product.resize(C * support.size());
    for (U c = 0; c < C; ++c)
        for (U j = 0; j < support.size(); ++j) {
            Colours d;
            for (U i = 0; i < 12; ++i)
                d[i] = perms[c][perms[support[j]][i]];
            product[c * 1260 + j] = index.at(d);
        }
    if (extend) {
        U count = 0;
        for (U c = 0; c < C; ++c) {
            safe[c] = rowOf[c] == 65535 && rowOf[flipCorner[c]] == 65535;
            count += safe[c];
        }
        require(count == 9582);
        mixed.open("mixed-" + std::to_string(lo) + "-" + std::to_string(hi) + ".bin",
                   std::ios::binary);
        require(bool(mixed));
    }
    W prior = 0;
    for (U k = lo; k <= hi; ++k) {
        pool[k].reserve(M);
        std::ifstream in("key" + std::to_string(k) + "-12.bin", std::ios::binary);
        require(bool(in));
        while (in.peek() != EOF) {
            Colours b;
            Word v;
            load(in, b);
            load(in, v.shift);
            load(in, v.solve);
            load(in, v.frame);
            require(pool[k].emplace(b, Set{}).second);
            ++prior;
        }
        if (extend) {
            std::ifstream extra("unpaired" + std::to_string(k) + ".bin", std::ios::binary);
            require(bool(extra));
            while (extra.peek() != EOF) {
                Colours b;
                Set s;
                load(extra, b);
                load(extra, s.ref);
                pending += s.ref != 0;
                require(pool[k].emplace(b, std::move(s)).second);
                ++prior;
            }
        }
    }
    result.open("new" + std::to_string(top) + "-" + std::to_string(lo) + "-" + std::to_string(hi) + ".bin",
                std::ios::binary);
    require(bool(result));
    std::cout << "prior " << prior << " offsets " << T << " disjoint " << empty << std::endl;
}

void visit(U k, const Colours &b, U t, U edge, const Sym &g, W raw) {
    auto [it, first] = pool[k].try_emplace(b);
    auto &a = it->second;
    U n = T;
    bool tail = !first && !a.words;
    if (tail) {
        if (!a.ref || !safe[deltaCorner(t, a.ref)])
            return;
        a.ref = 0;
        ++paired;
        n = 0;
    } else if (!first) {
        if (!a.ref || (a.words >= 2 && a.left.empty()))
            return;
        U c = deltaCorner(t, a.ref), e = diffEdge[wordEdge(a.ref)][edge];
        if (!c && !e)
            return;
        if (a.words == 1) {
            a.left = overlap[81 * c + e];
            require(a.left.size() < T);
        } else {
            n = a.left.size();
            a.left.erase(std::remove_if(a.left.begin(), a.left.end(),
                                        [&](U i) {
                                            U x = offsets[i];
                                            U r = product[1260 * c + rowOf[x / 81]];
                                            return cost[81 * r + sumEdge[e][x % 81]] <= 9;
                                        }),
                         a.left.end());
        }
        if (a.left.size() == n)
            return;
        n = a.left.size();
    }
    if (!tail)
        ++a.words;
    W shift = tree[nodeOf[81 * t + edge]].word, sol = 1;
    if (first)
        a.ref = shift;
    for (U i = 0; i < top; ++i, raw >>= 4)
        sol = (sol << 4) | (g.m[raw & 15] ^ 8);
    State x = base[k];
    std::copy_n(solved.begin(), 24, x.begin());
    for (U j = 0; j < 12; ++j)
        x[bs[j]] = b[j];
    require(applyWord(applyWord(x, shift), sol) == frames[g.frame]);
    auto &out = tail ? mixed : result;
    out.put(k);
    out.write((const char *)b.data(), 12);
    out.write((const char *)&shift, 8);
    out.write((const char *)&sol, 8);
    out.put(g.frame);
    out.write((const char *)&n, 4);
}
void report() {
    if (extend) {
        mixed.flush();
        require(bool(mixed));
        std::cout << "mixed candidates " << pending << " paired " << paired << " left "
                  << pending - paired << std::endl;
    }
    result.flush();
    require(bool(result));
    W total = 0, missing = 0, full = 0, single = 0, pair = 0, three = 0, words = 0;
    for (U k = lo; k <= hi; ++k) {
        W hits = 0;
        for (auto &[b, a] : pool[k]) {
            if (!a.words)
                continue;
            ++hits;
            words += a.words;
            single += a.words == 1;
            U n = a.words == 1 ? T : a.left.size();
            missing += n;
            full += n == 0;
            pair += n == 0 && a.words == 2;
            three += n == 0 && a.words == 3;
        }
        total += hits;
        std::cout << "ring " << k << " new " << hits << " outside " << M - pool[k].size()
                  << std::endl;
    }
    std::cout << "new " << total << " words " << words << " single " << single << " full " << full
              << " by_two " << pair << " by_three " << three << " missing " << missing << std::endl;
}
} // namespace thirteen
