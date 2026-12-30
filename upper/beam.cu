// Bounded breadth search on the same physical patterns as long.cu.
// The retained anchors and the transient A-only steps are separate.
// Truncation sacrifices completeness, never the cost of an observed word.
#define WITNESS
#define BEAM
#define RETURNS 2
#define REPEAT
#ifndef MULTI
#define MULTI 96
#endif
#ifndef FRONT
#define FRONT 24
#endif
#ifndef PRIME
#define PRIME 8
#endif
#ifndef EXTRA
#define EXTRA 5
#endif
static_assert(PRIME == 8 || (PRIME >= 12 && PRIME <= 15));
static_assert(EXTRA >= 5 && EXTRA <= 7);
#include "long.cu"

static_assert(MULTI >= 1 && MULTI <= 128 && FRONT > 0 && FRONT <= 64);
constexpr U TYPES = 27;
struct Decode {
    const U *pat, *col;
    HD Pos get(U key, U index) const {
        return {pat[81 * (key / M) + index / C], index % C, col[key % M], 0, 16};
    }
};
// Recover the identity frame for each ring and edge offset. Test both
// directions for every colouring, pattern offset, and corner index.
struct Inverses {
    std::vector<U> pat, col;
    explicit Inverses(const std::vector<U> &t) : pat(TYPES * 81, EMPTY), col(M, EMPTY) {
        U identity = EMPTY;
        for (U k = 0; k < 24; k++) {
            bool same = true;
            for (U m = 0; m < 16; m++)
                same &= t[3 + k * 16 + m] == m;
            if (same) {
                OK(identity == EMPTY);
                identity = k;
            }
        }
        OK(identity != EMPTY);
        for (U c = 0; c < C; c++)
            OK(t[END + 24 * c + identity] == c);
        for (U b = 0; b < (1u << 24); b++) {
            U v = t[RANK + b];
            if (v == EMPTY)
                continue;
            OK(v < M && col[v] == EMPTY && t[SYM + identity * M + v] == v);
            col[v] = b;
        }
        for (U q = 0; q < Q; q++) {
            U p = PAT + q * 58, w = t[p];
            for (U j = 0; j < (w & 255); j++) {
                U m = t[p + 1 + j];
                if ((m >> 8) != identity)
                    continue;
                U ix = (w >> 8) * 81 + (m & 255);
                OK(ix < pat.size() && pat[ix] == EMPTY);
                pat[ix] = q;
            }
        }
        for (U i = 0; i < M; i++)
            OK(col[i] != EMPTY && t[RANK + col[i]] == i);
        for (U i = 0; i < pat.size(); i++) {
            OK(pat[i] < Q);
            U p = PAT + 58 * pat[i];
            OK((t[p] >> 8) == i / 81);
            bool found = false;
            for (U j = 0; j < (t[p] & 255); j++)
                found |= t[p + 1 + j] == identity * 256 + i % 81;
            OK(found);
        }
        printf("decoded %zu patterns %zu colours %u corners identity %u\n", pat.size(), col.size(),
               C, identity);
    }
};

__device__ void transient(const U *t, U *front, Pos x) {
    U v = t[RANK + x.b], p = PAT + 58 * x.q, w = t[p];
    for (U j = 0; j < (w & 255); j++) {
        U m = t[p + 1 + j], k = m >> 8;
        U key = (w >> 8) * M + t[SYM + k * M + v], index = C * (m & 255) + t[END + 24 * x.c + k];
        U hash = index * 2654435761u;
        // Keep the index for the next layer, never the hash.
        atomicMin(front + key * FRONT + __umulhi(hash, U(FRONT)), index);
    }
}
// Extra moves start at or beyond the depth-eight split. The basic
// traversal is still available at every permitted depth. The row code
// selects a quotient representative and a relabelling of edge pieces.
#include "long_returns.cuh"
__device__ void extra(const U *t, U *r, Pos x, U d, U rem) {
    if (rem < 6)
        return;
    U code = t[CODE + x.q], row = code >> 8, e = code & 255;
    for (U j = t[OFF + row]; j < t[OFF + row + 1]; j++) {
        U h = t[JUMPS + 2 * j], len = h >> 16;
        if (len > rem || len > EXTRA)
            break;
        U word = t[JUMPS + 2 * j + 1];
        if (!canStart(t, x, word & 15))
            continue;
        U dest = t[LIFT + 81 * (h & 65535) + e];
        record(t, r, applyJump(t, x, {len, dest, word}), d + len);
    }
}
__device__ void expand(const U *t, U *r, U *front, Pos x, U depth, U top) {
    U rem = top - depth;
    if constexpr (EXTRA > 5)
        extra(t, r, x, depth, rem);
    for (U s = pick(t, x) & (rem == 1 ? t[1] : 65535); s; s &= s - 1) {
        U m = lowBit(s), dst = t[PAT + 58 * x.q + 42 + m];
        Pos y = moveTo(t, x, m, dst);
        if (t[1] >> m & 1)
            record(t, r, y, depth + 1);
        else if (rem > 2 || ((dst >> 16) & t[1]))
            transient(t, front, y);
    }
    if (rem < 3)
        return;
    for (U i = t[INDEX + x.q]; i < t[INDEX + x.q + 1]; i++) {
        auto j = jump(t, i);
        if (j.cost > rem)
            break;
        if (canStart(t, x, j.word & 15))
            record(t, r, applyJump(t, x, j), depth + j.cost);
    }
}
__global__ void initial(const U *t, U *r, U *front, const Pos *v, U n, U d, U top) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n)
        return;
    Pos x = v[i];
    if (t[1] >> x.last & 1)
        record(t, r, x, d);
    if (d == CUT)
        expand(t, r, front, x, d, top);
}
template <bool Anchor>
__global__ void propagate(const U *t, U *r, const U *front, U *next, Decode decoder, U d, U top,
                          U first, U stop) {
    U i = first + blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= stop)
        return;
    U v;
    if constexpr (Anchor) {
        // Later insertions have strictly greater cost and can never evict
        // a slot in this layer. Use an atomic read during concurrent inserts.
        v = atomicAdd(r + i, 0u);
        if ((v >> 20) != d)
            return;
        v &= LOW;
    } else {
        v = front[i];
        if (v == EMPTY)
            return;
    }
    expand(t, r, next, decoder.get(i / (Anchor ? MULTI : FRONT), v), d, top);
}

