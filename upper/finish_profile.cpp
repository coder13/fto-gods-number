// Compare the current ORW1 database at several budgets, independently of the
// starting slot or route search. Only a fully covered key can discard the shift.
// Inputs are little-endian, as in rescore.cu. This is a CPU feasibility test.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <optional>
#include <random>
#include <set>
#include <stdexcept>
#include <vector>

namespace {
using U = uint32_t;
using W = uint64_t;
using Mask = __uint128_t;
constexpr U C = 11520, E = 81, H = C * E, N = 27 * 369600;
constexpr U sampleSize = 4096, seed = 290222;
constexpr U minCost = 18, maxCost = 22;
constexpr Mask all = (Mask(1) << E) - 1;
void require(bool ok) {
    if (!ok) throw std::runtime_error("invalid inputs or disagreement with supplied counts");
}

struct Reader {
    std::ifstream f;
    explicit Reader(const char* path) : f(path, std::ios::binary) {
        if (!f) throw std::runtime_error(path);
    }
    template<class T> void read(T* dst, size_t n) {
        require(bool(f.read(reinterpret_cast<char*>(dst), n * sizeof(T))));
    }
    U word() { U v; read(&v, 1); return v; }
    void end() { require(f.peek() == EOF && f.eof() && !f.bad()); }
};

// A word of cost m ending at (a,b) covers (c,e) iff the relative
// corner a^-1 c and edge e-b have joint distance at most budget-m.
struct Witness { U corner, edge, cost; };
U difference(U e, U b) {
    U d = 0;
    for (U p = 1; p < E; p *= 3)
        d += ((e / p % 3 + 3 - b / p % 3) % 3) * p;
    return d;
}
struct Tables {
    std::vector<uint16_t> rel = std::vector<uint16_t>(C*C);
    std::vector<Mask> masks = std::vector<Mask>(11*H);
    std::array<U,12> ball{};
    explicit Tables(const char* path) {
        Reader f(path);
        require(f.word() == 0x314c4552);
        f.f.seekg(24 * C * sizeof(uint16_t), std::ios::cur);
        f.read(rel.data(), rel.size());
        for (auto v : rel) require(v < C);
        std::vector<uint8_t> dist(H);
        f.read(dist.data(), H);
        f.end();
        for (auto v : dist) { require(v <= 11); ++ball[v]; }
        for (U i = 1; i <= 11; ++i) ball[i] += ball[i-1];
        require(ball[0] == 1 && ball[9] == H-2489 && ball[10] == H-32 && ball[11] == H);
        for (U b = 0; b < E; ++b) {
            std::array<U,E> sub;
            for (U e = 0; e < E; ++e) sub[e] = difference(e,b);
            for (U c = 0; c < C; ++c) {
                Mask layers[12]{};
                for (U e = 0; e < E; ++e) layers[dist[c*E+sub[e]]] |= Mask(1) << e;
                Mask missed = all;
                for (U r = 0; r < 11; ++r) {
                    missed &= ~layers[r];
                    masks[r*H+b*C+c] = missed;
                }
            }
        }
    }
    std::pair<U,U> missing(const std::vector<Witness>& row, U budget) const {
        if (row.empty()) return {H,C};
        if (row.front().cost + 11 <= budget) return {0,0};
        U holes = 0;
        U incompleteCorners = 0;
        for (U c = 0; c < C; ++c) {
            Mask missed = all;
            for (auto w : row) {
                missed &= masks[(budget-w.cost)*H + w.edge*C + rel[w.corner*C+c]];
                if (!missed) break;
            }
            incompleteCorners += missed != 0;
            holes += __builtin_popcountll(W(missed)) + __builtin_popcountll(W(missed >> 64));
        }
        return {holes,incompleteCorners};
    }
};
} // namespace

