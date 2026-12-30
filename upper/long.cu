// CUDA orbit census for Chen radius 0. Retain a single shortest observed
// anchor per normalized orbit, with smallest edge offset as a tie breaker.
// With -DMULTI=96 also intersect up to 96 distinct witnesses per orbit.
// The CPU prefix scan stops at depth 8 or 9, so every orbit it hits is covered.
#if defined(EIGHT) || defined(ORBIT_LEN)
// Extend the lifted table. A late GPU suffix has at most eight turns,
// so only earlier starts can cross a jump longer than eight.
#define SEVEN
#endif
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#include <string>
#include <vector>

using U = uint32_t;
using W = uint64_t;
constexpr U Q = 37260, C = 11520, M = 369600, H = C * 81, N = 27 * M;
constexpr U ORB = 3 + 24 * 16, HIST = ORB + 27 * 82, PAT = HIST + 12 * 81, COR = PAT + 58 * Q,
            TREE = COR + C * 16, RANK = TREE + 2 * H, SYM = RANK + (1 << 24), END = SYM + 24 * M;
#ifdef DEEP
constexpr U CUT = 9;
#else
constexpr U CUT = 8;
#endif
#define OK(x)                                                                                      \
    do {                                                                                           \
        if (!(x)) {                                                                                \
            fprintf(stderr, "check failed at %d: %s\n", __LINE__, #x);                             \
            exit(1);                                                                               \
        }                                                                                          \
    } while (0)
#define GPU(x)                                                                                     \
    do {                                                                                           \
        auto err = (x);                                                                            \
        if (err != cudaSuccess) {                                                                  \
            fprintf(stderr, "%d %s\n", __LINE__, cudaGetErrorString(err));                         \
            exit(1);                                                                               \
        }                                                                                          \
    } while (0)
#define HD __host__ __device__ __forceinline__
#if defined(TRACE_SCORES) || defined(RECOVER_WORDS)
#if !defined(MULTI) || MULTI != 96 || !defined(ORBIT_LEN) || ORBIT_LEN != 9
#error "Use the orbit9 MULTI=96 configuration"
#endif
#if defined(TRACE_SCORES) && defined(RECOVER_WORDS)
#error "Build the two trace passes separately"
#endif
#endif
struct Pos {
    U q, c, b, run, last;
#ifdef RECOVER_WORDS
    U hi = 0, lo = 0;
#endif
};
HD U lowBit(U x) {
#ifdef __CUDA_ARCH__
    return __ffs(x) - 1;
#else
    return __builtin_ctz(x);
#endif
}
HD U pop(U x) {
#ifdef __CUDA_ARCH__
    return __popc(x);
#else
    return __builtin_popcount(x);
#endif
}
HD U pick(const U *t, Pos x) { return t[PAT + 58 * x.q + 25 + x.last] & t[TREE + 2 * x.run + 1]; }
HD Pos moveTo(const U *t, Pos x, U m, U dest) {
    U k = t[COR + 16 * x.c + m];
    U i = (k >> 16) & 31, j = (k >> 21) & 31, l = k >> 26;
    U a = x.b >> i, b = x.b >> j, c = x.b >> l;
    U y = x.b ^ (((a ^ b) & 3) << i) ^ (((b ^ c) & 3) << j) ^ (((c ^ a) & 3) << l);
    U z = TREE + x.run * 2;
    U r = (t[1] >> m & 1) ? 0 : t[z] + pop(t[z + 1] & ~t[1] & ((1u << m) - 1));
#ifdef RECOVER_WORDS
    return {dest & 65535, k & 65535, y, r, m, (x.hi << 4) | (x.lo >> 28), (x.lo << 4) | m};
#else
    return {dest & 65535, k & 65535, y, r, m};
#endif
}
#ifdef RECOVER_WORDS
#include "recover_words.cuh"
#endif
HD void record(const U *t, U *out, Pos x, U depth) {
    U v = t[RANK + x.b];
    U p = PAT + x.q * 58, w = t[p], offset = (w >> 8) * M;
    for (int j = 0; j < (w & 255); j++) {
        U m = t[p + j + 1], key = offset + t[SYM + (m >> 8) * M + v];
        [[maybe_unused]] U score = (depth << 8) | (m & 255);
#ifdef __CUDA_ARCH__
#ifdef MULTI
        U corner = t[END + 24 * x.c + (m >> 8)];
        U index = C * (m & 255) + corner;
        U slot = __umulhi(index * 2654435761u, (U)MULTI);
#ifdef RECOVER_WORDS
        recover(out, key, slot, (depth << 20) | index, (W(x.hi) << 32) | x.lo);
#else
        atomicMin(&out[key * MULTI + slot], (depth << 20) | index);
#endif
#else
        atomicMin(&out[key], score);
#endif
#else
        OK(v < M && key < N);
#if defined(TRACE_SCORES) || defined(RECOVER_WORDS)
        U index = C * (m & 255) + t[END + 24 * x.c + (m >> 8)];
        U full = (depth << 20) | index;
#ifdef RECOVER_WORDS
        OK(!x.hi && depth <= CUT);
        if (full < out[key])
            prefixWords[key] = x.lo;
#endif
        out[key] = std::min(full, out[key]);
#else
        out[key] = std::min(score, out[key]);
#endif
#endif
    }
}
#ifdef RETURNS
#include "returns.cuh"
#endif
#ifdef SEVEN
#if !defined(REPEAT) || RETURNS != 2
#error "SEVEN requires repeated short returns"
#endif
// Separately schedule long excursions crossing the depth-eight split.
// Materializing their endpoints on the host would require tens of GiB.
std::array<std::vector<Pos>, CUT> middle;
#ifdef ORBIT_LEN
#include "orbit_returns.cuh"
#else
#include "long_returns.cuh"
HD U longRow(U code) { return code >> 8; }
HD Jump liftedJump(const U *t, U code, U i) {
    U h = t[JUMPS + 2 * i];
    return {h >> 16, t[LIFT + 81 * (h & 65535) + (code & 255)], t[JUMPS + 2 * i + 1]};
}
#endif
#endif
void prefix(const U *t, U *out, std::vector<Pos> &seeds, Pos x, U d, U stab, bool used = false) {
#ifdef RETURNS
    if (used && d >= CUT) {
        OK(d < crossed.size());
        crossed[d].push_back(x);
        return;
    }
#endif
    if (!d || (t[1] >> x.last & 1))
        record(t, out, x, d);
    if (d == CUT) {
        seeds.push_back(x);
        return;
    }
#ifdef RETURNS
#ifndef REPEAT
    if (!used)
#endif
        for (U i = t[INDEX + x.q]; i < t[INDEX + x.q + 1]; i++) {
            Jump j = jump(t, i);
            if (canStart(t, x, j.word & 15))
                prefix(t, out, seeds, applyJump(t, x, j), d + j.cost, 0, true);
        }
#endif
#ifdef SEVEN
    if (d >= 4)
        middle[d].push_back(x);
    else {
#if defined(ORBIT_LEN) && ORBIT_LEN == 10
        // Starting at depth two or three, the final ten-turn block has
        // its own GPU pass to avoid materializing its endpoints on the host.
        if (d >= 2)
            middle[d].push_back(x);
#endif
        U code = t[CODE + x.q], row = longRow(code);
        for (U i = t[OFF + row]; i < t[OFF + row + 1]; ++i) {
            auto j = liftedJump(t, code, i);
#if defined(ORBIT_LEN) && ORBIT_LEN == 10
            if (d >= 2 && j.cost == 10)
                break;
#endif
            if (canStart(t, x, j.word & 15))
                prefix(t, out, seeds, applyJump(t, x, j), d + j.cost, 0, true);
        }
    }
#endif
    for (U s = pick(t, x); s;) {
        U m = lowBit(s);
        s &= s - 1;
        U next = 0;
        for (U k = stab; k; k &= k - 1) {
            U g = lowBit(k), n = t[3 + 16 * g + m];
            if (m == n)
                next |= 1 << g;
            else
                s &= ~(1u << n);
        }
        U dst = t[PAT + 58 * x.q + 42 + m];
        OK(dst != ~0u);
        prefix(t, out, seeds, moveTo(t, x, m, dst), d + 1, next, used);
    }
}
template <int Rem>
__device__ __forceinline__ void descend(const U *__restrict__ t, U *out, Pos x, U depth) {
    U choices = pick(t, x), bm = t[1];
    if (Rem == 1)
        choices &= bm;
    for (U s = choices; s; s &= s - 1) {
        U m = lowBit(s), dst = t[PAT + 58 * x.q + 42 + m];
        bool b = (bm >> m) & 1;
        if (Rem == 2 && !b && !((dst >> 16) & bm))
            continue;
        Pos y = moveTo(t, x, m, dst);
        if (b)
            record(t, out, y, depth + 1);
        if constexpr (Rem > 1)
            descend<Rem - 1>(t, out, y, depth + 1);
    }
}
#ifdef RETURNS
#include "return_kernels.cuh"
#endif
template <int Rem> __global__ void launch(const U *t, U *out, const Pos *seeds, U len) {
    U id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id < len)
#ifdef RETURNS
        withReturn<Rem>(t, out, seeds[id], CUT);
#else
        descend<Rem>(t, out, seeds[id], CUT);
#endif
}
template <class T> T *upload(const std::vector<T> &v) {
    T *p;
    GPU(cudaMalloc(&p, sizeof(T) * v.size()));
    GPU(cudaMemcpy(p, v.data(), sizeof(T) * v.size(), cudaMemcpyHostToDevice));
    return p;
}
U plus(U a, U b) {
    U z = 0;
    for (U p = 1; p <= 27; p *= 3)
        z += ((a / p % 3 + b / p % 3) % 3) * p;
    return z;
}
void census(const U *t, const std::vector<U> &out, int top) {
    W hist[18] = {}, full[27] = {}, left[27] = {};
    W miss[18] = {};
    for (U i = 0; i < 27; i++) {
        U p = ORB + i * 82, weight = t[p];
        W counts[18][81] = {};
        for (U v = 0; v < M; v++) {
            U score = out[i * M + v], d = score == ~0u ? 17 : (score >> 8),
              e = score == ~0u ? 0 : (score & 255);
            OK((d <= top || d == 17) && e < 81);
            hist[d] += weight;
            counts[d][e] += weight;
        }
        for (U d = 0; d <= 17; d++)
            for (U e = 0; e < 81; e++)
                if (counts[d][e]) {
                    for (U r = 0; r < 81; r++) {
                        U label = t[p + 1 + plus(e, r)];
                        U n = (d == 17) ? 0 : t[HIST + std::min(11u, 22 - d) * 81 + r];
                        OK(label < 27 && n <= C);
                        full[label] += counts[d][e] * C;
                        left[label] += counts[d][e] * (C - n);
                        miss[d] += counts[d][e] * (C - n);
                    }
                }
    }
    W total = 0, shorts = 0;
    for (U d = 0; d <= 17; d++)
        if (hist[d]) {
            printf("best_depth %u orbits %llu left %llu\n", d, (unsigned long long)hist[d],
                   (unsigned long long)miss[d]);
            total += hist[d];
            if (d <= 11)
                shorts += hist[d];
        }
    OK(total == 170016000);
    if (top >= 11)
        OK(shorts == 18958765);
    else if (top == 10)
        OK(shorts == 6858526);
    if (top >= 12)
        OK(shorts + hist[12] == 40159092);
    if (top >= 13)
        OK(shorts + hist[12] + hist[13] == 73229997);
    for (U i = 0; i < 27; i++)
        printf("label %u total %llu left %llu\n", i, (unsigned long long)full[i],
               (unsigned long long)left[i]);
    for (U mask : {(1u << 27) - 1, 26138916u, 76929280u}) {
        W a = 0, b = 0;
        for (U i = 0; i < 27; i++)
            if (mask >> i & 1) {
                a += full[i];
                b += left[i];
            }
        printf("mask %u total %llu covered %llu left %llu\n", mask, (unsigned long long)a,
               (unsigned long long)(a - b), (unsigned long long)b);
    }
}
#ifdef MULTI
#include "intersect.cuh"
#endif
#ifndef WITNESS
int main(int argc, char **argv) {
    int top = argc > 1 ? atoi(argv[1]) : 12;
    OK(top >= 10 && top <= 16);
    auto start = std::chrono::steady_clock::now();
    auto elapsed = [&]() {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    };
    std::vector<U> host(END), out(N, ~0u);
    FILE *f = fopen("anchors.bin", "rb");
    OK(f);
    OK(fread(host.data(), 4, END, f) == END && fgetc(f) == EOF);
    fclose(f);
    OK(host[0] == 0x414e4331);
#ifdef MULTI
    Relative rel(host);
#endif
#ifdef RETURNS
    OK(top >= 12);
    loadReturns(host);
#endif
#ifdef SEVEN
    loadLong(host);
#endif
    std::vector<Pos> a;
    prefix(host.data(), out.data(), a, Pos{0, 0, host[2], 0, 16}, 0, (1u << 24) - 2);
    fprintf(stderr, "seeds %zu at %.2fs\n", a.size(), elapsed());
#ifdef MULTI
    U *t = upload(host), *r;
#ifdef RECOVER_WORDS
    Recovery data;
    r = data.load(top);
#else
    GPU(cudaMalloc(&r, size_t(N) * MULTI * sizeof(U)));
    GPU(cudaMemset(r, 255, size_t(N) * MULTI * sizeof(U)));
#endif
#else
    U *t = upload(host), *r = upload(out);
#endif
#ifdef RETURNS
    postprocess(t, r, top);
#ifdef SEVEN
    midPass(t, r, top);
#endif
    fprintf(stderr, "post-return pass done at %.2fs\n", elapsed());
#endif
    Pos *s = upload(a);
    U batch = top <= 13 ? 131072 : top == 14 ? 65536 : 32768;
    double last = 0;
    for (U k = 0; k < a.size(); k += batch) {
        U len = std::min(batch, U(a.size()) - k), blocks = (len + 127) / 128;
#define RUN(d)                                                                                     \
    case d:                                                                                        \
        launch<d - CUT><<<blocks, 128>>>(t, r, s + k, len);                                        \
        break;
        switch (top) { RUN(10) RUN(11) RUN(12) RUN(13) RUN(14) RUN(15) RUN(16) }
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        if (elapsed() - last > 30) {
            last = elapsed();
            fprintf(stderr, "%u/%zu %.1fs\n", k + len, a.size(), last);
        }
    }
#ifdef MULTI
    fprintf(stderr, "intersecting at %.2fs\n", elapsed());
#ifdef RECOVER_WORDS
    data.save(out, top);
#else
    combine(host, rel, t, r, out, top);
#endif
#else
    GPU(cudaMemcpy(out.data(), r, 4 * N, cudaMemcpyDeviceToHost));
    std::string name = "best" + std::to_string(top) + ".bin";
    f = fopen(name.c_str(), "wb");
    OK(f);
    OK(fwrite(out.data(), 4, N, f) == N);
    OK(fclose(f) == 0);
    census(host.data(), out, top);
#endif
    fprintf(stderr, "done %.2fs\n", elapsed());
}
#endif
