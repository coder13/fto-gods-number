// Compact product table for the corner action. The 32 even flip vectors
// form a normal subgroup K. Find and label K from REL1 alone, then compare
// the compressed lookup against EVERY ordered pair before uploading it.
#pragma once
namespace {
struct Product {
    std::vector<uint16_t> code, diff;
    std::vector<uint8_t> action, dist;
    Product(const Probe &a) : code(C, 65535), diff(360 * 360), action(C), dist(H) {
        auto rel = [&](U x, U y) -> U { return a.rel[x * C + y]; };
        auto mul = [&](U x, U y) -> U { return rel(rel(x, 0), y); };
        // The two 15-element conjugacy classes of even flips and the
        // global flip suffice. Enumeration is just a way to find the map.
        std::vector<U> k{0};
        for (U x = 1; x < C && k.size() < 32; ++x) {
            if (rel(x, 0) != x || std::find(k.begin(), k.end(), x) != k.end())
                continue;
            std::vector<U> conj;
            for (U y = 0; y < C && conj.size() <= 15; ++y) {
                U z = rel(y, mul(x, y));
                if (std::find(conj.begin(), conj.end(), z) == conj.end())
                    conj.push_back(z);
            }
            if (conj.size() > 15)
                continue;
            size_t n = k.size();
            for (U i = 0; i < n; ++i)
                k.push_back(mul(k[i], x));
        }
        check(k.size() == 32);
        for (U i = 0; i < 32; ++i)
            for (U j = 0; j < 32; ++j)
                check(mul(k[i], k[j]) == k[i ^ j]);
        std::vector<U> rep;
        for (U x = 0; x < C; ++x)
            if (code[x] == 65535) {
                for (U j = 0; j < 32; ++j) {
                    U z = mul(x, k[j]);
                    check(code[z] == 65535);
                    code[z] = 32 * rep.size() + j;
                }
                rep.push_back(x);
            }
        check(rep.size() == 360);
        for (U i = 0; i < 360; ++i) {
            for (U j = 0; j < 360; ++j)
                diff[i * 360 + j] = code[rel(rep[i], rep[j])];
            for (U f = 0; f < 32; ++f) {
                U v = code[rel(rep[i], mul(k[f], rep[i]))];
                check(v < 32);
                action[i * 32 + f] = v;
            }
        }
        // x = rep[i] k[f], y = rep[j] k[g]. If rep[i]^-1 rep[j]
        // has code 32 p + h, the resulting flip vector is p(f) xor h xor g.
        for (U x = 0; x < C; ++x) {
            U u = code[x];
            for (U e = 0; e < 81; ++e)
                dist[u * 81 + e] = a.dist[x * 81 + e];
            for (U y = 0; y < C; ++y) {
                U v = code[y], p = diff[360 * (u >> 5) + (v >> 5)];
                check((p ^ action[(p & ~31u) + (u & 31)] ^ (v & 31)) == code[rel(x, y)]);
            }
        }
    }
};
} // namespace
