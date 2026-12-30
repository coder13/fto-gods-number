// Subset zeta transform. A chosen set of 22-move goals misses exactly the
// rows whose full set of possible terminal classes lies in its complement.
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
using U = uint32_t;
using W = uint64_t;
constexpr U L = 1u << 26;
int main() {
    const U w[] = {288, 288, 288, 288, 96,  288, 288, 96,  288, 288, 144, 288, 288,
                   288, 288, 288, 288, 144, 96,  36,  144, 144, 144, 288, 72,  72};
    std::vector<W> count(L);
    W v;
    U m;
    while (std::cin >> m >> v) {
        if (!m || (m & 1) || m >= 2 * L || !v)
            throw std::runtime_error("invalid mask");
        count[m >> 1] += v;
    }
    for (U k = 1; k < L; k *= 2)
        for (U i = 0; i < L; i += 2 * k)
            for (U j = i; j < i + k; j++)
                count[j + k] += count[j];
    if (count.back() != 6617546556ull)
        throw std::runtime_error("incomplete histogram");
    W best[5509];
    U choice[5509] = {};
    std::fill_n(best, 5509, ~W(0));
    U min = 27;
    W ceil = 0;
    std::vector<U> weights(8192);
    for (U i = 1; i < 8192; i++)
        weights[i] = weights[i & (i - 1)] + w[__builtin_ctz(i)];
    for (U hi = 0; hi < 8192; hi++) {
        U base = 0;
        for (U h = hi; h; h &= h - 1)
            base += w[13 + __builtin_ctz(h)];
        for (U lo = 0; lo < 8192; lo++) {
            U i = hi * 8192 + lo, a = base + weights[lo], b = 5508 - a;
            W c = count[i];
            if (a)
                ceil = std::max(ceil, (c + a - 1) / a);
            if (!c)
                min = std::min(min, 26u - __builtin_popcount(i));
            if (c < best[b]) {
                best[b] = c;
                choice[b] = ((L - 1) ^ i) << 1;
            }
        }
    }
    std::cout << "minimum groups " << min << " max congestion " << ceil << "\n";
    W seen = ~W(0);
    for (U k = 0; k <= 5508; k++)
        if (best[k] < seen) {
            seen = best[k];
            std::cout << "weight " << k << " uncovered " << seen << " targets";
            for (U j = choice[k]; j; j &= j - 1)
                std::cout << " " << __builtin_ctz(j);
            std::cout << "\n";
        }
}
