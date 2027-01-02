// Count 21- or 22-turn misses after trying all normalizations, one shape at a
// time. The edge permutations are independent of both centre and corner.
// Run in data/upper with the same input tables as centre_tail.cu.
#define BACKFILL_LIBRARY
#define REPAIR_LIBRARY
#include "backfill.cpp"
#include "repair_front.cpp"
#include <chrono>
#include <omp.h>

namespace {
constexpr U TABLE = 3 + 24 * 16;
U count(Bits m) { return __builtin_popcountll(W(m)) + __builtin_popcountll(W(m >> 64)); }
U first(Bits m) { return W(m) ? __builtin_ctzll(W(m)) : 64 + __builtin_ctzll(W(m >> 64)); }
struct Change {
    U g;
    std::array<U, 81> pull{};
    Bits lut[11][256]{};
    void init(const Probe &a, U s, const std::array<U, 81> &pattern) {
        Bits used = 0;
        for (U e = 0; e < 81; ++e) {
            U p = PAT + 58 * pattern[e], found = 0;
            check(a.t[p] >> 8 == s);
            for (U i = 1; i <= (a.t[p] & 255); ++i) {
                U z = a.t[p + i];
                if ((z >> 8) != g)
                    continue;
                U x = z & 255;
                check(x < 81 && !((used >> x) & 1));
                ++found;
                used |= Bits(1) << x;
                pull[e] = x;
                for (U j = 0; j < 256; ++j)
                    if (j >> (x % 8) & 1)
                        lut[x / 8][j] |= Bits(1) << e;
            }
            check(found == 1 && (g || pull[e] == e));
        }
        check(used == all);
        for (U e = 0; e < 81; ++e)
            check(transform(Bits(1) << pull[e]) == (Bits(1) << e));
    }
    Bits transform(Bits input) const {
        Bits out = 0;
        for (U j = 0; j < 11; ++j)
            out |= lut[j][(input >> (8 * j)) & 255];
        return out;
    }
};
struct Group {
    std::array<U, 81> pattern;
    std::vector<Change> ways;
    Group(const Probe &a, U s) {
        pattern.fill(Q);
        for (U i = 0; i < Q; ++i) {
            U p = PAT + 58 * i;
            if (a.t[p] >> 8 != s)
                continue;
            for (U j = 1; j <= (a.t[p] & 255); ++j) {
                U e = a.t[p + j];
                if (e >= 81)
                    continue;
                check(pattern[e] == Q);
                pattern[e] = i;
            }
        }
        for (U q : pattern)
            check(q < Q);
        U p = PAT + 58 * pattern[0], n = a.t[p] & 255;
        check(n >= 1 && n <= 8 && n * a.t[TABLE + 82 * s] == 24);
        std::set<U> tags;
        for (U i = 1; i <= n; ++i)
            check(tags.insert(a.t[p + i] >> 8).second);
        check(tags.count(0) && *tags.rbegin() < 24);
        for (U q : pattern)
            check((a.t[PAT + 58 * q] & 255) == n);
        for (U g : tags) {
            ways.emplace_back();
            ways.back().g = g;
            ways.back().init(a, s, pattern);
        }
    }
};
struct Orbit {
    U size = 0;
    U key[8]{};
    U at[8][8]{};
    Orbit(const Probe &a, const Group &group, U v) {
        for (const auto &way : group.ways) {
            U w = a.t[SYM + way.g * M + v];
            check(w < M);
            if (std::find(key, key + size, w) == key + size)
                key[size++] = w;
        }
        check(key[0] == v);
        for (U j = 0; j < size; ++j) {
            U covered = 0;
            for (U t = 0; t < group.ways.size(); ++t) {
                U w = a.t[SYM + group.ways[t].g * M + key[j]];
                U index = std::find(key, key + size, w) - key;
                check(index < size);
                at[j][t] = index;
                covered |= 1 << index;
            }
            check(covered == (1u << size) - 1);
        }
    }
};

void run(const Probe &a, const Masks &bits, const std::vector<Counts> &counts,
         const std::vector<uint8_t> &pull, U s, U budget, bool byLabel) {
    auto start = std::chrono::steady_clock::now();
    Group group(a, s);
    std::vector<Orbit> orbits;
    std::vector<bool> seen(M);
    W initial = 0;
    U active = 0, kept = 0;
    for (U v = 0; v < M; ++v)
        if (!seen[v]) {
            Orbit o(a, group, v);
            bool live = true;
            for (U i = 0; i < o.size; ++i) {
                U u = o.key[i], n = counts[s * M + u].n;
                check(!seen[u] && n <= H);
                seen[u] = true;
                initial += n;
                active += n > 0;
                if (!n)
                    live = false;
            }
            if (live) {
                orbits.push_back(o);
                kept += o.size;
            }
        }
    U workers = omp_get_max_threads();
    std::vector<std::vector<uint16_t>> locals(workers);
    W final = 0, checks = 0;
    std::cout << "input " << s << " active " << active << " kept " << kept << " orbits "
              << orbits.size() << " normalizations " << group.ways.size() << " misses " << initial
              << std::endl;
#pragma omp parallel reduction(+ : final, checks)
    {
        auto &hist = locals[omp_get_thread_num()];
        hist.resize(M * 81);
        std::vector<Bits> store(group.ways.size() * C);
        std::vector<Bits> mask(C);
#pragma omp for schedule(dynamic, 8)
        for (U i = 0; i < orbits.size(); ++i) {
            const auto &o = orbits[i];
            for (U j = 0; j < o.size; ++j) {
                U k = s * M + o.key[j], n = 0;
                for (U c = 0; c < C; ++c) {
                    Bits b = bits.missing(a, k, c, budget);
                    store[j * C + c] = b;
                    n += count(b);
                }
                check(n == counts[k].n);
            }
            for (U j = 0; j < o.size; ++j) {
                U b = a.bMap[o.key[j]];
                std::copy_n(store.data() + C * j, C, mask.data());
                for (U t = 1; t < group.ways.size(); ++t) {
                    const auto &way = group.ways[t];
                    const Bits *other = store.data() + o.at[j][t] * C;
                    for (U c = 0; c < C; ++c)
                        if (mask[c])
                            mask[c] &= way.transform(other[a.sym[24 * c + way.g]]);
                }
                // Compare both hits and misses to the original scalar test.
                U e = (37 * o.key[j] + 11) % 81;
                for (U c = 0; c < C; c += 1531) {
                    W calls = 0;
                    check(a.hit({group.pattern[e], c, b}, budget, calls) != bool(mask[c] >> e & 1));
                    ++checks;
                }
                for (U c = 0; c < C; ++c)
                    if (mask[c]) {
                        U raw = 0;
                        for (U h = 0; h < 12; ++h)
                            raw |= ((b >> (2 * pull[12 * c + h])) & 3) << (2 * h);
                        U base = a.t[RANK + raw];
                        check(base < M);
                        final += count(mask[c]);
                        for (Bits bits = mask[c]; bits; bits &= bits - 1)
                            ++hist[base * 81 + first(bits)];
                    }
            }
        }
    }
    std::vector<U> freq(C + 1);
    W sum = 0;
    for (U i = 0; i < M * 81; ++i) {
        U n = 0;
        for (auto &hist : locals)
            if (!hist.empty())
                n += hist[i];
        check(n <= C);
        ++freq[n];
        sum += n;
        locals[0][i] = n;
    }
    check(sum == final && sum <= initial);
    if (byLabel) {
        // A label belongs to an edge offset, independently of the
        // physical centre assignment and corner. Keep the full partition
        // so the combined histogram can be checked at every threshold.
        std::array<U, 81> label;
        std::array<std::vector<U>, 27> bins;
        std::cout << "labels " << s;
        for (U e = 0; e < 81; ++e) {
            U j = a.t[TABLE + 82 * s + 1 + e];
            check(j > 0 && j < 27);
            label[e] = j;
            bins[j].resize(C + 1);
            std::cout << " " << j;
        }
        std::cout << "\n";
        for (U i = 0; i < M * 81; ++i)
            ++bins[label[i % 81]][locals[0][i]];
        for (U j = 1; j < 27; ++j)
            if (!bins[j].empty()) {
                std::cout << "corners " << s << " " << j;
                for (U n = 0; n <= C; ++n)
                    if (bins[j][n])
                        std::cout << " " << n << "=" << bins[j][n];
                std::cout << "\n";
            }
    }
    // Count misses at named physical bases in reverse, without the orbit
    // code, byte tables or mask intersections. Include a peak base.
    std::mt19937 rng(s);
    for (U i = 0; i < 33; ++i) {
        U index = i ? rng() % (M * 81)
                    : std::max_element(locals[0].begin(), locals[0].end()) - locals[0].begin();
        U raw = a.bMap[index / 81], q = group.pattern[index % 81], n = 0;
        W calls = 0;
        for (U c = 0; c < C; ++c) {
            U b = 0;
            for (U h = 0; h < 12; ++h)
                b |= ((raw >> (2 * h)) & 3) << (2 * pull[12 * c + h]);
            n += !a.hit({q, c, b}, budget, calls);
        }
        check(n == locals[0][index]);
    }
    std::cout << "multiplicity " << s;
    for (U n = 0; n <= C; ++n)
        if (freq[n])
            std::cout << " " << n << "=" << freq[n];
    std::cout << "\nshape " << s << " weight " << a.t[TABLE + 82 * s] << " positive " << active
              << " open " << final << " probes " << checks << " bases 33 elapsed "
              << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
              << std::endl;
}
} // namespace

