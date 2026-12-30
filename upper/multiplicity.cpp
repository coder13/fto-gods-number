// Joint distribution of the number of terminal labels, counted separately on
// the two sides. Each distinct label requires a different shortest word on
// its own side. At depth eleven no length-ten word is available on that side.
#include <array>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <vector>
using U = uint32_t;
using W = uint64_t;
using Hist = std::array<W, 27>;
struct Orbit {
    U size;
    Hist labels{};
    std::array<U, 81> opposite;
};
void check(bool b) {
    if (!b)
        throw std::runtime_error("joint data mismatch");
}
int main(int argc, char **argv) {
    auto file = fopen(argc > 1 ? argv[1] : "joint.bin", "rb");
    check(file);
    auto read = [&]() {
        U x;
        check(fread(&x, 4, 1, file) == 1);
        return x;
    };
    const U n = read();
    check(n == 10568);
    std::vector<Orbit> orbits(n);
    W edge = 0, projections = 0, last = 0;
    for (auto &o : orbits) {
        edge += (o.size = read());
        U m = read();
        for (U i = 0; i < m; i++) {
            U mask = read(), w = read();
            check(mask < (1u << 27) && !(mask & 1) && w > 0);
            o.labels[__builtin_popcount(mask)] += w;
            projections += W(w) * o.size;
        }
        last += o.labels[0] * o.size;
        for (U &j : o.opposite) {
            j = read();
            check(j < n);
        }
    }
    check(fgetc(file) == EOF && !fclose(file));
    check(edge == 2956800 && projections == 6617546556ull + 96 && last == 96);
    W hist[27][27] = {};
    for (const auto &o : orbits) {
        Hist b{};
        for (U j : o.opposite)
            for (U k = 0; k < 27; k++)
                b[k] += orbits[j].labels[k];
        for (U i = 0; i < 27; i++)
            for (U j = 0; j < 27; j++)
                hist[i][j] += 960 * W(o.size) * o.labels[i] * b[j];
    }
    W more[53] = {}, mix[53] = {}, total = 0;
    for (U i = 0; i < 27; i++)
        for (U j = 0; j < 27; j++) {
            check(hist[i][j] == hist[j][i]);
            more[i + j] += hist[i][j];
            if (!i || !j)
                mix[i + j] += hist[i][j];
            total += hist[i][j];
        }
    check(total == 1155720372584474880ull && more[0] == 138240);
    puts("side_label_pairs exact cumulative with_an_eleven");
    W sum = 0;
    for (U k = 0; k <= 52; k++) {
        sum += more[k];
        printf("%u %llu %llu %llu\n", k, (unsigned long long)more[k], (unsigned long long)sum,
               (unsigned long long)mix[k]);
    }
}
