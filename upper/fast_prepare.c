// Untrusted witness generation only. See fast_prepare.py for build and use.
// Each stage of edge_route.cpp exchanges bits differing in one index bit.
// Keep all 2^22 lanes, since a route can temporarily use padding lanes.
#include <stdint.h>
#include <string.h>

enum { N = (1 << 22) / 64, RECORD = 4 + N * 8 };

static inline uint64_t mask_at(const char *mask, unsigned i) {
    uint64_t word;
    memcpy(&word, mask + 8 * i, 8); // odd records may be unaligned
    return word;
}

int apply_network(uint64_t *restrict data, const char *restrict records) {
    for (unsigned stage = 0; stage < 43; ++stage, records += RECORD) {
        uint32_t d;
        memcpy(&d, records, 4);
        if (d != (1u << (stage <= 21 ? stage : 42 - stage))) return 1;
        const char *mask = records + 4;
        if (d < 64) {
            // Pairs are within a single word. Reject non-low endpoints.
            uint64_t low = UINT64_MAX / ((UINT64_C(1) << d) + 1);
            uint64_t used = 0;
            for (unsigned i = 0; i < N; ++i) {
                uint64_t m = mask_at(mask, i);
                used |= m;
                for (unsigned j = 0; j < 4; ++j) {
                    uint64_t x = data[j*N+i];
                    uint64_t t = (x ^ (x >> d)) & m;
                    data[j*N+i] = x ^ t ^ (t << d);
                }
            }
            if (used & ~low) return 2;
        } else {
            // Pairs are in disjoint blocks of words.
            unsigned gap = d / 64;
            uint64_t invalid = 0;
            for (unsigned base = 0; base < N; base += 2*gap) {
                for (unsigned i = base; i < base + gap; ++i) {
                    uint64_t m = mask_at(mask, i);
                    invalid |= mask_at(mask, i+gap);
                    for (unsigned j = 0; j < 4; ++j) {
                        uint64_t *x = data + j*N + i;
                        uint64_t t = (x[0] ^ x[gap]) & m;
                        x[0] ^= t;
                        x[gap] ^= t;
                    }
                }
            }
            if (invalid) return 2;
        }
    }
    return 0;
}