#ifndef LONG31_LIBRARY
int main(int argc, char **argv) {
    if (argc < 6) {
        std::cerr << "normalize_long words.bin counts.bin centres.bin budget [--labels] shape ...\n";
        return 2;
    }
    Probe a(argv[1], false);
    Masks masks(a);
    std::vector<Counts> counts(N);
    In f(argv[2]);
    f.read(counts.data(), N);
    f.end();
    std::vector<uint8_t> pull(12 * C);
    In map(argv[3]);
    map.read(pull.data(), pull.size());
    map.end();
    for (U c = 0; c < C; ++c) {
        U seen = 0;
        for (U i = 0; i < 12; ++i) {
            U h = pull[12 * c + i];
            check(h < 12);
            seen |= 1 << h;
        }
        check(seen == 4095 && a.sym[24 * c] == c);
    }
    for (U m = 0; m < 16; ++m)
        check(a.t[3 + m] == m);
    U budget = std::stoul(argv[4]);
    check(budget == 21 || budget == 22);
    bool byLabel = std::string(argv[5]) == "--labels";
    check(argc > 5 + int(byLabel));
    for (U arg = 5 + byLabel; arg < U(argc); ++arg) {
        U s = std::stoul(argv[arg]);
        check(s < 27 && s > 0);
        run(a, masks, counts, pull, s, budget, byLabel);
    }
}
#endif
