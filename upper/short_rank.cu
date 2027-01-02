// Multi-source distances to a subset of the 27 projection labels. The depths
// of the other seeds in cover.bin belong to a different problem. Discard them.
#define FTO_COVER_LIBRARY
#include "cover.cu"

int main(int argc, char **argv) {
    setbuf(stdout, nullptr);
    CHECK(argc == 3);
    char *end;
    unsigned long mask = strtoul(argv[1], &end, 10);
    CHECK(!*end && mask && mask < (1ul << 27));
    std::vector<U> raw(TEST + 16384 * 17);
    FILE *f = fopen("cover.bin", "rb");
    CHECK(f && fread(raw.data(), 4, raw.size(), f) == raw.size());
    CHECK(fgetc(f) == EOF && !ferror(f) && !fclose(f));
    CHECK(raw[0] == 0x46544f32 && raw[START] == SEEDS);
    for (U l = 0; l < 16384; ++l)
        for (U m = 0; m < 16; ++m) {
            U i = raw[TEST + 17 * l], g, fl, j = dest(raw.data(), i / 8, m, g, fl);
            CHECK(j * 8 + bit(raw.data(), g, fl, i % 8) == raw[TEST + 17 * l + 1 + m]);
        }
    std::vector<U> host(N, ~0u);
    U label = 0, weight = 0;
    for (U l = 0; l < SEEDS; ++l) {
        U i = raw[START + 1 + 2 * l], v = raw[START + 2 + 2 * l];
        CHECK(i / 8 < N && (!l || raw[START + 2 * l - 1] < i));
        if (v >> 28)
            continue;
        CHECK(label < 27 && v == (1u << label));
        if (mask & v) {
            host[i / 8] &= ~(15u << (4 * (i % 8)));
            weight += raw[1 + i / (M * 8)];
            printf("goal %u slot %u\n", label, i);
        }
        ++label;
    }
    CHECK(label == 27);
    printf("mask %lu weight %u\n", mask, weight);
    U *t = alloc<U>(raw.size()), *d = alloc<U>(N);
    B *p = alloc<B>(N);
    W *cnt = alloc<W>(32);
    GPU(cudaMemcpy(t, raw.data(), 4 * raw.size(), cudaMemcpyHostToDevice));
    GPU(cudaMemcpy(d, host.data(), 4ull * N, cudaMemcpyHostToDevice));
    auto start = std::chrono::steady_clock::now();
    W c[32];
    for (U k = 1; k <= 14; ++k) {
        for (U a = 0; a < blocks; a += batch)
            advance<<<std::min(batch, blocks - a), 256>>>(t, d, p, k, a * 256);
        commit<<<blocks, 256>>>(d, p, k);
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        printf("depth %u seconds %.3f\n", k,
               std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count());
        if (k < 11)
            continue;
        GPU(cudaMemset(cnt, 0, sizeof(c)));
        census<<<blocks, 256>>>(t, d, cnt);
        GPU(cudaGetLastError());
        GPU(cudaMemcpy(c, cnt, sizeof(c), cudaMemcpyDeviceToHost));
        if (!c[15])
            break;
        printf("missing %llu\n", c[15]);
    }
    CHECK(!c[15] && c[0] == __builtin_popcount(mask) && c[16] == weight);
    W total = 0, slots = 0;
    for (U k = 0; k < 15; ++k) {
        printf("level %u slots %llu weight %llu\n", k, c[k], c[16 + k]);
        slots += c[k];
        total += c[16 + k];
    }
    CHECK(total == 1092833280000ull && slots == 8ull * N);
    GPU(cudaMemcpy(host.data(), d, 4ull * N, cudaMemcpyDeviceToHost));
    f = fopen(argv[2], "wbx");
    CHECK(f && fwrite(host.data(), 4, N, f) == N && !fclose(f));
}
