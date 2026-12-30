// Transpose the uniform sieve. Row y contains the 960 truth values
// [y c^-1 in U]. A word with relative action h selects row y h.
// Audit and capture use the original column order. The fast path
// groups nearby corners and rechecks surviving words in full.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#endif
using U = uint32_t;
using Perm = std::array<uint8_t, 12>;
constexpr U M = 369600, K = 960, L = 32, P = 32, R = 4096;
#define CHECK(x)                                                                                   \
    do {                                                                                           \
        if (!(x)) {                                                                                \
            std::fprintf(stderr, "failed %s at line %d\n", #x, __LINE__);                          \
            std::abort();                                                                          \
        }                                                                                          \
    } while (0)

template <class T> T get(FILE *file) {
    T t{};
    CHECK(std::fread(&t, sizeof(t), 1, file) == 1);
    return t;
}
Perm permutation(FILE *file) {
    auto p = get<Perm>(file);
    U bits = 0;
    for (auto i : p) {
        CHECK(i < 12);
        bits |= 1u << i;
    }
    CHECK(bits == 4095);
    return p;
}
struct Plan {
    U slot, n, pending;
    Perm first;
    Perm h[P];
};
// The multiplicity vector of the low six colours is determined by
// the high six. Order the low halves within their multiplicity class.
U signature(U x) {
    U s = 0;
    for (int j = 0; j < 6; ++j) {
        s += 1u << ((x & 3) * 4);
        x >>= 2;
    }
    return s;
}
struct Rank {
    U base[R], offset[R];
    std::vector<U> colours;
    Rank() {
        U size[65536]{};
        for (U b = 0; b < R; ++b)
            offset[b] = size[signature(b)]++;
        for (U a = 0; a < R; ++a) {
            base[a] = colours.size();
            U p = signature(a);
            for (U b = 0; b < R; ++b)
                if (p + signature(b) == 0x3333) {
                    CHECK(base[a] + offset[b] == colours.size());
                    colours.push_back((a << 12) | b);
                }
        }
        CHECK(colours.size() == M);
    }
    U index(U x) const { return base[x >> 12] + offset[x & 4095]; }
};
struct Gather {
    U t[3][256];
    explicit Gather(Perm h) {
        std::array<U, 12> d{};
        for (int i = 0; i < 12; ++i)
            d[h[i]] = i * 2;
        for (U a = 0; a < 3; ++a)
            for (U b = 0; b < 256; ++b) {
                U v = 0;
                for (U j = 0; j < 4; ++j)
                    v |= ((b >> (2 * j)) & 3) << d[4 * a + j];
                t[a][b] = v;
            }
    }
    U operator()(U c) const { return t[0][c & 255] | t[1][(c >> 8) & 255] | t[2][c >> 16]; }
};

#ifndef GROUP
#define GROUP 8
#endif
#ifndef SLOT_TILE
#define SLOT_TILE 16
#endif
#ifndef PREFIX
#define PREFIX 4
#endif
constexpr U G = GROUP, W = L / G;
static_assert((G == 4 || G == 8) && PREFIX >= 1 && PREFIX <= W && SLOT_TILE > 0);
// Consecutive groups were formed by repeatedly pairing groups with
// the smallest failure union. Correctness requires only a permutation.
// clang-format off
constexpr U order[] = {
926,392,936,591,792,603,906,261,
910,652,932,559,681,616,935,624,
904,181,946,615,286,258,795,610,
894,490,925,301,361,146,432,138,
890,502,930,346,651,607,783,330,
887,684,958,770,345,285,701,568,
881,649,937,284,815,653,839,455,
880,508,883,660,814,648,956,742,
874,612,951,809,581,185,849,627,
865,772,870,557,641,551,922,563,
859,293,927,469,654,176,781,265,
846,463,929,336,800,622,942,646,
844,47,912,442,332,68,857,470,
842,673,899,738,797,50,875,613,
836,710,847,734,450,203,898,268,
834,448,866,430,479,145,596,585,
832,638,850,505,659,513,943,683,
830,698,852,511,453,134,955,745,
829,693,858,368,404,151,889,476,
823,806,903,159,626,264,905,501,
821,270,862,276,547,393,629,58,
819,663,947,625,226,43,328,207,
818,811,877,655,798,500,886,678,
817,647,863,824,732,191,882,658,
816,657,831,439,565,319,672,57,
810,22,838,669,485,245,813,532,
808,315,908,671,562,41,945,287,
803,333,878,633,288,102,723,129,
799,17,820,348,373,249,466,222,
791,62,871,605,98,26,670,369,
788,595,869,429,771,561,900,459,
787,302,940,391,428,308,949,901,
780,747,933,643,589,539,864,410,
779,512,891,702,491,253,746,600,
778,572,790,601,451,165,833,703,
775,569,953,768,362,296,617,139,
774,567,812,289,650,329,733,192,
767,279,851,115,349,79,766,543,
760,536,861,394,212,10,827,666,
755,529,895,390,303,247,548,107,
749,583,855,522,256,34,879,636,
748,37,892,281,137,56,367,109,
744,316,753,300,436,187,841,372,
743,576,916,598,728,157,750,510,
736,205,801,194,635,4,754,527,
735,196,917,620,351,1,468,225,
729,169,785,590,375,252,431,311,
720,106,804,322,515,499,594,592,
711,218,884,661,340,223,679,334,
709,214,825,682,337,11,708,71,
700,619,853,518,493,120,835,449,
691,95,873,474,355,229,486,246,
688,63,868,412,238,27,782,582,
687,44,934,262,632,15,840,370,
686,66,828,339,386,263,689,65,
685,352,726,148,426,177,845,727,
677,550,931,458,409,96,740,213,
675,123,680,172,422,99,902,292,
668,381,758,533,444,324,944,471,
664,5,885,462,358,33,400,131,
662,144,909,769,579,32,896,725,
645,614,876,621,566,36,761,537,
644,170,763,514,521,42,540,481,
642,599,807,314,630,29,802,506,
639,6,756,374,244,92,706,199,
637,631,826,304,387,132,716,75,
634,202,777,571,560,189,611,186,
623,142,805,628,484,61,938,640,
608,116,656,125,472,89,793,437,
606,161,796,320,597,227,737,206,
604,18,722,113,97,25,692,516,
602,434,786,552,498,3,699,158,
593,9,948,388,440,231,789,384,
588,556,759,503,427,178,921,535,
580,201,920,523,534,517,914,546,
574,124,718,87,360,88,465,221,
573,135,893,712,389,266,952,784,
564,182,776,570,452,237,697,133,
558,282,867,577,435,154,696,507,
554,150,704,180,416,295,752,519,
549,153,676,545,406,350,724,130,
538,126,713,224,255,30,445,197,
528,294,587,82,415,164,477,235,
525,112,854,520,383,260,939,447,
504,81,694,118,272,141,541,117,
497,220,584,555,331,204,707,200,
496,219,526,364,382,259,954,856,
495,166,911,376,312,183,848,730,
494,64,695,121,267,136,765,542,
478,236,578,171,421,251,425,104,
473,230,714,59,299,233,357,356,
460,215,464,195,323,73,342,327,
457,105,719,90,363,8,480,239,
423,100,843,482,127,28,751,524,
420,149,424,103,385,40,919,280,
414,163,530,122,283,250,405,152,
413,162,418,167,297,291,553,179,
408,228,705,674,399,35,417,156,
407,155,438,111,240,84,915,575,
403,12,443,76,402,93,950,741,
397,274,959,837,306,23,618,143,
396,86,757,531,298,85,380,257,
379,193,446,198,326,70,913,441,
377,55,667,366,365,91,419,168,
371,114,489,77,359,234,717,78,
354,74,690,94,310,72,488,173,
353,305,456,211,338,21,928,275,
347,0,918,278,51,45,924,395,
344,217,721,108,101,48,762,277,
343,16,461,216,318,20,822,665,
341,31,731,174,290,52,411,160,
335,110,454,208,190,38,907,509,
325,69,888,378,269,175,773,398,
321,241,487,248,313,7,433,184,
317,188,794,609,83,49,483,242,
309,39,739,210,67,13,897,544,
307,209,957,860,271,140,475,232,
273,119,941,467,80,24,715,60,
243,46,401,147,19,2,923,764,
128,54,492,254,53,14,872,586,
};
// clang-format on
static_assert(sizeof(order) == K * sizeof(U));
void write_pairs(FILE *save, const Plan &p, std::vector<U>::iterator first,
                 std::vector<U>::iterator end) {
    CHECK(p.pending && end - first == p.pending);
    std::sort(first, end);
    CHECK(std::adjacent_find(first, end) == end && *(end - 1) < K * M);
    U row[] = {p.slot, p.n, p.pending};
    CHECK(std::fwrite(row, 4, 3, save) == 3);
    CHECK(std::fwrite(p.first.data(), 1, 12, save) == 12);
    CHECK(std::fwrite(p.h + 1, 12, p.n - 1, save) == p.n - 1);
    CHECK(std::fwrite(&*first, 4, p.pending, save) == p.pending);
}
struct Instance {
    Rank rank;
    std::vector<Plan> plans;
    std::vector<U> masks;
    U failures;
    explicit Instance(FILE *f, bool reorder) : masks(M * L, 0) {
        CHECK(get<U>(f) == 0x31534c50);
        auto n = get<U>(f);
        failures = get<U>(f);
        CHECK(n > 0 && n <= 25085166 && failures <= M);
        std::vector<U> bad(1u << 19, 0);
        for (U i = 0; i < failures; ++i) {
            U x = get<U>(f);
            CHECK(x < (1u << 24) && rank.index(x) < M && rank.colours[rank.index(x)] == x);
            CHECK((bad[x >> 5] & (1u << (x & 31))) == 0);
            bad[x >> 5] |= 1u << (x & 31);
        }
        std::vector<Perm> corners(K);
        std::vector<bool> seen(K);
        for (auto &c : corners)
            c = permutation(f);
        for (auto k : order) {
            CHECK(k < K && !seen[k]);
            seen[k] = true;
        }
        // Build 32 adjacent columns together for sequential writes.
        for (U b = 0; b < K / 32; ++b) {
            std::vector<Gather> cols;
            for (U j = 0; j < 32; ++j)
                cols.emplace_back(corners[reorder ? order[32 * b + j] : 32 * b + j]);
            uint64_t total = 0;
            for (U i = 0; i < M; ++i) {
                U x = rank.colours[i], v = 0;
                for (U j = 0; j < 32; ++j) {
                    U y = cols[j](x);
                    v |= ((bad[y >> 5] >> (y & 31)) & 1u) << j;
                }
                masks[i * L + b] = v;
                total += __builtin_popcount(v);
            }
            CHECK(total == 32 * failures);
        }
        plans.resize(n);
        for (auto &p : plans) {
            p.slot = get<U>(f);
            p.n = get<U>(f);
            CHECK(p.n <= P);
            if (!p.n)
                continue;
            p.first = permutation(f);
            for (U i = 0; i < 12; ++i)
                p.h[0][i] = i;
            for (U j = 1; j < p.n; ++j)
                p.h[j] = permutation(f);
        }
        CHECK(std::fgetc(f) == EOF);
        std::fclose(f);
    }
    void cpu(const Plan &p, U *hist, std::vector<U> *pairs = nullptr) const {
        std::vector<Gather> lut;
        lut.reserve(p.n - 1);
        for (U j = 1; j < p.n; ++j)
            lut.emplace_back(p.h[j]);
        for (U i = 0; i < M; ++i) {
            U live[L];
            std::memcpy(live, &masks[L * i], sizeof(live));
            for (U j = 1; j < p.n; ++j) {
                U row = rank.index(lut[j - 1](rank.colours[i])), count = 0;
                for (U b = 0; b < K / 32; ++b) {
                    live[b] &= masks[row * L + b];
                    count += __builtin_popcount(live[b]);
                }
                if (!count)
                    break;
                hist[j] += count;
            }
            if (pairs) {
                for (U b = 0; b < K / 32; ++b)
                    for (U v = live[b]; v; v &= v - 1) {
                        CHECK(pairs->size() < p.pending);
                        pairs->push_back((32 * b + __builtin_ctz(v)) * M + i);
                    }
            }
        }
        hist[0] = failures * K;
    }
};
#ifdef __CUDACC__
#define CUDA(x)                                                                                    \
    do {                                                                                           \
        auto err = (x);                                                                            \
        if (err != cudaSuccess) {                                                                  \
            std::fprintf(stderr, "CUDA %d %s\n", __LINE__, cudaGetErrorString(err));               \
            std::abort();                                                                          \
        }                                                                                          \
    } while (0)
template <class T> T *upload(const T *h, size_t n) {
    T *d = nullptr;
    CUDA(cudaMalloc(&d, n * sizeof(T)));
    CUDA(cudaMemcpy(d, h, n * sizeof(T), cudaMemcpyHostToDevice));
    return d;
}
// Split each gather into a shuffle within the first eight positions
// and one across that result and the last four.
struct Shuffle {
    U a, b, c;
};
U selectors(const Perm &h, U off) {
    U s = 0;
    for (U i = 0; i < 4; ++i) {
        U k = h[off + i];
        s |= (k & 7) << (4 * i);
        s |= (k < 8 ? i : k - 4) << (16 + 4 * i);
    }
    return s;
}
__device__ inline U apply4(uint3 x, U sel) {
    U w = __byte_perm(__byte_perm(x.x, x.y, sel), x.z, sel >> 16);
    return (w * 0x01041040u) >> 24;
}
__device__ __forceinline__ U transform(uint3 x, Shuffle h, const U *rank) {
    U b = apply4(x, h.a) | (apply4(x, h.b) << 8) | (apply4(x, h.c) << 16);
    return rank[b >> 12] + rank[R + (b & 4095)];
}
// Each subwarp holds one row of group bits. OR within a group can
// only add candidates. Recheck a whole 32-corner word whenever any
// of its groups survives. Each word belongs to exactly one lane.
__global__ void grouped(const U *__restrict__ masks, const U *__restrict__ small,
                        const uint3 *__restrict__ y, const U *__restrict__ rank,
                        const Shuffle *__restrict__ ops, const U *__restrict__ len, U *out,
                        U slots) {
    U slot = blockIdx.y * SLOT_TILE + blockIdx.x % SLOT_TILE;
    U i = (blockIdx.x / SLOT_TILE) * (blockDim.x / W) + threadIdx.x / W;
    if (slot >= slots || i >= M)
        return;
    U n = len[slot];
    if (!n)
        return;
    U lane = threadIdx.x % W;
    U group = ((1u << W) - 1) << ((threadIdx.x & 31) - lane);
    uint3 x = y[i];
    auto op = ops + slot * L;
    U live = ~0u;
    if (n > 8) {
        live = small[W * i + lane];
        U r = transform(x, op[lane], rank);
        U v[PREFIX];
#pragma unroll
        for (int k = 1; k < PREFIX; ++k) {
            U row = __shfl_sync(group, r, k, W);
            v[k] = __ldcg(small + W * row + lane);
        }
#pragma unroll
        for (int k = 1; k < PREFIX; ++k)
            live &= v[k];
        for (U j = PREFIX; j < n; ++j) {
            if (!__any_sync(group, live != 0))
                return;
            if (j % W == 0)
                r = transform(x, op[j + lane], rank); // ops padded to 32 entries
            U row = __shfl_sync(group, r, j % W, W);
            if (live)
                live &= __ldcg(small + W * row + lane);
        }
    }
    // No warp intrinsics beyond this point. Use the unfiltered exact
    // check directly for short plans, including the single-row case.
    if (!live)
        return;
    U count = 0;
    for (U w = 0; w < G; ++w) {
        constexpr U bits = 32 / G;
        if ((live >> (w * bits)) & ((1u << bits) - 1)) {
            U b = lane * G + w;
            U keep = masks[L * i + b];
            for (U j = 1; keep && j < n; ++j)
                keep &= masks[L * transform(x, op[j], rank) + b];
            count += __popc(keep);
        }
    }
    if (count)
        atomicAdd(out + P * slot + n - 1, count);
}
template <bool audit, bool capture = false>
__global__ void intersect(const U *__restrict__ masks, const uint3 *__restrict__ y,
                          const U *__restrict__ rank, const Shuffle *__restrict__ ops,
                          const U *__restrict__ len, U *out, const U *offset = nullptr,
                          U *pairs = nullptr) {
    U tid = blockIdx.x * blockDim.x + threadIdx.x;
    U i = tid >> 5, lane = tid & 31, slot = blockIdx.y;
    if (i >= M)
        return;
    U n = len[slot];
    if (!n)
        return;
    U r = 0;
    if (lane < n) {
        auto h = ops[slot * L + lane];
        auto x = y[i];
        U b = apply4(x, h.a) | (apply4(x, h.b) << 8) | (apply4(x, h.c) << 16);
        r = rank[b >> 12] + rank[R + (b & 4095)];
    }
    U live = masks[L * i + lane];
    for (U j = 1; j < n; ++j) {
        U row = __shfl_sync(0xffffffff, r, j);
        if (live)
            live &= masks[row * L + lane];
        if (!__any_sync(0xffffffff, live != 0))
            return;
        if (audit) {
            U count = __popc(live);
            for (U d = 16; d > 0; d >>= 1)
                count += __shfl_down_sync(0xffffffff, count, d);
            if (!lane)
                atomicAdd(out + P * slot + j, count);
        }
    }
    if (!audit && live) {
        U j = atomicAdd(out + P * slot + n - 1, __popc(live));
        if (capture) {
            j += offset[slot];
            while (live) {
                U c = 32 * lane + __ffs(live) - 1;
                if (j < offset[slot + 1])
                    pairs[j++] = c * M + i;
                live &= live - 1;
            }
        }
    }
}
void gpu(const Instance &x, std::vector<U> &out, bool audit, FILE *save) {
    std::vector<uint3> expanded;
    auto expand = [](U b) {
        return (b & 3) | ((b & 12) << 6) | ((b & 48) << 12) | ((b & 192) << 18);
    };
    for (U z : x.rank.colours)
        expanded.push_back({expand(z), expand(z >> 8), expand(z >> 16)});
    std::vector<U> rank(x.rank.base, x.rank.base + R);
    rank.insert(rank.end(), x.rank.offset, x.rank.offset + R);
    auto m = upload(x.masks.data(), x.masks.size());
    U *small = nullptr;
    if (!audit && !save) {
        std::vector<U> folded(M * W);
        for (U i = 0; i < M * W; ++i) {
            U live = 0;
            for (U j = 0; j < 32; ++j)
                if ((x.masks[G * i + j * G / 32] >> ((j * G) % 32)) & ((1u << G) - 1))
                    live |= 1u << j;
            folded[i] = live;
        }
        small = upload(folded.data(), folded.size());
    }
    auto y = upload(expanded.data(), expanded.size());
    auto d = upload(rank.data(), rank.size());
    constexpr U batch = 4096;
    for (U start = 0; start < x.plans.size(); start += batch) {
        U n = std::min<U>(batch, x.plans.size() - start);
        std::vector<U> offsets(1, 0);
        if (save) {
            for (U i = 0; i < n; ++i) {
                uint64_t next = uint64_t(offsets.back()) + x.plans[start + i].pending;
                CHECK(next <= 16000000);
                offsets.push_back(U(next));
            }
        }
        std::vector<Shuffle> ops(n * L);
        std::vector<U> len(n);
        for (U i = 0; i < n; ++i) {
            const auto &p = x.plans[start + i];
            len[i] = p.n;
            for (U k = 0; k < p.n; ++k) {
                auto h = p.h[k];
                ops[L * i + k] = {selectors(h, 0), selectors(h, 4), selectors(h, 8)};
            }
        }
        auto a = upload(ops.data(), ops.size());
        auto l = upload(len.data(), len.size());
        auto dst = out.data() + P * start;
        auto t = upload(dst, n * P);
        constexpr U threads = 128;
        dim3 grid((M * 32 + threads - 1) / threads, n);
        if (save) {
            auto off = upload(offsets.data(), n + 1);
            std::vector<U> pairs(offsets.back());
            auto buff = upload(pairs.data(), pairs.size());
            intersect<false, true><<<grid, threads>>>(m, y, d, a, l, t, off, buff);
            CUDA(cudaGetLastError());
            CUDA(cudaMemcpy(pairs.data(), buff, pairs.size() * sizeof(U), cudaMemcpyDeviceToHost));
            CUDA(cudaFree(off));
            CUDA(cudaFree(buff));
            for (U i = 0; i < n; ++i) {
                auto &p = x.plans[start + i];
                auto first = pairs.begin() + offsets[i], end = pairs.begin() + offsets[i + 1];
                write_pairs(save, p, first, end);
            }
        } else if (audit)
            intersect<true><<<grid, threads>>>(m, y, d, a, l, t);
        else {
            dim3 tiles(((M * W + threads - 1) / threads) * SLOT_TILE,
                       (n + SLOT_TILE - 1) / SLOT_TILE);
            grouped<<<tiles, threads>>>(m, small, y, d, a, l, t, n);
        }
        CUDA(cudaGetLastError());
        CUDA(cudaMemcpy(dst, t, n * P * sizeof(U), cudaMemcpyDeviceToHost));
        for (U i = 0; i < n; ++i) {
            if (save)
                CHECK(dst[P * i + len[i] - 1] == x.plans[start + i].pending);
            if (len[i] > 1 || audit)
                dst[P * i] = x.failures * K;
        }
        CUDA(cudaFree(a));
        CUDA(cudaFree(l));
        CUDA(cudaFree(t));
    }
    if (small)
        CUDA(cudaFree(small));
    CUDA(cudaFree(m));
    CUDA(cudaFree(y));
    CUDA(cudaFree(d));
}
#endif
int main(int argc, char **argv) {
    bool capture = argc == 6 && !std::strcmp(argv[2], "capture");
    CHECK(argc == 3 || capture);
    auto f = std::fopen(argv[1], "rb");
    CHECK(f);
    Instance x(f, !std::strcmp(argv[2], "fast"));
    FILE *save = nullptr;
    if (capture) {
        auto counts = std::fopen(argv[3], "r");
        CHECK(counts);
        U limit = std::stoul(argv[4]);
        std::vector<Plan> subset;
        for (auto p : x.plans) {
            U s, n;
            int v;
            CHECK(std::fscanf(counts, "%u %u %d", &s, &n, &v) == 3);
            CHECK(s == p.slot && n == p.n && (n ? v >= 0 && U(v) <= x.failures * K : v == -1));
            if (v <= 0 || U(v) > limit)
                continue;
            p.pending = v;
            subset.push_back(p);
        }
        int extra;
        CHECK(std::fscanf(counts, "%d", &extra) == EOF);
        std::fclose(counts);
        x.plans.swap(subset);
        save = std::fopen(argv[5], "wb");
        CHECK(save);
        U header[] = {0x31525053, static_cast<U>(x.plans.size()), x.failures};
        CHECK(std::fwrite(header, 4, 3, save) == 3);
    }
    auto start = std::chrono::steady_clock::now();
    std::vector<U> result(x.plans.size() * P, 0);
    bool full = !std::strcmp(argv[2], "cpu") || !std::strcmp(argv[2], "audit");
    CHECK(full || capture || !std::strcmp(argv[2], "fast"));
#ifdef __CUDACC__
    if (std::strcmp(argv[2], "cpu"))
        gpu(x, result, full, save);
    else
#endif
    {
        std::vector<U> pairs;
        for (U i = 0; i < x.plans.size(); ++i) {
            const auto &p = x.plans[i];
            if (!p.n)
                continue;
            pairs.clear();
            auto hist = result.data() + i * P;
            x.cpu(p, hist, save ? &pairs : nullptr);
            if (save) {
                CHECK(hist[p.n - 1] == p.pending);
                write_pairs(save, p, pairs.begin(), pairs.end());
            }
        }
    }
    if (save)
        CHECK(std::fclose(save) == 0);
    double seconds =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    std::fprintf(stderr, "%zu slots in %.6f seconds, %.2f slots/s\n", x.plans.size(), seconds,
                 x.plans.size() / seconds);
    for (U i = 0; i < x.plans.size(); ++i) {
        auto &p = x.plans[i];
        if (!p.n) {
            std::printf("%u 0 -1\n", p.slot);
            continue;
        }
        auto hist = &result[P * i];
        CHECK(hist[0] == x.failures * K);
        std::printf("%u %u %u", p.slot, p.n, hist[p.n - 1]);
        if (full)
            for (U j = 1; j < p.n; ++j) {
                CHECK(hist[j] <= hist[j - 1]);
                std::printf(" %u", hist[j]);
            }
        std::puts("");
    }
}
