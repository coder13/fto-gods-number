// Compile with c++ -std=c++17 -O3 -pthread, then run in the repo root:
// ./native-descent data/upper/ranks.bin 3
// An optional third argument selects a nonempty seed mask and checks
// exact distances, including every arc and all ranks through 14.
// Read the actual Lean centre witnesses. Neither cover.bin nor the
// solver's tables nor the GPU's transition code enter this comparison.
#define FTO_EDGE_CODEC_ONLY
#include "check_actions.cpp"
#undef FTO_EDGE_CODEC_ONLY
#include <atomic>
#include <future>
#include <sstream>

namespace {
U complete(U b, U ref) { return b | (((__builtin_popcount(b) ^ ref) & 1) << 3); }

// A site permutation and a piece rename act affinely on the three
// independent reversal bits. Store the new rank and the image of lane 0
// in one integer. Check every reconstructed lane before using the table.
struct Action {
    std::vector<U> base;
    Row<8> delta{};
    void init(const Frame &frame, const Masks &masks) {
        Positions p(frame.pull);
        Labels l(frame.rename);
        base.resize(ranks);
        std::vector<bool> seen(ranks);
        for (U b = 0; b < 8; ++b)
            delta[b] = (l.bits(complete(b, 0)) ^ l.bits(0)) & 7;
        for (U e = 0; e < ranks; ++e) {
            Row<4> dst{};
            U flip = 0;
            for (U t = 0; t < 4; ++t) {
                U mask = masks.decoded[e][t];
                dst[l.to[t]] = p.image[mask];
                flip |= p.flip[mask] << t;
            }
            U r = masks.rank(dst[0], dst[1], dst[2]);
            require(r < ranks && !seen[r] && masks.decoded[r] == dst, "rank permutation", e, r);
            seen[r] = true;
            U lanes = 0;
            for (U b = 0; b < 8; ++b) {
                U x = l.bits(complete(b, masks.reference[e]) ^ flip);
                require(complete(x & 7, masks.reference[r]) == x, "edge parity", e, b);
                if (!b)
                    base[e] = 8 * r + (x & 7);
                require((base[e] ^ delta[b]) == 8 * r + (x & 7), "affine image", e, b);
                lanes |= 1u << (x & 7);
            }
            require(lanes == 255, "lane permutation", e);
        }
    }
};

std::vector<U> readSeeds() {
    std::ifstream file("lean/Fto/SeedGraph.lean");
    std::string line;
    while (std::getline(file, line)) {
        if (line.find("def slots : List Slot := [") != 0)
            continue;
        auto first = line.find('['), last = line.find(']');
        require(last != std::string::npos && first < last, "seed syntax");
        auto numbers = line.substr(first + 1, last - first - 1);
        std::replace(numbers.begin(), numbers.end(), ',', ' ');
        std::istringstream in(numbers);
        std::vector<U> out;
        for (U q; in >> q;)
            out.push_back(q);
        require(in.eof() && out.size() == 27 && std::is_sorted(out.begin(), out.end()) &&
                    std::adjacent_find(out.begin(), out.end()) == out.end(),
                "seed list");
        return out;
    }
    throw std::runtime_error("missing Lean seed list");
}

using Counts = std::array<uint64_t, 12>;
#ifndef FTO_DESCENT_CODEC_ONLY
template <bool exact> void verify(const char *file, U threads, U selected) {
    using Histogram = std::array<uint64_t, exact ? 15 : 12>;
    require(threads && threads <= 64, "worker count");
    const auto data = literals("lean/Fto/Data.lean");
    const auto gen = literals("lean/Fto/Generators.lean");
    const auto centre = literals("lean/Fto/CentreData.lean");
    const auto unshuffle = literals("lean/Fto/UnshuffleData.lean");
    require(data.size() == 29 && gen.size() == 24 && centre.size() == 5 && unshuffle.size() == 1,
            "inputs");
    const auto seeds = readSeeds();
    const Masks masks(unshuffle.front());
    std::array<Frame, 5> generators;
    for (U g = 0; g < 5; ++g)
        generators[g] = {bytes(gen[g]), bytes(gen[6 + g])};
    std::array<Action, 16> moves;
    for (U m = 0; m < 16; ++m)
        moves[m].init({bytes(data[1 + m]), Frame::identity().rename}, masks);
    std::array<Action, 288> frameset;
    for (U a = 0; a < frameset.size(); ++a) {
        auto frame = Frame::identity();
        U length = 0;
        for (U w = centre[2].field(32 * a, 32); w; w = (w - 1) / 5) {
            require(++length <= 12, "witness length");
            frame = frame.after(generators[(w - 1) % 5]);
        }
        frameset[a].init(frame, masks);
    }
    std::cout << "verified 16 physical moves and 288 frame words on " << ranks * 8
              << " edge indices each" << std::endl;
    const U little = 1;
    require(*reinterpret_cast<const uint8_t *>(&little) == 1, "requires little endian");
    std::vector<U> d(size_t(classes) * ranks);
    std::ifstream in(file, std::ios::binary);
    require(in.read(reinterpret_cast<char *>(d.data()), d.size() * 4).good() &&
                in.peek() == std::char_traits<char>::eof(),
            "rank file");
    for (U k = 0; k < seeds.size(); ++k) {
        U q = seeds[k];
        require(q / 8 < d.size() && (!(d[q / 8] >> (4 * (q % 8)) & 15) == bool(selected & (1u << k))),
                "wrong seed status", q);
    }
    std::atomic<U> next(0);
    auto worker = [&] {
        Histogram hist{};
        for (;;) {
            U c = next.fetch_add(1);
            if (c >= classes)
                break;
            struct Arc {
                const U *row;
                const Action *frame;
                Row<8> delta;
            };
            std::array<Arc, 16> arcs;
            for (U m = 0; m < 16; ++m) {
                U code = centre[1].field(20 * (16 * c + m), 20), dest = code & 2047, a = code >> 11;
                require(dest < classes && a < frameset.size(), "centre code", c, m);
                auto &arc = arcs[m];
                arc.row = &d[dest * ranks];
                arc.frame = &frameset[a];
                for (U b = 0; b < 8; ++b)
                    arc.delta[b] = arc.frame->delta[moves[m].delta[b]];
            }
            for (U e = 0; e < ranks; ++e) {
                U x = d[c * ranks + e], live = 0;
                for (U b = 0; b < 8; ++b) {
                    U v = x >> (4 * b) & 15;
                    require(v < hist.size(), "invalid rank", c, e);
                    ++hist[v];
                    if (v && (exact || v < 10))
                        live |= 1u << b;
                }
                for (U m = 0; (exact || live) && m < 16; ++m) {
                    auto &arc = arcs[m];
                    U t = moves[m].base[e];
                    U j = arc.frame->base[t >> 3] ^ arc.frame->delta[t & 7];
                    U y = arc.row[j >> 3];
                    if constexpr (exact) {
                        // All positive distances have a descent, and one turn
                        // can never shorten the remaining distance by two.
                        for (U b = 0; b < 8; ++b) {
                            U lane = (j & 7) ^ arc.delta[b];
                            U a = (x >> (4 * b)) & 15, z = (y >> (4 * lane)) & 15;
                            require(a <= z + 1 && z <= a + 1, "nonunit arc", (c * ranks + e) * 8 + b, m);
                            live &= ~(U(z < a) << b);
                        }
                    } else {
                        for (U mask = live; mask; mask &= mask - 1) {
                            U b = __builtin_ctz(mask), lane = (j & 7) ^ arc.delta[b];
                            if ((y >> (4 * lane) & 15) < (x >> (4 * b) & 15))
                                live ^= 1u << b;
                        }
                    }
                }
                require(!live, "no decreasing physical turn at packed index, live mask",
                        c * ranks + e, live);
            }
            if (c % 100 == 0)
                std::cerr << "checked row " << c << '\n';
        }
        return hist;
    };
    std::vector<std::future<Histogram>> jobs;
    for (U i = 0; i < threads; ++i)
        jobs.push_back(std::async(std::launch::async, worker));
    Histogram hist{};
    for (auto &f : jobs) {
        auto h = f.get();
        for (U i = 0; i < h.size(); ++i)
            hist[i] += h[i];
    }
    require(hist[0] == U(__builtin_popcount(selected)), "zero set");
    if (!exact)
        require(hist[10] == 25085166 && hist[11] == 3, "histogram");
    uint64_t shallow = 0;
    for (U i = 0; i < hist.size(); ++i) {
        std::cout << "rank " << i << " slots " << hist[i] << '\n';
        if (i && i < 10)
            shallow += hist[i];
    }
    if (exact) {
        std::cout << "mask " << selected << " slots " << 8ull * d.size() << " arcs "
                  << 128ull * d.size() << " exact distances, failures 0\n";
        return;
    }
    require(shallow == 4102607604ULL, "shallow count");
    std::cout << "matched all 27 Lean seeds, checked " << classes << " rows, " << shallow
              << " shallow descents, failures 0\n";
}
#endif
} // namespace
#ifndef FTO_DESCENT_CODEC_ONLY
int main(int argc, char **argv) {
    try {
        require(argc == 3 || argc == 4, "native-descent RANKS WORKERS [SEED_MASK]");
        if (argc == 4) {
            size_t n;
            auto mask = std::stoul(argv[3], &n);
            require(!argv[3][n] && mask && mask < (1ul << 27), "seed mask");
            verify<true>(argv[1], std::stoul(argv[2]), mask);
        } else {
            verify<false>(argv[1], std::stoul(argv[2]), (1u << 27) - 1);
        }
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
#endif
