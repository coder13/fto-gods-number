// Track terminal labels on decreasing paths in the Lean projection graph.
// Compile with c++ -O3 -march=native -pthread -std=c++17. Run in the repo
// root with the nibble ranks and number of worker threads. About 13 GiB RAM.
#define FTO_DESCENT_CODEC_ONLY
#include "native_descent.cpp"
#undef FTO_DESCENT_CODEC_ONLY
#include <chrono>
#include <cstdio>

namespace {
using W = uint64_t;
constexpr U L = 1u << 26;
constexpr Row<27> weights{12,  288, 288, 288, 288, 96, 288, 288, 96,  288, 288, 144, 288, 288,
                          288, 288, 288, 288, 144, 96, 36,  144, 144, 144, 288, 72,  72};
constexpr Counts mass{
    5520,          41280,          485568,          5218560,         57048840,      619174704,
    6614267016ULL, 66027701124ULL, 449491646892ULL, 563400143844ULL, 6617546556ULL, 96};
// One word holds eight ranks. Allocate mask storage only below rank nine.
U below9(U d) { return 0x88888888u & ~(d & ((d & 0x77777777u) + 0x77777777u)); }
struct Pack {
    U d, start;
    U offset(U j) const { return start + __builtin_popcount(below9(d) & ((1u << (4 * j)) - 1)); }
};
struct Step {
    const Pack *row;
    const Action *frame;
    Row<8> delta;
};

void summarize(U r, std::vector<W> &freq) {
    std::array<W, 27> sizes{};
    W total = 0, distinct = 0;
    constexpr U shortMask = 526334 >> 1;
    for (U i = 0; i < L; ++i)
        if (freq[i]) {
            ++distinct;
            sizes[__builtin_popcount(i)] += freq[i];
            total += freq[i];
        }
    require(!freq[0] && total == mass[r] &&
                std::accumulate(sizes.begin(), sizes.end(), W(0)) == total,
            "mask mass", r);
    std::cout << "rank " << r << " distinct " << distinct << " sizes";
    for (auto x : sizes)
        std::cout << ' ' << x;
    std::cout << std::endl;
    // Rank-nine projections with no short exit. Save exact reachable
    // subsets before the zeta transform, in the original label numbering.
    // Bit j denotes label j, just as in the independent rank-ten input.
    if (r == 9) {
        W forcedLong = 0;
        for (U i = 1; i < L; ++i)
            if (!(i & shortMask) && freq[i]) {
                std::cout << "long-set " << (i << 1) << ' ' << freq[i] << '\n';
                forcedLong += freq[i];
            }
        require(forcedLong == 56215569576ULL, "long-set total");
    }
    // For each subset, count all starting projections whose available
    // labels lie inside it. The largest count/weight bounds congestion.
    for (U k = 1; k < L; k *= 2)
        for (U b = 0; b < L; b += 2 * k)
            for (U j = b; j < b + k; ++j)
                freq[j + k] += freq[j];
    require(freq.back() == total, "zeta total", r);
    // Marginalize the long targets. Bits 0..9 mean labels 1..10, bit
    // 10 means label 19. Differences count first choices in any order.
    if (r == 9) {
        static_assert(shortMask == (1023u | (1u << 18)));
        for (U mask = 0; mask < 2048; ++mask) {
            U allowed = (L - 1 - shortMask) | (mask & 1023u) | ((mask >> 10) << 18);
            std::cout << "choice " << r << ' ' << mask << ' ' << freq[allowed] << '\n';
        }
    }
    for (U j = 1; j <= 26; ++j)
        std::cout << "rank " << r << " label " << j << " weight " << weights[j] << " forced "
                  << freq[1u << (j - 1)] << " available " << total - freq[(L - 1) ^ (1u << (j - 1))]
                  << '\n';
    U best = 0, weight = 1, cur = 0, shortWeight = 0;
    // Route every flexible projection to the short family. Test the two
    // capacities simultaneously, without assuming uniform incoming loads.
    // n(U) * 2592 * 2916 <= shortStarts * 2916 * wS + longOnly * 2592 * wL
    // The largest possible product is < 2^63 for every measured rank.
    W longOnly = freq[L - 1 - shortMask], shortStarts = total - longOnly;
    W excess = 0;
    U witness = 0;
    // Instead allocate B out of total to the long family. Each subset
    // imposes one linear inequality on B. Intersect all integer intervals.
    W lower = longOnly, upper = total - freq[shortMask];
    bool possible = true;
    for (U i = 1; i < L; ++i) {
        U j = i ^ (i >> 1), bit = 1 + __builtin_ctz(i);
        if (j & (1u << (bit - 1)))
            cur += weights[bit];
        else
            cur -= weights[bit];
        if ((1u << (bit - 1)) & shortMask) {
            if (j & (1u << (bit - 1)))
                shortWeight += weights[bit];
            else
                shortWeight -= weights[bit];
        }
        require(cur > 0 && cur <= 5508 && shortWeight <= 2592 && shortWeight <= cur &&
                    cur - shortWeight <= 2916,
                "subset weight");
        W lhs = freq[j] * 2592 * 2916;
        W rhs = shortStarts * 2916 * shortWeight + longOnly * 2592 * (cur - shortWeight);
        if (lhs > rhs && lhs - rhs > excess) {
            excess = lhs - rhs;
            witness = j;
        }
        W intercept = total * 2916 * shortWeight;
        U l = 2592 * (cur - shortWeight), s = 2916 * shortWeight;
        if (l > s && lhs > intercept)
            lower = std::max(lower, (lhs - intercept + l - s - 1) / (l - s));
        if (l <= s && lhs > intercept)
            possible = false;
        if (l < s && lhs <= intercept)
            upper = std::min(upper, (intercept - lhs) / (s - l));
        if (freq[j] * weight > freq[best] * cur) {
            best = j;
            weight = cur;
        }
    }
    std::cout << "rank " << r << " short_first " << shortStarts << " long_only " << longOnly
              << " excess " << excess << " witness " << (witness << 1) << std::endl;
    possible = possible && lower <= upper;
    require((possible && lower == longOnly) == (excess == 0), "split check", r);
    std::cout << "rank " << r << " feasible " << possible << " lower " << lower
              << " upper " << upper << std::endl;
    std::cout << "rank " << r << " max_mask " << (best << 1) << " projections " << freq[best]
              << " weight " << weight << " only_short " << freq[shortMask] << " only_long "
              << freq[L - 1 - shortMask] << " either "
              << total - freq[shortMask] - freq[L - 1 - shortMask] << std::endl;
    std::fill(freq.begin(), freq.end(), 0);
}
// The optional short-distance run counts labelled paths (with multiplicity)
// instead of distinct terminal labels. Saturation commutes with addition of
// nonnegative numbers. Never use this as a count of independent witnesses.
template <bool tally = false>
void measure(const char *path, U workers, const char *save) {
    constexpr Counts expected = tally ? Counts{
        2592,19260,227664,2460564,26908488,292569888,3143480040,32413430364,
        268017331068,715014740676,73922100012,9384} : mass;
    require(workers > 0 && workers <= 32, "worker count");
    auto start = std::chrono::steady_clock::now();
    auto data = literals("lean/Fto/Data.lean"), gen = literals("lean/Fto/Generators.lean"),
         centre = literals("lean/Fto/CentreData.lean"),
         unshuffle = literals("lean/Fto/UnshuffleData.lean");
    require(data.size() == 29 && gen.size() == 24 && centre.size() == 5 && unshuffle.size() == 1,
            "inputs");
    auto seeds = readSeeds();
    Masks masks(unshuffle.front());
    std::array<Frame, 5> generators;
    for (U g = 0; g < 5; ++g)
        generators[g] = {bytes(gen[g]), bytes(gen[6 + g])};
    std::array<Action, 16> moves;
    for (U m = 0; m < 16; ++m)
        moves[m].init({bytes(data[m + 1]), Frame::identity().rename}, masks);
    std::array<Action, 288> frameset;
    std::array<Frame, 288> physical;
    for (U a = 0; a < 288; ++a) {
        auto f = Frame::identity();
        for (U w = centre[2].field(32 * a, 32); w; w = (w - 1) / 5)
            f = f.after(generators[(w - 1) % 5]);
        physical[a] = f;
        frameset[a].init(f, masks);
    }
    std::unordered_map<W, U> owners;
    Row<classes> mult{};
    for (U c = 0; c < classes; ++c) {
        Row<12> rep;
        for (U i = 0; i < 12; ++i)
            rep[i] = 36 + (4 + centre[0].field(96 * c + 8 * i, 8)) % 8;
        for (const auto &f : physical) {
            W key = 0;
            for (auto site : centre_sites) {
                U v = f.rename[rep[find(centre_sites, f.pull[site])]];
                require(v >= 36 && v < 44, "centre");
                key = 8 * key + v - 36;
            }
            auto [it, fresh] = owners.emplace(key, c);
            require(it->second == c, "centre overlaps");
            mult[c] += fresh;
        }
    }
    require(owners.size() == ranks, "centre partition");
    std::ifstream input(path, std::ios::binary);
    std::vector<Pack> rows(size_t(classes) * ranks);
    Counts actual{};
    std::vector<U> row(ranks);
    W count = 0;
    for (U c = 0; c < classes; ++c) {
        require(bool(input.read((char *)row.data(), 4ull * ranks)), "ranks file", c);
        for (U e = 0; e < ranks; ++e) {
            U x = row[e], idx = c * ranks + e;
            rows[idx] = {x, U(count)};
            U low = 0;
            for (U b = 0; b < 8; ++b) {
                U v = (x >> (4 * b)) & 15;
                require(v < 12, "rank");
                actual[v] += mult[c];
                if (v < 9)
                    low |= 8u << (4 * b);
            }
            require(low == below9(x), "packing");
            count += __builtin_popcount(low);
        }
    }
    require(actual == expected && count < 2100000000 && input.peek() == EOF, "weighted totals");
    // One bit per slot with no short destination. A worker owns a full
    // centre row until the layer barrier. No concurrent byte updates.
    std::vector<uint8_t> longOnly(save && !tally ? rows.size() : 0);
    std::vector<U> paths(tally ? 0 : count);
    std::vector<uint8_t> ways(tally ? 8 * rows.size() : 0);
    for (U j = 0; j < 27; ++j) {
        U s = seeds[j], b = s % 8, c = s / (8 * ranks);
        auto &p = rows.at(s / 8);
        if (tally && !(526334 & (1u << j)))
            continue;
        require(mult[c] == weights[j] && !(p.d >> (4 * b) & 15), "seed", j);
        if constexpr (tally)
            ways[s] = 1;
        else
            paths[p.offset(b)] = 1u << j;
    }
    if (tally)
        std::cout << "short rank path counts capped at 255" << std::endl;
    else
        std::cout << "weighted rows matched, stored " << count << " masks through rank eight"
                  << std::endl;
    std::vector<W> freq(tally ? 0 : L);
    for (U level = 1; level <= (tally ? 10 : 9); ++level) {
        std::vector<std::array<W,256>> hist(tally ? classes : 0);
        std::atomic<U> next{0};
        auto worker = [&] {
            W n = 0;
            for (;;) {
                U c = next.fetch_add(1);
                if (c >= classes)
                    break;
                std::array<Step, 16> arcs;
                for (U m = 0; m < 16; ++m) {
                    U code = centre[1].field(20 * (16 * c + m), 20), dest = code & 2047,
                      a = code >> 11;
                    require(dest < classes && a < 288, "transition");
                    arcs[m] = {&rows[dest * ranks], &frameset[a], {}};
                    for (U b = 0; b < 8; ++b)
                        arcs[m].delta[b] = frameset[a].delta[moves[m].delta[b]];
                }
                for (U e = 0; e < ranks; ++e) {
                    const auto &p = rows[c * ranks + e];
                    U z = p.d ^ (level * 0x11111111u);
                    U live = ~(z | ((z & 0x77777777u) + 0x77777777u)) & 0x88888888u;
                    if (!live)
                        continue;
                    Row<8> unionMask{};
                    for (U m = 0; m < 16; ++m) {
                        const auto &arc = arcs[m];
                        U t = moves[m].base[e];
                        U j = arc.frame->base[t >> 3] ^ arc.frame->delta[t & 7];
                        const auto &child = arc.row[j >> 3];
                        for (U a = live; a; a &= a - 1) {
                            U b = __builtin_ctz(a) >> 2, lane = (j & 7) ^ arc.delta[b];
                            if ((child.d >> (4 * lane) & 15) == level - 1) {
                                if constexpr (tally)
                                    unionMask[b] += ways[8 * (&child - rows.data()) + lane];
                                else
                                    unionMask[b] |= paths[child.offset(lane)];
                            }
                        }
                    }
                    for (U a = live; a; a &= a - 1) {
                        U b = __builtin_ctz(a) >> 2, k = unionMask[b];
                        if constexpr (tally) {
                            require(k && k <= 16 * 255, "invalid arc sum", level, c);
                            k = std::min(255u, k);
                            ways[8 * (c * ranks + e) + b] = k;
                            hist[c][k] += mult[c];
                            n += mult[c];
                            continue;
                        }
                        require(k && !(k & 1) && k < 2 * L, "missing or invalid mask", level, c);
                        if (level < 9)
                            paths[p.offset(b)] = k;
                        if (level >= 7)
                            __atomic_fetch_add(&freq[k >> 1], W(mult[c]), __ATOMIC_RELAXED);
                        if (save && level >= 7 && !(k & 526334))
                            longOnly[c * ranks + e] |= 1u << b;
                        n += mult[c];
                    }
                }
            }
            return n;
        };
        std::vector<std::future<W>> tasks;
        for (U i = 0; i < workers; ++i)
            tasks.push_back(std::async(std::launch::async, worker));
        W n = 0;
        for (auto &t : tasks)
            n += t.get();
        require(n == expected[level], "layer total", level);
        std::cout << "rank " << level << " projections " << n << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                  << std::endl;
        if constexpr (tally) {
            W total = 0;
            for (U k = 1; k <= 255; ++k) {
                W m = 0;
                for (auto &v : hist) m += v[k];
                total += m;
                if (k <= 4 || (k & (k-1)) == 0 || k == 254 || k == 255)
                    std::cout << "level " << level << " capped paths <= " << k
                              << " projections " << total << '\n';
            }
            require(total == n, "path histogram");
            std::cout << std::flush;
        } else if (level >= 7)
            summarize(level, freq);
    }
    if constexpr (tally) {
        std::vector<uint8_t> data;
        data.reserve(279353274);
        for (size_t i = 0; i < rows.size(); ++i) {
            U z = rows[i].d ^ 0xaaaaaaaa;
            U a = ~(z | ((z & 0x77777777u) + 0x77777777u)) & 0x88888888u;
            for (; a; a &= a - 1)
                data.push_back(ways[8 * i + (__builtin_ctz(a) >> 2)]);
        }
        require(data.size() == 279353274, "number of short rank ten slots");
        auto *out = std::fopen(save, "wbx");
        require(out && std::fwrite(data.data(), 1, data.size(), out) == data.size() &&
                !std::fclose(out), "writing path counts");
        return;
    }
    if (save) {
        auto *out = std::fopen(save, "wbx");
        require(out && std::fwrite(longOnly.data(), 1, longOnly.size(), out) == longOnly.size() &&
                    !std::fclose(out), "writing family bits");
    }
}
} // namespace
int main(int argc, char **argv) {
    try {
        if (argc == 5 && std::string(argv[1]) == "--short-paths") {
            measure<true>(argv[2], std::stoul(argv[3]), argv[4]);
            return 0;
        }
        require(argc == 3 || argc == 4,
                "terminal-load RANKS WORKERS [FAMILY_BITS] or terminal-load --rank10 HISTOGRAM");
        if (std::string(argv[1]) == "--rank10") {
            require(argc == 3, "rank 10 takes one histogram");
            std::ifstream file(argv[2]);
            require(file.good(), "histogram");
            std::vector<W> freq(L);
            U mask;
            W n;
            while (file >> mask) {
                require(bool(file >> n) && mask && mask < 2 * L && !(mask & 1) && n &&
                            n <= mass[10] && freq[mask >> 1] == 0,
                        "invalid histogram row", mask);
                freq[mask >> 1] = n;
            }
            require(file.eof(), "histogram trailing data");
            summarize(10, freq);
            return 0;
        }
        measure(argv[1], std::stoul(argv[2]), argc == 4 ? argv[3] : nullptr);
    } catch (const std::exception &e) {
        std::cerr << e.what() << std::endl;
        return 1;
    }
}
