#pragma once
// GPU-resident membership in the *uncovered* shifts for a fixed ORW1 key.
// Producer and consumer must agree on the group size. Little-endian words.
#include <cstdint>
#ifdef __CUDACC__
#define F31_HD __host__ __device__ __forceinline__
#else
#define F31_HD inline
#endif
namespace f31 {
using u32 = uint32_t;
using u64 = uint64_t;
constexpr u32 shifts = 933120, keys = 27 * 369600, denseBytes = shifts / 8;
constexpr u32 absent = ~u32(0);
struct Entry {
    u64 offset; // bytes within the payload
    u32 n;      // number of misses, absent means no certificate for this key
    u32 ell;    // 0 = dense or constant
};
static_assert(sizeof(Entry) == 16 && shifts % 32 == 0);
F31_HD u32 high(u32 e) { return (shifts + (1u << e) - 1) >> e; }
F31_HD u32 directory(u32 e, u32 stride) { return (high(e) + stride - 1) / stride; }
F31_HD u32 bytes(u32 n, u32 e, u32 stride) {
    if (n == 0 || n >= shifts)
        return 0;
    if (!e)
        return denseBytes;
    // A final zero word makes the last unaligned read safe.
    u32 cost = 4 * directory(e, stride) + 8 * ((high(e) + (e + 1) * n + 63) / 64) + 8;
    return (cost + 15) & ~15u;
}
F31_HD u32 pop(u32 v) {
#ifdef __CUDA_ARCH__
    return __popc(v);
#else
    return __builtin_popcount(v);
#endif
}
F31_HD u32 first(u32 v) {
#ifdef __CUDA_ARCH__
    return __ffs(v) - 1;
#else
    return __builtin_ctz(v);
#endif
}
F31_HD u32 read32(const u32 *data, u32 pos) {
    u32 lo = data[pos >> 5], hi = data[(pos >> 5) + 1];
    return u32((lo | (u64(hi) << 32)) >> (pos & 31));
}
// There are b delimiters before bucket b. The number of preceding entries is
// thus the bit index of the bucket start minus b. A directory checkpoint
// bounds the number of delimiters scanned, not the number of intervening zeros.
template <unsigned stride> F31_HD bool missed(const u32 *pool, Entry row, u32 x) {
    if (row.n == 0)
        return false;
    if (row.n >= shifts)
        return true;
    const u32 *data = pool + (row.offset >> 2);
    if (!row.ell)
        return (data[x >> 5] >> (x & 31)) & 1;
    u32 e = row.ell, b = x >> e, skip = b % stride;
    u32 prefix = data[b / stride];
    if (prefix > row.n)
        return true;
    u32 pos = b - skip + prefix;
    data += directory(e, stride);
    if (skip) {
        u32 j = pos >> 5, bits = data[j] & (~0u << (pos & 31));
        while (true) {
            u32 count = pop(bits);
            if (skip <= count)
                break;
            skip -= count;
            if (32 * (j + 1) >= high(e) + row.n)
                return true;
            bits = data[++j];
        }
        while (--skip)
            bits &= bits - 1;
        pos = 32 * j + first(bits) + 1;
    }
    if (pos < b || pos - b > row.n)
        return true;
    u32 mask = (1u << e) - 1, low = high(e) + row.n + (pos - b) * e;
    while (!((data[pos >> 5] >> (pos & 31)) & 1)) {
        if (pos - b == row.n)
            return true;
        u32 code = read32(data, low) & mask;
        if (code >= (x & mask))
            return code == (x & mask);
        ++pos;
        low += e;
    }
    return false;
}
} // namespace f31
#undef F31_HD