int main(int argc, char** argv) {
    if (argc != 4 && argc != 5) {
        std::cerr << "usage: finish_profile relative.bin words.bin counts16-96.bin [score21.bin]\n";
        return 2;
    }
    Tables tab(argv[1]);
    Reader words(argv[2]), counts(argv[3]);
    std::optional<Reader> score21;
    if (argc == 5) score21.emplace(argv[4]);
    require(words.word() == 0x3157524f && words.word() == N && words.word() == 96 && words.word() == 16);
    // Uniform keys without replacement. This does not weight by the number of
    // physical states per key, nor the distribution of endpoints of a planner.
    std::mt19937 rng(seed);
    std::set<U> sample;
    while (sample.size() < sampleSize) {
        W x = rng();
        if (x < (W(1)<<32)/N*N) sample.insert(x % N);
    }
    U full[23]{}, possible[23]{}, totalWords = 0, known = 0;
    W holes[23]{}, incomplete[23]{};
    // Shape weights restricted to the 11 short *projection labels*.
    // The shape numbers differ from those labels. See audit_lift --shape-counts.
    constexpr std::array<U,27> shortWeight{
        0,8,24,24,24,24,24,24,24,0,8,24,0,0,0,0,0,0,0,8};
    U shortKeys = 0, shortPossible[23]{}, shortFull[23]{};
    W shortTotal = 0, shortDeficit[23]{}, shortMissing[23]{};
    std::vector<Witness> row;
    for (U i = 0; i < N; ++i) {
        U prev = 0, data[4], lower[4]{}, entries[96*3];
        counts.read(data,4);
        if (score21) {
            score21->read(lower,4);
            require(lower[0] >= data[0] && lower[0] <= H && lower[1] >= data[1]
                    && lower[2] >= data[2] && lower[3] == data[3]);
        }
        U n = words.word();
        require(n <= 96 && data[0] <= H && (n == 0) == (data[0] == H));
        words.read(entries,3*n);
        totalWords += n;
        known += !data[0];
        U volume[23]{};
        row.clear();
        for (U j = 0; j < n; ++j) {
            U s = entries[3*j], m = s >> 20, h = s & 0xfffff;
            require(h < H && m <= 16 && (j ? prev < s : m == data[3]));
            prev = s;
            row.push_back({h%C,h/C,m});
            for (U k = minCost; k <= maxCost; ++k) volume[k] += tab.ball[std::min(11u,k-m)];
        }
        for (U k = minCost; k <= maxCost; ++k) possible[k] += volume[k] >= H;
        if (U weight = shortWeight[i / 369600]; weight && score21) {
            ++shortKeys;
            shortTotal += W(weight) * H;
            for (U k = minCost; k <= maxCost; ++k) {
                shortPossible[k] += volume[k] >= H;
                // Even pairwise disjoint balls could not cover these shifts.
                shortDeficit[k] += W(weight) * (H - std::min(H, volume[k]));
            }
            for (U k : {21u,22u}) {
                U nMiss = k == 21 ? lower[0] : data[0];
                require(nMiss + volume[k] >= H);
                shortFull[k] += nMiss == 0;
                shortMissing[k] += W(weight) * nMiss;
            }
        }
        if (sample.count(i)) {
            U last = H;
            for (U k = minCost; k <= maxCost; ++k) {
                auto [missed, corners] = tab.missing(row,k);
                require(missed <= last && missed + volume[k] >= H);
                require(corners <= missed && missed <= E*corners);
                if (k == 22) require(missed == data[0]);
                if (k == 21 && score21) require(missed == lower[0]);
                last = missed;
                holes[k] += missed;
                incomplete[k] += corners;
                full[k] += !missed;
            }
        }
    }
    words.end();
    counts.end();
    if (score21) {
        score21->end();
        std::cout << "all sampled missing21 counts matched, full file monotonicity passed\n";
    }
    require(totalWords == 160324319 && known == 8298487 && known <= possible[22]);
    std::cout << "ORW1 keys " << N << " words " << totalWords << " known_full22 " << known
              << "\nsampled keys " << sampleSize << " seed " << seed << " shifts " << W(sampleSize)*H
              << " corner_rows " << W(sampleSize)*C << " all missing22 counts matched\n"
              << "budget full_keys_at_most_by_volume sampled_complete sampled_uncovered_shifts sampled_incomplete_corner_rows\n";
    for (U k = minCost; k <= maxCost; ++k)
        std::cout << k << ' ' << possible[k] << ' ' << full[k] << ' ' << holes[k] << ' ' << incomplete[k] << '\n';
    if (score21) {
        require(shortKeys == 4065600 && shortTotal == 74494328832000ULL);
        require(shortMissing[21] == 2660541035864ULL && shortMissing[22] == 184078938424ULL);
        std::cout << "short keys " << shortKeys << " weighted shifts " << shortTotal << '\n';
        for (U k = 19; k <= 22; ++k) {
            std::cout << "budget " << k << " possible_full " << shortPossible[k]
                      << " weighted_volume_deficit " << shortDeficit[k];
            if (k >= 21)
                std::cout << " full " << shortFull[k] << " weighted_missing " << shortMissing[k];
            std::cout << '\n';
        }
    }
}