int main(int argc, char **argv) {
    U top = argc > 1 ? U(atoi(argv[1])) : 12;
    OK(top >= 12 && top <= 16);
    auto start = std::chrono::steady_clock::now();
    auto elapsed = [&]() {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    };
    std::vector<U> host(END), out(N, EMPTY);
    FILE *f = fopen("anchors.bin", "rb");
    OK(f && fread(host.data(), 4, END, f) == END && fgetc(f) == EOF && !fclose(f));
    OK(host[0] == 0x414e4331);
    Relative rel(host);
    Inverses inv(host);
    loadReturns(host);
    if constexpr (EXTRA > 5)
        loadLong(host);
    OK(top >= PRIME);
    if (argc > 2 && std::string(argv[2]) == "decode")
        return 0;
    std::vector<Pos> seeds;
    prefix(host.data(), out.data(), seeds, Pos{0, 0, host[2], 0, 16}, 0, (1u << 24) - 2);
    OK(seeds.size() == 1079856);
    size_t avail, total;
    GPU(cudaMemGetInfo(&avail, &total));
    const size_t bytes = size_t(N) * FRONT * 4;
    fprintf(stderr, "free %zu need %zu\n", avail,
            size_t(N) * MULTI * 4 + 2 * bytes + host.size() * 4);
    U *t = upload(host), *r, *front, *next;
    GPU(cudaMalloc(&r, size_t(N) * MULTI * 4));
    GPU(cudaMemset(r, 255, size_t(N) * MULTI * 4));
    GPU(cudaMalloc(&front, bytes));
    GPU(cudaMemset(front, 255, bytes));
    GPU(cudaMalloc(&next, bytes));
    Decode decoder{upload(inv.pat), upload(inv.col)};
    auto seedLayer = [&](const std::vector<Pos> &src, U d) {
        Pos *tmp;
        constexpr U chunk = 262144;
        GPU(cudaMalloc(&tmp, chunk * sizeof(Pos)));
        for (U i = 0; i < src.size(); i += chunk) {
            U len = std::min(chunk, U(src.size() - i));
            GPU(cudaMemcpy(tmp, src.data() + i, len * sizeof(Pos), cudaMemcpyHostToDevice));
            initial<<<(len + 127) / 128, 128>>>(t, r, front, tmp, len, d, top);
            GPU(cudaGetLastError());
        }
        GPU(cudaFree(tmp));
    };
#if PRIME > 8
    // Retain every shortest orbit through PRIME before restricting
    // the transient A frontier. Slot collisions can still discard shifts.
    auto initialCrossings = crossed[CUT];
    postprocess(t, r, PRIME);
    crossed[CUT] = std::move(initialCrossings);
    Pos *v = upload(seeds);
    constexpr U batch = 32768;
    for (U i = 0; i < seeds.size(); i += batch) {
        U n = std::min(batch, U(seeds.size() - i));
        launch<PRIME - CUT><<<(n + 127) / 128, 128>>>(t, r, v + i, n);
        GPU(cudaGetLastError());
    }
    GPU(cudaFree(v));
    fprintf(stderr, "initial depth %u done at %.2fs\n", PRIME, elapsed());
#endif
    seedLayer(seeds, CUT);
    for (U d = CUT; d < crossed.size() && d <= top; d++)
        seedLayer(crossed[d], d);
    fprintf(stderr, "seeded %.2fs\n", elapsed());
    for (U d = CUT + 1; d < top; d++) {
        GPU(cudaMemset(next, 255, bytes));
        constexpr U chunk = 1u << 23;
        for (U i = 0; i < N * MULTI; i += chunk) {
            U stop = std::min(i + chunk, N * MULTI);
            propagate<true>
                <<<(stop - i + 127) / 128, 128>>>(t, r, front, next, decoder, d, top, i, stop);
            GPU(cudaGetLastError());
        }
        for (U i = 0; i < N * FRONT; i += chunk) {
            U stop = std::min(i + chunk, N * FRONT);
            propagate<false>
                <<<(stop - i + 127) / 128, 128>>>(t, r, front, next, decoder, d, top, i, stop);
            GPU(cudaGetLastError());
        }
        GPU(cudaDeviceSynchronize());
        std::swap(front, next);
        fprintf(stderr, "expanded %u at %.2fs\n", d, elapsed());
    }
    GPU(cudaFree(front));
    GPU(cudaFree(next));
    combine(host, rel, t, r, out, top);
    fprintf(stderr, "done %.2fs\n", elapsed());
}
