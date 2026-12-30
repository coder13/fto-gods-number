// Project the joint shortest-route distribution onto the current ten labels.
// Each pair contributes to exactly one support. The fixed-corner count is
// over actual starts, even when several words reach a particular label.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>
using U = uint32_t;
using W = uint64_t;
constexpr U mask = 76929280;
struct Orbit {
    U size;
    std::array<U, 81> adj;
    std::map<U, W> counts;
};
void check(bool b) {
    if (!b)
        throw std::runtime_error("bad joint data");
}
int main(int argc, char **argv) {
    std::ifstream f("joint.bin", std::ios::binary);
    auto read = [&]() {
        U w;
        f.read((char *)&w, 4);
        check(bool(f));
        return w;
    };
    std::vector<Orbit> orbits(read());
    check(orbits.size() == 10568);
    for (auto &o : orbits) {
        o.size = read();
        U n = read();
        while (n--) {
            U key = read(), v = read();
            o.counts[key & mask] += v;
        }
        for (auto &j : o.adj) {
            j = read();
            check(j < orbits.size());
        }
    }
    check(f.peek() == EOF);
    std::map<U, W> removed;
    if (argc > 1) {
        std::ifstream r(argv[1]);
        U m;
        W n;
        while (r >> m >> n)
            removed[m & mask] += n;
        check(r.eof() && removed[0] == 4780800);
    }
    // For singleton supports, sum just the short candidate lists.
    for (U i = 0; i < 27; i++)
        if (mask >> i & 1) {
            U bit = 1u << i;
            W pairs = 0, both = 0, n = 0, slots = 0;
            auto get = [](const Orbit &o, U k) {
                auto it = o.counts.find(k);
                return it == o.counts.end() ? W(0) : it->second;
            };
            for (auto &o : orbits) {
                W a = get(o, bit);
                if (!a)
                    continue;
                n += o.size * a;
                slots++;
                for (auto j : o.adj) {
                    W w = 960ull * o.size * a;
                    pairs += w * get(orbits[j], 0);
                    both += w * get(orbits[j], bit);
                }
            }
            check(2 * pairs + both >= removed[bit]);
            std::cout << "label " << i << " projections " << n << " edge_classes " << slots
                      << " one_side " << 2 * pairs << " both " << both << " direct " << removed[bit]
                      << " remaining " << 2 * pairs + both - removed[bit] << '\n';
        }
}
