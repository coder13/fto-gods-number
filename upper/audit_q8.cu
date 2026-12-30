// nvcc -std=c++17 -arch=sm_86 -O3 upper/audit_q8.cu -o audit_q8
// ./audit_q8 data/upper/uniform-runs/r0.plans
// Checks the primitive operations on one plan file's common header.
// Does not certify the header's provenance or any per-slot intersections.
#define main unused_uniform_driver
#include "uniform_gpu.cu"
#undef main
static_assert(G == 8 && W == 4 && K == 960 && L == 32);

namespace {
constexpr U tuples = 12 * 11 * 10 * 9;
constexpr U threads = 256;

// One block per ordered tuple. Put the desired result in the selected
// sites by direct byte writes. Repeat with complementary unused sites.
__global__ void check_selectors(const uint4 *sites, const U *sel, U *results) {
    U i = blockIdx.x, value = threadIdx.x;
    uint4 s = sites[i];
    U ids[] = {s.x, s.y, s.z, s.w};
    U answer = 0;
    for (U bg = 0; bg < 2; ++bg) {
        U fill = bg * 0x03030303u;
        uint3 x = make_uint3(fill, fill, fill);
        for (U k = 0; k < 4; ++k)
            reinterpret_cast<unsigned char *>(&x)[ids[k]] = (value >> (2 * k)) & 3;
        answer |= apply4(x, sel[i]) << (8 * bg);
    }
    results[i * 256 + value] = answer;
}

void audit_selectors() {
    static_assert(sizeof(uint3) == 12);
    std::vector<uint4> sites;
    std::vector<U> sel;
    for (U a = 0; a < 12; ++a)
        for (U b = 0; b < 12; ++b)
            for (U c = 0; c < 12; ++c)
                for (U d = 0; d < 12; ++d) {
                    if (a == b || a == c || a == d || b == c || b == d || c == d)
                        continue;
                    sites.push_back(make_uint4(a, b, c, d));
                    Perm h{};
                    h[0] = a;
                    h[1] = b;
                    h[2] = c;
                    h[3] = d;
                    sel.push_back(selectors(h, 0));
                }
    CHECK(sel.size() == tuples);
    auto ds = upload(sites.data(), sites.size());
    auto dh = upload(sel.data(), sel.size());
    std::vector<U> got(tuples * 256, ~0u);
    auto dst = upload(got.data(), got.size());
    check_selectors<<<tuples, 256>>>(ds, dh, dst);
    CUDA(cudaGetLastError());
    CUDA(cudaMemcpy(got.data(), dst, got.size() * sizeof(U), cudaMemcpyDeviceToHost));
    for (U i = 0; i < got.size(); ++i) {
        if (got[i] != (i & 255) * 257) {
            auto t = sites[i / 256];
            std::fprintf(stderr, "sites %u %u %u %u input %u got 0x%x\n", t.x, t.y, t.z, t.w,
                         i & 255, got[i]);
            std::abort();
        }
    }
    CUDA(cudaFree(ds));
    CUDA(cudaFree(dh));
    CUDA(cudaFree(dst));
    std::printf("apply4 %u tuples x 256 values x 2 backgrounds passed\n", tuples);
}

// Compare each production mask word with 32 direct two-bit gathers.
// Input corners are in the original order, without production Gather LUTs.
__global__ void check_rows(const U *colours, const U *rank, Shuffle identity,
                           const unsigned char *corners, const U *ordering,
                           const unsigned char *bad, U *rows, U *words) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= M * L)
        return;
    U row = i / L, word = i % L, x = colours[row];
    if (!word) {
        uint3 y{};
        for (U k = 0; k < 12; ++k)
            reinterpret_cast<unsigned char *>(&y)[k] = (x >> (2 * k)) & 3;
        rows[row] = transform(y, identity, rank);
    }
    U bits = 0;
    if (word < K / 32) {
        for (U j = 0; j < 32; ++j) {
            auto p = corners + 12 * ordering[32 * word + j];
            U z = 0;
            for (U k = 0; k < 12; ++k)
                z |= ((x >> (2 * p[k])) & 3) << (2 * k);
            bits |= U(bad[z]) << j;
        }
    }
    words[i] = bits;
}

void audit_rows(const Instance &x, const char *path) {
    FILE *file = std::fopen(path, "rb");
    CHECK(file && get<U>(file) == 0x31534c50);
    CHECK(get<U>(file) == x.plans.size());
    CHECK(get<U>(file) == x.failures && x.failures == 78975);
    std::vector<unsigned char> bad(1u << 24), corners(K * 12);
    for (U j = 0; j < x.failures; ++j) {
        U z = get<U>(file);
        CHECK(z < bad.size() && !bad[z]);
        bad[z] = 1;
    }
    CHECK(std::fread(corners.data(), 1, corners.size(), file) == corners.size());
    CHECK(std::fclose(file) == 0);
    // Enumerate balanced strings in increasing packed order independently.
    Perm digits{0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3};
    U count = 0;
    do {
        U z = 0;
        for (auto digit : digits)
            z = 4 * z + digit;
        CHECK(count < M && x.rank.colours[count] == z && x.rank.index(z) == count);
        ++count;
    } while (std::next_permutation(digits.begin(), digits.end()));
    CHECK(count == M);
    std::vector<U> table(x.rank.base, x.rank.base + R);
    table.insert(table.end(), x.rank.offset, x.rank.offset + R);
    auto dc = upload(x.rank.colours.data(), M);
    auto dr = upload(table.data(), table.size());
    auto dp = upload(corners.data(), corners.size());
    auto db = upload(bad.data(), bad.size());
    auto dor = upload(order, K);
    std::vector<U> rows(M, ~0u), words(x.masks);
    for (auto &v : words)
        v = ~v;
    auto dy = upload(rows.data(), rows.size());
    auto dw = upload(words.data(), words.size());
    Perm id{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11};
    Shuffle identity{selectors(id, 0), selectors(id, 4), selectors(id, 8)};
    check_rows<<<(M * L + threads - 1) / threads, threads>>>(dc, dr, identity, dp, dor, db, dy, dw);
    CUDA(cudaGetLastError());
    CUDA(cudaMemcpy(rows.data(), dy, rows.size() * sizeof(U), cudaMemcpyDeviceToHost));
    CUDA(cudaMemcpy(words.data(), dw, words.size() * sizeof(U), cudaMemcpyDeviceToHost));
    for (U i = 0; i < M; ++i)
        CHECK(rows[i] == i);
    for (U i = 0; i < M * L; ++i)
        if (words[i] != x.masks[i]) {
            std::fprintf(stderr, "row %u word %u direct %08x production %08x\n", i / L, i % L,
                         words[i], x.masks[i]);
            std::abort();
        }
    CUDA(cudaFree(dc));
    CUDA(cudaFree(dr));
    CUDA(cudaFree(dp));
    CUDA(cudaFree(db));
    CUDA(cudaFree(dor));
    CUDA(cudaFree(dy));
    CUDA(cudaFree(dw));
    std::printf("rank %u rows, %u mask bits and %u padding bits passed\n", M, M * K,
                M * (32 * L - K));
}
} // namespace

int main(int argc, char **argv) {
    CHECK(argc == 2);
    FILE *file = std::fopen(argv[1], "rb");
    CHECK(file);
    Instance x(file, true);
    audit_selectors();
    audit_rows(x, argv[1]);
    return 0;
}
