#pragma once
#include "finish31.hpp"
#include <algorithm>
#include <stdexcept>
#include <vector>
namespace f31 {
inline void insist(bool ok) {
    if (!ok)
        throw std::runtime_error("invalid finish31 table");
}
inline Entry layout(u32 n, u32 stride, u64 offset) {
    insist(n <= shifts && stride > 0 && offset % 16 == 0);
    Entry row{offset, n, 0};
    if (n && n < shifts) {
        u32 best = denseBytes;
        for (u32 e = 1; e <= 20; e++) {
            u32 cost = bytes(n, e, stride);
            if (cost < best) {
                best = cost;
                row.ell = e;
            }
        }
    }
    return row;
}
inline void put(u32 *p, u32 pos, u32 v) {
    p[pos >> 5] |= v << (pos & 31);
    if (pos & 31)
        p[(pos >> 5) + 1] |= v >> (32 - (pos & 31));
}
// dense is the trusted reference generated from the solver for this row.
// Record prefix counts, then unary quotients and tightly packed remainders.
inline void pack(const u32 *dense, u32 *dst, Entry row, u32 stride) {
    u32 e = row.ell;
    if (!e) {
        if (row.n && row.n < shifts)
            std::copy_n(dense, denseBytes / 4, dst);
        return;
    }
    std::fill_n(dst, bytes(row.n, e, stride) / 4, 0u);
    u32 *p = dst + directory(e, stride);
    u32 bucket = 0, i = 0;
    auto delimit = [&]() {
        put(p, bucket + i, 1);
        ++bucket;
        if (bucket < high(e) && !(bucket % stride))
            dst[bucket / stride] = i;
    };
    for (u32 j = 0; j < shifts / 32; ++j) {
        for (u32 w = dense[j]; w; w &= w - 1) {
            u32 x = j * 32 + first(w);
            while (bucket < (x >> e))
                delimit();
            insist(i < row.n);
            put(p, high(e) + row.n + e * i, x & ((1u << e) - 1));
            ++i;
        }
    }
    while (bucket < high(e))
        delimit();
    insist(i == row.n);
}
// Independent sequential decoder. No random-access select or low-word helper.
// Check all delimiters, all checkpoints and all reconstruction bits, even when
// a full 933120-query GPU scan would be expensive.
inline void verify(const u32 *dense, const u32 *src, Entry row, u32 stride) {
    u32 e = row.ell;
    if (!e) {
        for (u32 j = 0; j < shifts / 32; ++j)
            insist(dense[j] == (!row.n ? 0u : row.n == shifts ? ~0u : src[j]));
        return;
    }
    const u32 *p = src + directory(e, stride);
    u32 i = 0, previous = 0;
    for (u32 b = 0; b < high(e); ++b) {
        if (b % stride == 0)
            insist(src[b / stride] == i);
        while (!((p[(i + b) / 32] >> ((i + b) % 32)) & 1)) {
            insist(i < row.n);
            u32 pos = high(e) + row.n + i * e;
            u64 word = p[pos / 32] + (u64(p[pos / 32 + 1]) << 32);
            u32 x = (b << e) + ((word >> (pos % 32)) % (1u << e));
            insist(x < shifts && (!i || x > previous) && (dense[x / 32] & (1u << (x % 32))));
            previous = x;
            ++i;
        }
    }
    insist(i == row.n);
    u32 n = 0;
    for (u32 j = 0; j < shifts / 32; j++)
        n += pop(dense[j]);
    insist(n == row.n);
}
} // namespace f31
