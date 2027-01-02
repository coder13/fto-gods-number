// Plan, build or audit the per-shape 31-turn finish cache on the host.
// Run from data/upper. The count files determine sizes only. The builder
// regenerates the reference masks, including those reported to be empty.
#define BACKFILL_LIBRARY
#define REPAIR_LIBRARY
#include "backfill.cpp"
#include "repair_front.cpp"
#include "finish31_pack.hpp"
#include <chrono>
#include <filesystem>
#include <omp.h>
#include <string>

namespace {
using f31::Entry;
namespace fs = std::filesystem;
static_assert(H == f31::shifts && N == f31::keys);
using Clock = std::chrono::steady_clock;
constexpr std::array<U, 4> strides{8, 16, 32, 64};
constexpr U table = 3 + 24 * 16;
bool use21(U s) { return s <= 8 || s == 10 || s == 11 || s == 19; }
struct Out {
    fs::path path;
    std::ofstream out;
    Out(fs::path file) : path(file) {
        out.exceptions(std::ios::badbit | std::ios::failbit);
        out.open(path.string() + ".part", std::ios::binary | std::ios::trunc);
    }
    template <class T> void write(const T *p, size_t n) {
        if (n)
            out.write(reinterpret_cast<const char *>(p), n * sizeof(T));
    }
    void commit() {
        out.close();
        fs::rename(path.string() + ".part", path);
    }
};
struct Summary {
    W raw = 0, canonical = 0, nonempty = 0, fail = 0, plain = 0, packed[4]{};
    void log(std::string job) const {
        std::cout << job << " raw " << raw << " canonical " << canonical << " nonempty " << nonempty
                  << " misses " << fail << " plain " << plain;
        for (U i = 0; i < 4; i++)
            std::cout << " g" << strides[i] << " " << packed[i];
        std::cout << std::endl;
    }
};
struct Plan {
    std::array<U, 81> pattern;
    std::vector<U> tags, chosen;
    std::vector<Entry> entries;
    std::vector<U> alias;
    W size = 0;
    // Normalize all 81 edge offsets using exactly the symmetries offered
    // by the original pattern table. Never infer an extra symmetry.
    Plan(const Probe &a, const Counts *data, U s, U stride, Summary &total)
        : entries(M, Entry{0, f31::absent, 0}), alias(M, f31::absent) {
        pattern.fill(Q);
        for (U q = 0; q < Q; ++q) {
            U p = PAT + 58 * q;
            if (a.t[p] >> 8 != s)
                continue;
            for (U j = 1; j <= (a.t[p] & 255); ++j) {
                U z = a.t[p + j];
                if (z < 81) {
                    check(pattern[z] == Q);
                    pattern[z] = q;
                }
            }
        }
        U tagMask = 0;
        for (U q : pattern) {
            check(q < Q);
            U p = PAT + 58 * q, mask = 0;
            for (U j = 1; j <= (a.t[p] & 255); ++j) {
                U z = a.t[p + j], g = z >> 8;
                check(g < 24 && (z & 255) < 81 && !(mask >> g & 1));
                mask |= 1u << g;
            }
            if (!tagMask)
                tagMask = mask;
            check(mask == tagMask);
        }
        for (U g = 0; g < 24; g++)
            if (tagMask >> g & 1)
                tags.push_back(g);
        check(tags.front() == 0 && tags.size() * a.t[table + 82 * s] == 24);
        for (U v = 0; v < M; ++v) {
            U best = v;
            for (U g : tags) {
                U w = a.t[SYM + M * g + v];
                check(w < M && (g || w == v));
                if (std::pair(data[w].n, w) < std::pair(data[best].n, best))
                    best = w;
            }
            alias[v] = best;
            check(data[v].n <= H);
            if (best == v)
                chosen.push_back(v);
        }
        for (U v = 0; v < M; ++v) {
            for (U g : tags)
                check(alias[a.t[SYM + M * g + v]] == alias[v]);
        }
        total.raw += M;
        total.canonical += chosen.size();
        for (U v : chosen) {
            U n = data[v].n;
            auto row = entries[v] = f31::layout(n, stride, size);
            size += f31::bytes(n, row.ell, stride);
            if (!n)
                continue;
            ++total.nonempty;
            total.fail += n;
            total.plain += H / 8;
            for (U k = 0; k < 4; ++k) {
                auto r = f31::layout(n, strides[k], 0);
                total.packed[k] += f31::bytes(n, r.ell, strides[k]);
            }
        }
    }
    // Include extremes, constants and equally spaced representatives by count.
    std::vector<U> sample(U n) const {
        std::vector<U> live;
        for (U v : chosen)
            if (entries[v].n > 0)
                live.push_back(v);
        std::sort(live.begin(), live.end(), [this](U a, U b) {
            return std::pair(entries[a].n, a) < std::pair(entries[b].n, b);
        });
        std::vector<U> res;
        for (U v : chosen)
            if (entries[v].n == 0) {
                res.push_back(v);
                break;
            }
        n = std::min<U>(n, live.size());
        for (U j = 0; j < n; ++j)
            res.push_back(live[W(j) * (live.size() - 1) / std::max(1u, n - 1)]);
        return res;
    }
};
constexpr U words = H / 32;
// Reconstruct every bit of a key with the bit-parallel ORW1 reference method.
void denseRow(const Probe &a, const Masks &m, U key, U budget, U *out, U expected) {
    std::fill_n(out, words, 0u);
    U n = 0;
    for (U c = 0; c < C; ++c) {
        Bits z = m.missing(a, key, c, budget);
        if (!z)
            continue;
        U pos = c * 81, j = pos / 32;
        n += __builtin_popcountll(W(z)) + __builtin_popcountll(W(z >> 64));
        z <<= pos % 32;
        out[j] |= U(z);
        out[j + 1] |= U(z >> 32);
        out[j + 2] |= U(z >> 64);
        if (z >> 96) {
            check(j + 3 < words);
            out[j + 3] |= U(z >> 96);
        }
    }
    check(n == expected);
}
template <U stride>
void audit(const Probe &a, const Plan &plan, U k, U budget, const U *bits, const U *encoded,
           Entry row) {
    row.offset = 0;
    for (U x = 0; x < H; ++x) {
        bool m = f31::missed<stride>(encoded, row, x);
        check(m == bool(bits[x >> 5] >> (x & 31) & 1));
    }
    W calls = 0;
    // Compare against the scalar score test without referring to the bitset
    // generator, and check acceptance by the ordinary multi-way solver.
    for (U i = 0; i < 257; ++i) {
        U x = (W(4483) * i + W(k) * 71) % H, c = x / 81, e = x % 81;
        bool hit = false;
        for (U j = a.offset[k]; j < a.offset[k + 1]; ++j) {
            U z = a.anchors[j], h = z & 0xfffff;
            hit |= (z >> 20) + a.dist[81 * a.rel[(h % C) * C + c] + a.sub[e][h / C]] <= budget;
        }
        check(hit != f31::missed<stride>(encoded, row, x));
        bool any = a.hit({plan.pattern[e], c, a.bMap[k % M]}, budget, calls);
        check(!hit || any);
        if (plan.tags.size() == 1)
            check(hit == any);
    }
}
template <U stride>
void run(const Probe &a, const Masks &m, const Plan &plan, U s, U budget, const std::string &mode,
         U samples, fs::path dest) {
    auto start = Clock::now();
    bool pilot = mode == "pilot";
    auto vs = pilot ? plan.sample(samples) : plan.chosen;
    std::vector<Entry> index = plan.entries;
    W length = plan.size;
    if (pilot) {
        length = 0;
        index.assign(M, Entry{0, f31::absent, 0});
        for (U v : vs) {
            auto &r = index[v] = plan.entries[v];
            r.offset = length;
            length += f31::bytes(r.n, r.ell, stride);
        }
    }
    std::vector<U> pool(length / 4 + 2);
    std::vector<U> reference(pilot ? W(vs.size()) * words : 0);
    std::string stem =
        std::to_string(budget) + "-" + std::to_string(s) + "-g" + std::to_string(stride);
    auto file = dest / (stem + (pilot ? ".pilot" : ".f31"));
    W header[] = {0x31464f54460001ull, budget, s, stride, vs.size(), length, pilot};
    bool replay = mode == "verify";
    if (replay) {
        In f(file.c_str());
        W got[7];
        f.read(got, 7);
        check(std::equal(got, got + 7, header));
        std::vector<Entry> gotIndex(M);
        f.read(gotIndex.data(), M);
        for (U v = 0; v < M; v++) {
            auto j = index[v], k = gotIndex[v];
            check(j.offset == k.offset && j.n == k.n && j.ell == k.ell);
        }
        f.read(pool.data(), length / 4);
        f.end();
    }
    W miss = 0;
#pragma omp parallel reduction(+ : miss)
    {
        std::vector<U> tmp(words);
#pragma omp for schedule(dynamic, 4)
        for (U i = 0; i < vs.size(); i++) {
            U v = vs[i], key = s * M + v;
            Entry r = index[v];
            U *bits = pilot ? reference.data() + W(i) * words : tmp.data();
            U *dst = pool.data() + r.offset / 4;
            denseRow(a, m, key, budget, bits, r.n);
            miss += r.n;
            if (!replay)
                f31::pack(bits, dst, r, stride);
            f31::verify(bits, dst, r, stride);
            if (pilot)
                audit<stride>(a, plan, key, budget, bits, dst, r);
        }
    }
    if (!replay) {
        Out out(file);
        out.write(header, 7);
        if (pilot) {
            for (U v : vs)
                out.write(&index[v], 1);
            out.write(vs.data(), vs.size());
            out.write(reference.data(), reference.size());
        } else
            out.write(index.data(), index.size());
        out.write(pool.data(), length / 4);
        out.commit();
    }
    std::cout << mode << " " << stem << " rows " << vs.size() << " shifts " << vs.size() * W(H)
              << " misses " << miss << " bytes " << length << " seconds "
              << std::chrono::duration<double>(Clock::now() - start).count() << std::endl;
}
} // namespace
int main(int argc, char **argv) {
    if (argc != 11) {
        std::cerr << "usage: finish31 words.bin counts22 counts21 plan|pilot|build|verify "
                     "output-dir stride pilot-rows budget(0=both) first-shape end-exclusive\n";
        return 2;
    }
    std::string mode = argv[4];
    check(mode == "plan" || mode == "pilot" || mode == "build" || mode == "verify");
    U stride = std::stoul(argv[6]), samples = std::stoul(argv[7]), b = std::stoul(argv[8]),
      first = std::stoul(argv[9]), end = std::stoul(argv[10]);
    check((b == 0 || b == 21 || b == 22) && first < end && end <= 27 &&
          (mode != "pilot" || samples >= 2));
    check(std::find(strides.begin(), strides.end(), stride) != strides.end());
    if (mode == "build" || mode == "pilot")
        fs::create_directories(argv[5]);
    Probe a(argv[1], false);
    Masks masks(a);
    for (U c = 0; c < C; ++c)
        check(a.sym[24 * c] == c);
    for (U i = 0; i < 16; ++i)
        check(a.t[3 + i] == i);
    Summary total;
    std::vector<Counts> data(N);
    for (U budget : {22u, 21u}) {
        if (b && b != budget)
            continue;
        In f(argv[budget == 22 ? 2 : 3]);
        f.read(data.data(), N);
        f.end();
        for (U s = first; s < end; ++s) {
            if (budget == 21 && !use21(s))
                continue;
            Plan plan(a, data.data() + s * M, s, stride, total);
            if (mode == "plan") {
                std::cout << "plan " << budget << " shape " << s << " rows " << plan.chosen.size()
                          << " bytes " << plan.size << std::endl;
                continue;
            }
#define RUN(G)                                                                                     \
    if (stride == G)                                                                               \
    run<G>(a, masks, plan, s, budget, mode, samples, argv[5])
            RUN(8);
            RUN(16);
            RUN(32);
            RUN(64);
#undef RUN
        }
    }
    total.log("planned");
}
