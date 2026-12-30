#define main key_search_entry
#include "key_search.cpp"
#undef main
#include "native_returns.hpp"

int main(int argc, char **argv) {
    U limit = argc > 1 ? std::stoul(argv[1]) : 7;
    std::ifstream in("native-key.bin", std::ios::binary);
    load(in, solved);
    load(in, moves);
    load(in, frames);
    load(in, sites);
    load(in, bs);
    load(in, base);
    load(in, syms);
    build_graph();
    build_shifts();
    native_returns::build(limit);
    // Recover a full 60-site state for each ring via its BFS parent.
    std::vector<State> states{solved};
    std::unordered_map<Ring, U, Hash> ids;
    for (U q = 0; q < graph.size(); ++q) {
        require(ids.emplace(ring(states.at(q)), q).second);
        for (U mask = graph[q].valid; mask;) {
            U m = bit(mask);
            if (graph[q].next[m] == states.size()) {
                State y;
                for (U j = 0; j < 60; ++j)
                    y[j] = states[q][moves[m][j]];
                states.push_back(y);
            }
        }
    }
    // Every shift must act by the same colour substitution at all endpoints.
    // Such substitutions commute with every site permutation, so replaying one
    // representative per orbit proves the first-return property for all lifts.
    for (U e = 0; e < 81; ++e) {
        auto &lift = native_returns::lift[e];
        auto x = ring(solved), y = ring(states[lift[0]]);
        State map{};
        for (U i = 0; i < 24; ++i)
            map[x[i]] = y[i];
        for (U q = 0; q < states.size(); ++q) {
            auto src = native_returns::source[q], dst = native_returns::source[lift[q]];
            if (!src.shift)
                require(src.orbit == dst.orbit && dst.shift == e);
            auto t = ring(states[q]);
            for (auto &c : t)
                c = map[c];
            require(t == ring(states[lift[q]]));
        }
    }
    W counts[9] = {};
    for (U q = 0; q < graph.size(); ++q)
        native_returns::iterate(q, limit, [&](U dst, U n, W w) {
            require(dst < graph.size() && n <= limit && !(w >> (4 * n)));
            ++counts[n];
            if (native_returns::source[q].shift)
                return;
            State s = states[q];
            for (U k = n; k; --k) {
                U m = (w >> (4 * (k - 1))) & 15;
                auto x = s;
                for (U j = 0; j < 60; ++j)
                    s[j] = x[moves[m][j]];
                if (k > 1)
                    require(!ids.count(ring(s)));
            }
            require(ring(s) == ring(states[dst]));
        });
    W expected[] = {0, 0, 0, 384, 1632, 56112, 270936, 1714656, 11963784};
    for (U n = 3; n <= limit; ++n) {
        std::cout << n << " " << counts[n] / 81 << std::endl;
        require(counts[n] == expected[n] * 81);
    }
}
