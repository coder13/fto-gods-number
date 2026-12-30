// Transpose the uniform sieve. Row y contains the 960 truth values
// [y c^-1 in U]. A word with relative action h selects row y h.
// One warp intersects all the rows for a single y and a single plan.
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

struct Instance {
    Rank rank;
    std::vector<Plan> plans;
    std::vector<U> masks;
    U failures;
    explicit Instance(FILE *f) : masks(M * L, 0) {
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
        // Build 32 adjacent columns together for sequential writes.
        for (U b = 0; b < K / 32; ++b) {
            std::vector<Gather> cols;
            for (U j = 0; j < 32; ++j)
                cols.emplace_back(permutation(f));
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
    void cpu(const Plan &p, U *hist) const {
        std::vector<Gather> lut;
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
                std::sort(first, end);
                CHECK(std::adjacent_find(first, end) == end && *(end - 1) < K * M);
                U row[] = {p.slot, p.n, p.pending};
                CHECK(std::fwrite(row, 4, 3, save) == 3);
                CHECK(std::fwrite(p.first.data(), 1, 12, save) == 12);
                CHECK(std::fwrite(p.h + 1, 12, p.n - 1, save) == p.n - 1);
                CHECK(std::fwrite(&*first, 4, p.pending, save) == p.pending);
            }
        } else if (audit)
            intersect<true><<<grid, threads>>>(m, y, d, a, l, t);
        else
            intersect<false><<<grid, threads>>>(m, y, d, a, l, t);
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
    Instance x(f);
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
    if (!std::strcmp(argv[2], "cpu")) {
        for (U i = 0; i < x.plans.size(); ++i)
            if (x.plans[i].n)
                x.cpu(x.plans[i], result.data() + i * P);
    } else {
#ifdef __CUDACC__
        CHECK(full || capture || !std::strcmp(argv[2], "fast"));
        gpu(x, result, full, save);
        if (save)
            CHECK(std::fclose(save) == 0);
#else
        CHECK(false);
#endif
    }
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
