// Standalone integer-format tests. No ORW1 data or GPU required.
#include "finish31_pack.hpp"
#include <iostream>
#include <numeric>
#include <random>

using namespace f31;
namespace {
template <u32 stride> void run() {
    std::mt19937 rng(31);
    std::vector<u32> order(shifts);
    std::iota(order.begin(), order.end(), 0);
    std::shuffle(order.begin(), order.end(), rng);
    auto test = [](const std::vector<u32> &ref, u32 n) {
        auto r = layout(n, stride, 16);
        std::vector<u32> pool(4 + bytes(n, r.ell, stride) / 4, 0xdeadbeef);
        pack(ref.data(), pool.data() + 4, r, stride);
        verify(ref.data(), pool.data() + 4, r, stride);
        for (u32 i = 0; i < shifts; ++i)
            insist(missed<stride>(pool.data(), r, i) == bool(ref[i / 32] >> (i % 32) & 1));
        for (u32 j = 0; j < 4; ++j) insist(pool[j] == 0xdeadbeef);
        auto changed = ref;
        changed[0] ^= 1;
        bool rejected = false;
        try { verify(changed.data(), pool.data() + 4, r, stride); }
        catch (const std::runtime_error &) { rejected = true; }
        insist(rejected);
    };
    for (u32 n : {0u, 1u, 2u, 31u, 32u, 33u, 80u, 81u, 82u, 512u, 1999u, 65536u,
                  121119u, 400000u, shifts-1, shifts}) {
        std::vector<u32> bits(shifts / 32);
        for (u32 j = 0; j < n; ++j)
            bits[order[j] / 32] |= 1u << (order[j] % 32);
        test(bits, n);
    }
    // Very long runs, both ends of the universe and empty high buckets.
    for (u32 n : {1u, 2u, 130u, 16384u}) {
        std::vector<u32> bits(shifts / 32);
        for (u32 j = 0; j < n; ++j) {
            u32 x = (j & 1) ? (j / 2) : (shifts - 1 - j / 2);
            bits[x / 32] |= 1u << (x % 32);
        }
        test(bits, n);
    }
    insist(missed<stride>(nullptr, Entry{0, absent, 0}, 0));
    std::cout << "stride " << stride << " masks 20 shifts " << 20ull * shifts
              << " corrupted references rejected 20\n";
}
}
int main() {
    run<8>();
    run<16>();
    run<32>();
    run<64>();
}
