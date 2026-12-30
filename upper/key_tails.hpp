// Extra witnesses for the only 32 shifts that can remain after a length-12
// solution. The inputs are the native keys recorded by key_search.cpp.
struct Residue {
    W reference;
    U mask = ~0u;
};
bool tailMode = false;
std::array<std::unordered_map<Colours, Residue, Hash>, 27> residues;
std::vector<uint16_t> invCorner(C), flipCorner(C);
std::array<std::array<Byte, 81>, 81> sumEdge, diffEdge;
constexpr Byte tailOffsets[32] = {44, 50, 52, 68, 70, 76, 4,  5,  7,  8,  10, 11, 12, 15, 19, 20,
                                  21, 24, 28, 29, 30, 33, 36, 40, 45, 55, 56, 57, 60, 63, 72, 80};
std::vector<Byte> cost(H);
std::ofstream witness;
W updates = 0;
U deltaCorner(U t, W a) {
    U q = invCorner[t];
    for (int h = (63 - __builtin_clzll(a)) - 4; h >= 0; h -= 4)
        q = cn[q][(a >> h) & 15];
    return q;
}
U wordEdge(W a) {
    U e = 0;
    for (; a > 1; a >>= 4)
        e = stepEdge(e, a & 15);
    return e;
}
void prepareMetric() {
    std::unordered_map<Colours, U, Hash> index;
    for (U i = 0; i < C; ++i)
        index.emplace(perms[i], i);
    for (U i = 0; i < C; ++i) {
        Colours flip;
        for (U j = 0; j < 12; ++j)
            flip[j] = perms[i][(0x840b132a6579ull >> (4 * j)) & 15];
        invCorner[i] = index.at(inverseB[i]);
        flipCorner[i] = index.at(flip);
    }
    for (U i = 0; i < 81; ++i)
        for (U j = 0; j < 81; ++j) {
            U sum = 0, diff = 0;
            for (U p = 1; p <= 27; p *= 3) {
                sum += p * ((i / p % 3 + j / p % 3) % 3);
                diff += p * ((i / p % 3 + 3 - j / p % 3) % 3);
            }
            sumEdge[i][j] = sum;
            diffEdge[i][j] = diff;
        }
    U tailCount = 0;
    for (U t = 0; t < C; ++t)
        for (U e = 0; e < 81; ++e) {
            U i = t * 81 + e;
            W w = tree[nodeOf[i]].word;
            require(wordEdge(w) == e && deltaCorner(t, w) == 0);
            cost[i] = (63 - __builtin_clzll(w)) / 4;
            if (cost[i] == 11)
                ++tailCount;
        }
    require(tailCount == 32);
    for (U j = 0; j < 32; ++j)
        require(cost[(j < 6 ? 0 : flipCorner[0]) * 81 + tailOffsets[j]] == 11);
}
void prepareTails() {
    prepareMetric();
    for (U k = lo; k <= hi; ++k) {
        std::ifstream in("key" + std::to_string(k) + "-12.bin", std::ios::binary);
        require(bool(in));
        while (in.peek() != EOF) {
            Colours b;
            Word v;
            load(in, b);
            load(in, v.shift);
            load(in, v.solve);
            load(in, v.frame);
            if (v.solve >> 48 == 1)
                require(residues[k].emplace(b, Residue{v.shift}).second);
        }
    }
    witness.open("tails-" + std::to_string(top) + "-" + std::to_string(lo) + "-" +
                     std::to_string(hi) + ".bin",
                 std::ios::binary);
    require(bool(witness));
}
void checkTail(U k, const Colours &b, U t, U edge, const Sym &g, U d, W raw) {
    auto it = residues[k].find(b);
    if (it == residues[k].end() || !it->second.mask)
        return;
    auto &entry = it->second;
    auto ref = entry.reference;
    U c = deltaCorner(t, ref), e = diffEdge[wordEdge(ref)][edge];
    if (!c && !e)
        return;
    U old = entry.mask, mask = old;
    for (U rem = old; rem;) {
        U j = bit(rem);
        U v = 81 * (j < 6 ? c : flipCorner[c]) + sumEdge[e][tailOffsets[j]];
        if (d + cost[v] <= 22)
            mask &= ~(1u << j);
    }
    if (mask == old)
        return;
    entry.mask = mask;
    W sol = 1, shift = tree[nodeOf[81 * t + edge]].word;
    for (U i = 0; i < d; ++i, raw >>= 4)
        sol = (sol << 4) | (g.m[raw & 15] ^ 8);
    State s = base[k];
    std::copy_n(solved.begin(), 24, s.begin());
    for (U j = 0; j < 12; ++j)
        s[bs[j]] = b[j];
    require(applyWord(applyWord(s, shift), sol) == frames[g.frame]);
    witness.put(k);
    witness.write((char *)b.data(), 12);
    witness.write((char *)&shift, 8);
    witness.write((char *)&sol, 8);
    witness.put(g.frame);
    witness.write((char *)&mask, 4);
    ++updates;
}
void reportTails() {
    W keys = 0, missing = 0, full = 0;
    for (U k = lo; k <= hi; ++k) {
        W n = 0, f = 0;
        for (auto &x : residues[k]) {
            n += __builtin_popcount(x.second.mask);
            f += x.second.mask == 0;
        }
        std::cout << "ring " << k << " keys " << residues[k].size() << " full " << f << " missing "
                  << n << std::endl;
        keys += residues[k].size();
        missing += n;
        full += f;
    }
    witness.flush();
    require(bool(witness));
    std::cout << "updates " << updates << " keys " << keys << " full " << full << " tail pairs "
              << keys * 32 << " missing " << missing << std::endl;
}
