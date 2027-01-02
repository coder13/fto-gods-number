// Compare every CUDA query in a pilot file against its raw ORW1 mask.
// Fixed blocks of warps reconstruct consecutive 32-bit words. The scrambled
// pass uses the same references in a different per-lane access order.
#include "finish31_pack.hpp"
#include <cuda_runtime.h>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>

namespace {
using namespace f31;
void gpu(cudaError_t rc) {
    if (rc != cudaSuccess)
        throw std::runtime_error(cudaGetErrorString(rc));
}
template <class T> T *upload(const std::vector<T> &data) {
    T *p;
    gpu(cudaMalloc(&p, std::max<size_t>(data.size(), 1) * sizeof(T)));
    if (!data.empty())
        gpu(cudaMemcpy(p, data.data(), sizeof(T) * data.size(), cudaMemcpyHostToDevice));
    return p;
}
template <class T> void read(std::ifstream &f, T *data, size_t n) {
    if (n)
        insist(bool(f.read(reinterpret_cast<char *>(data), n * sizeof(T))));
}
template <u32 stride, bool permute>
__global__ void compare(const Entry *idx, const u32 *pool, const u32 *gold, u64 total, u32 *bad) {
    u64 id = blockIdx.x * u64(blockDim.x) + threadIdx.x;
    if (id >= total)
        return;
    // 65537 is coprime to the pilot sizes accepted by the driver.
    u64 k = permute ? (65537 * id + 71) % total : id;
    bool bit = missed<stride>(pool, idx[k / shifts], k % shifts);
    if (permute) {
        if (bit != bool((gold[k / 32] >> (k % 32)) & 1))
            atomicExch(bad, 1u);
    } else {
        u32 w = __ballot_sync(~0u, bit);
        if (!(id & 31) && w != gold[id / 32])
            atomicExch(bad, 1u);
    }
}
template <u32 stride>
void test(const Entry *idx, const u32 *pool, const u32 *gold, u64 total, u32 *bad) {
    unsigned blocks = (total + 255) / 256;
    compare<stride, false><<<blocks, 256>>>(idx, pool, gold, total, bad);
    gpu(cudaGetLastError());
    compare<stride, true><<<blocks, 256>>>(idx, pool, gold, total, bad);
    gpu(cudaGetLastError());
}
u64 audit(const char *file) {
    std::ifstream f(file, std::ios::binary);
    u64 h[7];
    read(f, h, 7);
    insist(h[0] == 0x31464f54460001ull && (h[1] == 21 || h[1] == 22) && h[2] < 27 && h[6] == 1);
    insist(h[3] == 8 || h[3] == 16 || h[3] == 32 || h[3] == 64);
    u32 stride = h[3];
    insist(h[4] && h[4] <= 4096 && h[5] <= h[4] * denseBytes && h[5] % 16 == 0);
    u32 rows = h[4];
    u64 total = u64(rows) * shifts;
    insist(std::gcd(total, u64(65537)) == 1);
    std::vector<Entry> entries(rows);
    std::vector<u32> keys(rows), ref(total / 32), pool(h[5] / 4);
    read(f, entries.data(), rows);
    read(f, keys.data(), rows);
    read(f, ref.data(), ref.size());
    read(f, pool.data(), pool.size());
    insist(f.peek() == EOF && f.eof() && !f.bad());
    u64 offset = 0;
    for (u32 j = 0; j < rows; j++) {
        insist(keys[j] < 369600);
        auto r = entries[j];
        insist(r.offset == offset && r.ell == layout(r.n, stride, offset).ell);
        offset += bytes(r.n, r.ell, stride);
        insist(offset <= h[5]);
        // Validate bounds and bitstream contents *before* offloading.
        verify(ref.data() + j * (shifts / 32), pool.empty() ? nullptr : pool.data() + r.offset / 4,
               r, stride);
    }
    insist(offset == h[5]);
    Entry *idx = upload(entries);
    u32 *blob = upload(pool), *raw = upload(ref), *bad = upload(std::vector<u32>{0});
#define RUN(G)                                                                                     \
    if (stride == G)                                                                               \
    test<G>(idx, blob, raw, total, bad)
    RUN(8);
    RUN(16);
    RUN(32);
    RUN(64);
#undef RUN
    u32 status;
    gpu(cudaMemcpy(&status, bad, sizeof(status), cudaMemcpyDeviceToHost));
    insist(status == 0);
    gpu(cudaFree(idx));
    gpu(cudaFree(blob));
    gpu(cudaFree(raw));
    gpu(cudaFree(bad));
    std::cout << "checked " << h[1] << " " << h[2] << " g" << stride << " rows " << rows
              << " shifts " << total << std::endl;
    return total;
}
} // namespace
int main(int argc, char **argv) {
    if (argc < 2)
        return 2;
    cudaDeviceProp p{};
    gpu(cudaGetDeviceProperties(&p, 0));
    std::cout << "device " << p.name << " sm " << p.major << p.minor << std::endl;
    u64 total = 0;
    for (int i = 1; i < argc; ++i)
        total += audit(argv[i]);
    std::cout << "files " << argc - 1 << " shifts " << total << " queries " << 2 * total
              << " mismatches 0" << std::endl;
}
