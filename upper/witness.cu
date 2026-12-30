// Return actual normalized prefixes for the target list from anchors --requests.
// Missing answers are zero. Replay in Rust, then check the full words in Lean.
#define WITNESS
#define MULTI 1
#include "long.cu"
using Word = unsigned long long;
struct Ask {
    U h, id;
};
struct Seed {
    Pos pos;
    Word word;
};
struct Lookup {
    const U *index;
    const Ask *ask;
    const Small *corner;
    const uint8_t *dist;
    Word *result;
};
HD void tryHit(const U *t, Lookup a, Pos x, U depth, Word raw) {
    U v = t[RANK + x.b], p = PAT + x.q * 58, w = t[p];
    for (U j = 0; j < (w & 255); ++j) {
        U m = t[p + 1 + j], k = m >> 8;
        U key = (w >> 8) * M + t[SYM + k * M + v];
        U start = a.index[key], stop = a.index[key + 1];
        if (start == stop)
            continue;
        U c = t[END + 24 * x.c + k];
        Word word = 0;
        for (U i = start; i < stop; ++i) {
            Ask q = a.ask[i];
            U rc = a.corner[c * C + q.h % C];
            if (depth + a.dist[81 * rc + subtractEdge(q.h / C, m & 255)] > 22)
                continue;
            if (!word) {
                word = Word(1) << (4 * depth);
                for (U b = 0; b < 4 * depth; b += 4)
                    word |= Word(t[3 + 16 * k + ((raw >> b) & 15)]) << b;
            }
#ifdef __CUDA_ARCH__
            atomicMin(a.result + q.id, word);
#else
            a.result[q.id] = std::min(a.result[q.id], word);
#endif
        }
    }
}
void roots(const U *t, Lookup a, std::vector<Seed> &seeds, Pos x, U d, U stab, Word raw) {
    if (!d || ((t[1] >> x.last) & 1))
        tryHit(t, a, x, d, raw);
    if (d == CUT) {
        seeds.push_back({x, raw});
        return;
    }
    for (U s = pick(t, x); s;) {
        U m = lowBit(s);
        s &= s - 1;
        U next = 0;
        for (U k = stab; k; k &= k - 1) {
            U g = lowBit(k), n = t[3 + 16 * g + m];
            if (m == n)
                next |= 1u << g;
            else
                s &= ~(1u << n);
        }
        U dst = t[PAT + 58 * x.q + 42 + m];
        OK(dst != ~0u);
        roots(t, a, seeds, moveTo(t, x, m, dst), d + 1, next, raw | (Word(m) << (4 * d)));
    }
}
template <int Rem>
__device__ __forceinline__ void visit(const U *t, Lookup a, Pos x, U d, Word raw) {
    U bm = t[1], choices = pick(t, x);
    if (Rem == 1)
        choices &= bm;
    for (U s = choices; s; s &= s - 1) {
        U m = lowBit(s), dst = t[PAT + 58 * x.q + 42 + m];
        bool b = (bm >> m) & 1;
        if (Rem == 2 && !b && !((dst >> 16) & bm))
            continue;
        Pos y = moveTo(t, x, m, dst);
        Word w = raw | (Word(m) << (4 * d));
        if (b)
            tryHit(t, a, y, d + 1, w);
        if constexpr (Rem > 1)
            visit<Rem - 1>(t, a, y, d + 1, w);
    }
}
template <int R> __global__ void solve(const U *t, Lookup a, const Seed *seeds, U n) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n)
        visit<R>(t, a, seeds[i].pos, CUT, seeds[i].word);
}
int main(int argc, char **argv) {
    int top = argc > 1 ? atoi(argv[1]) : 12;
    OK(top >= 10 && top <= 15);
    auto start = std::chrono::steady_clock::now();
    auto elapsed = [&]() {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    };
    std::vector<U> host(END), index(N + 1);
    FILE *f = fopen("anchors.bin", "rb");
    OK(f && fread(host.data(), 4, END, f) == END && fgetc(f) == EOF && !fclose(f));
    OK(host[0] == 0x414e4331);
    Relative rel(host);
    f = fopen("queries.bin", "rb");
    OK(f && !fseek(f, 0, SEEK_END));
    long bytes = ftell(f);
    OK(bytes > 0 && bytes % 8 == 0 && bytes / 8 < UINT32_MAX);
    rewind(f);
    U n = bytes / 8;
    std::vector<Ask> asks(n);
    {
        std::vector<std::array<U, 2>> input(n);
        OK(fread(input.data(), 8, n, f) == n && fgetc(f) == EOF && !fclose(f));
        for (auto v : input) {
            OK(v[0] < N && v[1] < H);
            ++index[v[0] + 1];
        }
        for (U i = 0; i < N; i++)
            index[i + 1] += index[i];
        auto cursor = index;
        for (U i = 0; i < n; i++)
            asks[cursor[input[i][0]]++] = {input[i][1], i};
    }
    std::vector<Word> result(n, ~0ull);
    std::vector<Seed> seeds;
    roots(host.data(),
          {index.data(), asks.data(), rel.corner.data(), rel.dist.data(), result.data()}, seeds,
          Pos{0, 0, host[2], 0, 16}, 0, (1u << 24) - 2, 0);
    fprintf(stderr, "seeds %zu at %.2fs\n", seeds.size(), elapsed());
    Lookup a{upload(index), upload(asks), upload(rel.corner), upload(rel.dist), upload(result)};
    U *t = upload(host);
    Seed *s = upload(seeds);
    double last = 0;
    U batch = top <= 13 ? 65536 : 16384;
    for (U k = 0; k < seeds.size(); k += batch) {
        U len = std::min(batch, U(seeds.size()) - k), blocks = (len + 127) / 128;
#define WALK(d)                                                                                    \
    case d:                                                                                        \
        solve<d - CUT><<<blocks, 128>>>(t, a, s + k, len);                                         \
        break;
        switch (top) { WALK(10) WALK(11) WALK(12) WALK(13) WALK(14) WALK(15) }
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        if (elapsed() - last > 30) {
            last = elapsed();
            fprintf(stderr, "%u/%zu %.1fs\n", k + len, seeds.size(), last);
        }
    }
    GPU(cudaMemcpy(result.data(), a.result, bytes, cudaMemcpyDeviceToHost));
    U got = 0;
    for (auto &v : result) {
        if (v == ~0ull)
            v = 0;
        else
            ++got;
    }
    f = fopen("answers.bin", "wb");
    OK(f && fwrite(result.data(), 8, n, f) == n && !fclose(f));
    printf("depth %d queries %u answered %u\n", top, n, got);
    fprintf(stderr, "done %.2fs\n", elapsed());
}
