#pragma once
// First returns in the native ring coordinates. Include after build_graph.
namespace native_returns {
struct Jump {
    U word;
    uint16_t dst;
};
struct Source {
    uint16_t orbit;
    Byte shift;
};
inline std::vector<Source> source;
inline std::array<std::vector<Jump>, 9> jumps[460];
inline std::vector<uint16_t> lift[81];

template <class F> inline void iterate(U r, U maxLength, F &&take) {
    const auto s = source[r];
    const auto &table = lift[s.shift];
    for (U n = 3; n <= std::min(maxLength, 8u); ++n)
        for (auto j : jumps[s.orbit][n])
            take(U(table[j.dst]), n, W(j.word));
}

inline void build(U maxLength) {
    require(maxLength <= 8 && graph.size() == 37260);
    for (auto &row : jumps)
        for (auto &list : row)
            list.clear();
    Ring perm[16];
    for (U m = 0; m < 16; ++m)
        for (U j = 0; j < 24; ++j) {
            perm[m][j] = std::find(sites.begin(), sites.end(), moves[m][sites[j]]) - sites.begin();
            require(perm[m][j] < 24);
        }
    auto step = [&](const Ring &x, U m) {
        Ring y;
        for (U j = 0; j < 24; ++j)
            y[j] = x[perm[m][j]];
        return y;
    };
    // Encode each edge by its solved index in sites. Its quotient by three
    // identifies the triple and the remainder is the cyclic label.
    Ring start = ring(solved);
    for (U i = 0; i < 12; ++i)
        start[i] = i;
    std::vector<Ring> exact{start};
    exact.reserve(graph.size());
    for (U q = 0; q < graph.size(); ++q)
        for (U mask = graph[q].valid; mask;) {
            U m = bit(mask), dst = graph[q].next[m];
            Ring y = step(exact[q], m);
            if (dst == exact.size())
                exact.push_back(y);
            require(dst < exact.size() && exact[dst] == y);
        }
    std::unordered_map<Ring, U, Hash> id;
    for (U q = 0; q < exact.size(); ++q)
        require(id.emplace(exact[q], q).second);
    for (U e = 0; e < 81; ++e) {
        Byte map[12];
        for (U i = 0, d = e; i < 12; i += 3, d /= 3)
            for (U j = 0; j < 3; ++j)
                map[i + j] = i + (j + d) % 3;
        lift[e].resize(exact.size());
        for (U q = 0; q < exact.size(); ++q) {
            Ring y = exact[q];
            for (U i = 0; i < 12; ++i)
                y[i] = map[y[i]];
            lift[e][q] = id.at(y);
        }
    }
    // Rotating each triple until its first occurrence has label zero
    // identifies exactly the configurations related by these 81 shifts.
    auto canonical = [](Ring x) {
        Byte d[4] = {3, 3, 3, 3};
        for (U i = 0; i < 12; ++i) {
            U a = x[i] / 3;
            if (d[a] == 3)
                d[a] = x[i] % 3;
            x[i] = 3 * a + (x[i] + 3 - d[a]) % 3;
        }
        return x;
    };
    std::vector<Ring> states;
    source.assign(exact.size(), {65535, 0});
    for (U q = 0; q < exact.size(); ++q)
        if (source[q].orbit == 65535) {
            for (U e = 0; e < 81; ++e) {
                auto &s = source[lift[e][q]];
                require(s.orbit == 65535);
                s = {uint16_t(states.size()), Byte(e)};
            }
            states.push_back(exact[q]);
        }
    require(states.size() == 460);
    // No point of a return of length n can be farther than n/2 from
    // the target set. Keep edges within that ball, including its rim.
    std::unordered_map<Ring, U, Hash> index;
    index.reserve(maxLength == 8 ? 5300000 : maxLength >= 6 ? 480000 : 45000);
    states.reserve(index.bucket_count());
    for (U i = 0; i < states.size(); ++i)
        require(index.emplace(canonical(states[i]), i).second);
    std::vector<Byte> dist(states.size());
    std::vector<std::array<U, 16>> next;
    next.reserve(index.bucket_count());
    for (U i = 0; i < states.size(); ++i) {
        std::array<U, 16> row;
        for (U m = 0; m < 16; ++m) {
            auto y = canonical(step(states[i], m));
            if (dist[i] == maxLength / 2) {
                auto it = index.find(y);
                row[m] = it == index.end() ? ~0u : it->second;
            } else {
                auto [it, fresh] = index.emplace(y, states.size());
                row[m] = it->second;
                if (fresh) {
                    states.push_back(y);
                    dist.push_back(dist[i] + 1);
                }
            }
        }
        next.push_back(row);
    }
    for (U src = 0; src < 460; ++src) {
        auto visit = [&](auto &&self, U i, U n, U last, U word) -> void {
            for (U mask = allowed[last]; mask;) {
                U m = bit(mask), j = next[i][m];
                if (j == ~0u || n + 1 + dist[j] > maxLength)
                    continue;
                U w = word * 16 + m;
                if (dist[j]) {
                    self(self, j, n + 1, m, w);
                } else if (n) {
                    Ring y = states[src];
                    for (U k = n + 1; k; --k)
                        y = step(y, (w >> (4 * (k - 1))) & 15);
                    U dst = id.at(y);
                    require(source[dst].orbit == j);
                    jumps[src][n + 1].push_back({w, uint16_t(dst)});
                }
            }
        };
        visit(visit, src, 0, 16, 0);
    }
}
} // namespace native_returns
