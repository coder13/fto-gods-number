// Analyze sorted output from cover.cu. The bit sets use the increasing AE slot order.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using U = uint32_t;
using W = uint64_t;
constexpr U C = 1396, E = 2956800, TAIL = 25085166;
void check(bool b) {
    if (!b)
        throw std::runtime_error("invalid cover data");
}
U read(std::istream &f) {
    U i;
    f.read(reinterpret_cast<char *>(&i), 4);
    check(bool(f));
    return i;
}
int main() {
    std::ifstream g("cover.bin", std::ios::binary);
    check(read(g) == 0x46544f32);
    U weight[C];
    for (auto &w : weight)
        w = read(g);
    std::array<std::ifstream, 4> f;
    for (int i = 0; i < 4; i++)
        f[i].open("mask" + std::to_string(i) + ".bin", std::ios::binary);
    W total = 0, hist[28] = {}, seen[27] = {}, singles[27] = {};
    U witnesses[27] = {};
    std::vector<std::pair<U, U>> masks;
    masks.reserve(TAIL);
    U last = 0, minimal = 27;
    for (U k = 0; k < TAIL; k++) {
        U id = read(f[0]);
        check(id < C * E && (!k || id > last));
        last = id;
        U r = 0;
        for (int i = 0; i < 4; i++) {
            int x = f[i].get();
            check(x >= 0);
            r |= U(x) << (i * 8);
        }
        check(r && (r >> 27) == 0);
        U w = weight[id / E];
        total += w;
        U n = __builtin_popcount(r);
        hist[n] += w;
        minimal = std::min(n, minimal);
        for (U t = r; t; t &= t - 1) {
            U j = __builtin_ctz(t);
            seen[j] += w;
            if (n == 1) {
                singles[j] += w;
                witnesses[j] = id;
            }
        }
        masks.emplace_back(r, w);
    }
    for (auto &s : f)
        check(s.peek() == EOF);
    check(total == 6617546556ULL);
    std::cout << "total " << total << " min " << minimal << "\n";
    for (U i = 1; i <= 27; i++)
        if (hist[i])
            std::cout << "popcount " << i << " " << hist[i] << "\n";
    for (U i = 0; i < 27; i++)
        std::cout << "target " << i << " appears " << seen[i] << " sole " << singles[i]
                  << " example " << witnesses[i] << "\n";
    std::sort(masks.begin(), masks.end());
    std::ofstream out("histogram.txt");
    for (size_t i = 0; i < masks.size();) {
        auto id = masks[i].first;
        W n = 0;
        while (i < masks.size() && masks[i].first == id)
            n += masks[i++].second;
        out << id << " " << n << "\n";
    }
    check(bool(out));
}
