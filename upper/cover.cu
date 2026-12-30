// Compute all geodesic terminal sets for the Chen projection. Compile as C++17.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#include <vector>
using U = uint32_t;
using B = uint8_t;
using W = unsigned long long;
constexpr U C = 1396, M = 369600, N = C * M, SEEDS = 2572218, TAIL = 25085166;
constexpr U CL = 1 + C, EM = CL + C * 16, REL = EM + M * 16, POS = REL + M * 24, BIT = POS + M * 24,
            REF = BIT + 24 * 16, START = REF + M, TEST = START + 1 + SEEDS * 2;
#define CHECK(x)                                                                                   \
    do {                                                                                           \
        if (!(x)) {                                                                                \
            fprintf(stderr, "check failed line %d: %s\n", __LINE__, #x);                           \
            exit(1);                                                                               \
        }                                                                                          \
    } while (0)
#define GPU(x)                                                                                     \
    do {                                                                                           \
        cudaError_t r = (x);                                                                       \
        if (r != cudaSuccess) {                                                                    \
            fprintf(stderr, "%d: %s\n", __LINE__, cudaGetErrorString(r));                          \
            exit(1);                                                                               \
        }                                                                                          \
    } while (0)
template <class T> T *alloc(size_t n) {
    T *a;
    GPU(cudaMalloc(&a, n * sizeof(T)));
    return a;
}
__host__ __device__ inline U dest(const U *t, U q, U m, U &g, U &flip) {
    U e = q % M, c = q / M, a = t[CL + c * 16 + m], p = t[EM + m * M + e];
    g = (a >> 16) & 255;
    U l = t[REL + M * g + (p & 0xfffff)];
    U z = t[POS + M * (a >> 24) + l];
    flip = ((p >> 20) ^ (t[REF + e] << 3)) | ((z >> 20) << 4);
    return M * (a & 65535) + (z & 0xfffff);
}
__host__ __device__ inline U bit(const U *t, U g, U flip, U b) {
    U x = b ^ (((b ^ (b >> 1) ^ (b >> 2)) & 1) << 3);
    return (t[BIT + 16 * g + (x ^ (flip & 15))] ^ (flip >> 4)) & 7;
}
__device__ inline U nib(U x, U b) { return (x >> (4 * b)) & 15; }
__global__ void init(const U *t, U *d, B *mask, U pass) {
    U l = blockIdx.x * blockDim.x + threadIdx.x;
    if (l >= SEEDS)
        return;
    U i = t[START + 1 + 2 * l], val = t[START + 2 + 2 * l];
    if (mask)
        mask[i] = B(val >> (8 * pass)) & (pass == 3 ? 7 : 255);
    else
        atomicAnd(&d[i / 8], ~((15 ^ (val >> 28)) << (4 * (i % 8))));
}
// Separate read and commit kernels. No in-place parallel frontier writes.
__global__ void advance(const U *t, const U *d, B *pending, U k, U start) {
    U q = start + blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N)
        return;
    U cur = d[q], live = 0;
    for (U b = 0; b < 8; b++)
        if (nib(cur, b) == 15)
            live |= 1u << b;
    U out = 0;
    for (U m = 0; m < 16 && (live ^ out); m++) {
        U g, flip, j = dest(t, q, m, g, flip), v = d[j];
        for (U s = live ^ out; s; s &= s - 1) {
            U b = __ffs(s) - 1;
            if (nib(v, bit(t, g, flip, b)) == k - 1)
                out |= 1u << b;
        }
    }
    pending[q] = out;
}
__global__ void commit(U *d, const B *pending, U k) {
    U q = blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N)
        return;
    U cur = d[q], p = pending[q];
    for (; p; p &= p - 1)
        cur ^= (15 ^ k) << (4 * (__ffs(p) - 1));
    d[q] = cur;
}
__global__ void census(const U *t, const U *d, W *counts) {
    U q = blockIdx.x * blockDim.x + threadIdx.x;
    __shared__ U hist[16];
    if (threadIdx.x < 16)
        hist[threadIdx.x] = 0;
    __syncthreads();
    if (q < N)
        for (U b = 0; b < 8; b++)
            atomicAdd(&hist[nib(d[q], b)], 1u);
    __syncthreads();
    if (threadIdx.x < 16) {
        U lo = blockIdx.x * blockDim.x, hi = min(lo + blockDim.x, N);
        U k = threadIdx.x;
        atomicAdd(&counts[k], W(hist[k]));
        if (lo / M == (hi - 1) / M)
            atomicAdd(&counts[16 + k], W(hist[k]) * t[1 + lo / M]);
        else
            for (U h = lo; h < hi; h++)
                for (U b = 0; b < 8; b++)
                    if (nib(d[h], b) == k)
                        atomicAdd(&counts[16 + k], W(t[1 + h / M]));
    }
}
// Writes only slots at depth k. Reads only slots already finalized at k-1.
__global__ void sweep(const U *t, const U *d, B *mask, U k, U start) {
    U q = start + blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N)
        return;
    U cur = d[q], live = 0;
    for (U b = 0; b < 8; b++)
        if (nib(cur, b) == k)
            live |= 1u << b;
    if (!live)
        return;
    W out = 0;
    for (U m = 0; m < 16; m++) {
        U g, flip, j = dest(t, q, m, g, flip), v = d[j];
        for (U s = live; s; s &= s - 1) {
            U b = __ffs(s) - 1, w = bit(t, g, flip, b);
            if (nib(v, w) == k - 1)
                out |= W(mask[8 * j + w]) << (8 * b);
        }
    }
    for (; live; live &= live - 1) {
        U b = __ffs(live) - 1;
        mask[q * 8 + b] = B(out >> (8 * b));
    }
}
__global__ void gather(const U *d, const B *mask, uint2 *out, U *n) {
    U q = blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N)
        return;
    U x = d[q];
    for (U b = 0; b < 8; b++)
        if (nib(x, b) == 10) {
            U h = atomicAdd(n, 1u), i = q * 8 + b;
            if (h < TAIL)
                out[h] = make_uint2(i, mask[i]);
        }
}
constexpr U blocks = (N + 255) / 256, batch = 8192;
template <class Tick> U *buildRanks(U *&t, size_t required, Tick tick) {
    std::vector<U> raw(TEST + 16384 * 17);
    FILE *f = fopen("cover.bin", "rb");
    CHECK(f);
    CHECK(fread(raw.data(), 4, raw.size(), f) == raw.size());
    CHECK(fgetc(f) == EOF);
    fclose(f);
    CHECK(raw[0] == 0x46544f32 && raw[START] == SEEDS);
    for (U l = 0; l < 16384; l++)
        for (U m = 0; m < 16; m++) {
            U i = raw[TEST + 17 * l], g, fl, j = dest(raw.data(), i / 8, m, g, fl);
            CHECK(j * 8 + bit(raw.data(), g, fl, i % 8) == raw[TEST + 17 * l + 1 + m]);
        }
    size_t freeB, totalB;
    GPU(cudaMemGetInfo(&freeB, &totalB));
    printf("free %zu total %zu\n", freeB, totalB);
    CHECK(freeB > required);
    t = alloc<U>(raw.size());
    GPU(cudaMemcpy(t, raw.data(), 4 * raw.size(), cudaMemcpyHostToDevice));
    U *d = alloc<U>(N);
    GPU(cudaMemset(d, 255, 4ull * N));
    init<<<(SEEDS + 255) / 256, 256>>>(t, d, nullptr, 0);
    B *p = alloc<B>(N);
    for (U k = 6; k <= 11; k++) {
        for (U a = 0; a < blocks; a += batch)
            advance<<<std::min(batch, blocks - a), 256>>>(t, d, p, k, a * 256);
        commit<<<blocks, 256>>>(d, p, k);
        tick("depth", k, 0);
    }
    GPU(cudaFree(p));
    W *cnt = alloc<W>(32);
    GPU(cudaMemset(cnt, 0, 32 * 8));
    census<<<blocks, 256>>>(t, d, cnt);
    W c[32];
    GPU(cudaMemcpy(c, cnt, sizeof(c), cudaMemcpyDeviceToHost));
    const W slots[] = {27,       157,       1821,       19736,      214719,   2335758,
                       24990693, 249435122, 1697755845, 2127853753, 25085166, 3};
    const W weights[] = {5520,       41280,       485568,       5218560,      57048840,   619174704,
                         6614267016, 66027701124, 449491646892, 563400143844, 6617546556, 96};
    for (U k = 0; k < 12; k++) {
        printf("level %u slots %llu weight %llu\n", k, c[k], c[16 + k]);
        CHECK(c[k] == slots[k] && c[16 + k] == weights[k]);
    }
    CHECK(c[15] == 0);
    return d;
}
#ifndef FTO_COVER_LIBRARY
int main() {
    setbuf(stdout, nullptr);
    auto begin = std::chrono::steady_clock::now();
    auto tick = [&](const char *msg, int a, int b) {
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        printf("%s %d %d time %.2f\n", msg, a, b,
               std::chrono::duration<double>(std::chrono::steady_clock::now() - begin).count());
    };
    U *t;
    U *d = buildRanks(t, 6800000000ULL, tick);
    FILE *f;
    B *mask = alloc<B>(8ull * N);
    uint2 *result = alloc<uint2>(TAIL);
    U *n = alloc<U>(1);
    std::vector<uint2> host(TAIL);
    for (U pass = 0; pass < 4; pass++) {
        init<<<(SEEDS + 255) / 256, 256>>>(t, d, mask, pass);
        for (U k = 6; k <= 10; k++) {
            for (U a = 0; a < blocks; a += batch)
                sweep<<<std::min(batch, blocks - a), 256>>>(t, d, mask, k, a * 256);
            tick("sweep", pass, k);
        }
        GPU(cudaMemset(n, 0, 4));
        gather<<<blocks, 256>>>(d, mask, result, n);
        U h;
        GPU(cudaMemcpy(&h, n, 4, cudaMemcpyDeviceToHost));
        CHECK(h == TAIL);
        GPU(cudaMemcpy(host.data(), result, 8ull * TAIL, cudaMemcpyDeviceToHost));
        std::sort(host.begin(), host.end(), [](uint2 x, uint2 y) { return x.x < y.x; });
        char name[30];
        snprintf(name, sizeof(name), "mask%u.bin", pass);
        f = fopen(name, "wb");
        CHECK(f);
        for (size_t j = 0; j < host.size(); j++) {
            if (j)
                CHECK(host[j - 1].x < host[j].x);
            if (!pass)
                CHECK(fwrite(&host[j].x, 4, 1, f) == 1);
            CHECK(fputc(host[j].y, f) != EOF);
        }
        CHECK(fclose(f) == 0);
        tick("saved", pass, h);
    }
}
#endif
