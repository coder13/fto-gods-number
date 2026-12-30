// Independently scan the completed ranks for a downhill move on every
// non-target shallow slot. This scan does not use the BFS parent relation.
#define FTO_COVER_LIBRARY
#include "cover.cu"

__global__ void downhill(const U *t, const U *d, U *bad, U start) {
    U q = start + blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N)
        return;
    U x = d[q], live = 0;
    for (U b = 0; b < 8; ++b)
        if (nib(x, b) >= 1 && nib(x, b) <= 9)
            live |= 1u << b;
    for (U m = 0; m < 16 && live; ++m) {
        U g, flip, r = dest(t, q, m, g, flip);
        if (r >= N) {
            atomicMin(bad, q * 8);
            return;
        }
        U y = d[r];
        for (U todo = live; todo; todo &= todo - 1) {
            U b = __ffs(todo) - 1;
            if (nib(y, bit(t, g, flip, b)) < nib(x, b))
                live &= ~(1u << b);
        }
    }
    if (live)
        atomicMin(bad, q * 8 + __ffs(live) - 1);
}

__global__ void member(const U *d, const U *ids, U n, U rank, U *bad) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) {
        U id = ids[i];
        if (nib(d[id / 8], id % 8) != rank)
            atomicMin(bad, id);
    }
}

// buildRanks has checked the exact histogram. Distinctness and inclusion
// therefore suffice for equality of each of the three exceptional sets.
void verify(const U *d, U *bad, U rank, const std::vector<U> &ids, U count) {
    CHECK(ids.size() == count && ids.back() < N * 8);
    for (U i = 1; i < count; i++)
        CHECK(ids[i - 1] < ids[i]);
    U *z = alloc<U>(count);
    GPU(cudaMemcpy(z, ids.data(), count * 4, cudaMemcpyHostToDevice));
    member<<<(count + 255) / 256, 256>>>(d, z, count, rank, bad);
    GPU(cudaGetLastError());
    U err;
    GPU(cudaMemcpy(&err, bad, sizeof(err), cudaMemcpyDeviceToHost));
    CHECK(err == UINT32_MAX);
    GPU(cudaFree(z));
    printf("rank %u exact set %u\n", rank, count);
}

int main() {
    setbuf(stdout, nullptr);
    U *t;
    auto begin = std::chrono::steady_clock::now();
    auto tick = [&](const char *msg, int a, int b) {
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        printf("%s %d %d time %.2f\n", msg, a, b,
               std::chrono::duration<double>(std::chrono::steady_clock::now() - begin).count());
    };
    U *d = buildRanks(t, 2850000000ULL, tick);
    U *bad = alloc<U>(1);
    GPU(cudaMemset(bad, 255, 4));
    {
        std::vector<U> ids;
        FILE *f = fopen("targets.txt", "r");
        CHECK(f);
        U j, id, w;
        while (fscanf(f, "%u%u%u", &j, &id, &w) == 3) {
            CHECK(j == ids.size());
            ids.push_back(id);
        }
        CHECK(feof(f) && !ferror(f));
        fclose(f);
        std::sort(ids.begin(), ids.end());
        verify(d, bad, 0, ids, 27);
    }
    verify(d, bad, 11, {4121835715u, 4124943795u, 4127405819u}, 3);
    {
        std::vector<U> ids(TAIL);
        FILE *f = fopen("mask0.bin", "rb");
        CHECK(f);
        for (U &id : ids) {
            CHECK(fread(&id, 4, 1, f) == 1);
            CHECK(fgetc(f) != EOF);
        }
        CHECK(fgetc(f) == EOF && !ferror(f));
        fclose(f);
        verify(d, bad, 10, ids, TAIL);
    }
    for (U a = 0; a < blocks; a += batch)
        downhill<<<std::min(batch, blocks - a), 256>>>(t, d, bad, a * 256);
    tick("checked ranks", 1, 9);
    U fail;
    GPU(cudaMemcpy(&fail, bad, 4, cudaMemcpyDeviceToHost));
    if (fail != UINT32_MAX)
        fprintf(stderr, "first bad slot %u\n", fail);
    CHECK(fail == UINT32_MAX);
    printf("downhill slots %u failures 0\n", N * 8 - TAIL - 3 - 27);
    constexpr U chunk = 1u << 22;
    std::vector<U> host(chunk);
    FILE *f = fopen("ranks.bin", "wb");
    CHECK(f);
    for (U i = 0; i < N; i += chunk) {
        U n = std::min(chunk, N - i);
        GPU(cudaMemcpy(host.data(), d + i, n * 4, cudaMemcpyDeviceToHost));
        CHECK(fwrite(host.data(), 4, n, f) == n);
    }
    CHECK(fclose(f) == 0);
    tick("wrote ranks", N, 4);
}
