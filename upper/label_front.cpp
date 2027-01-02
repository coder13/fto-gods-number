// Extract every failed 22-turn shift in a single projection label, across
// all normalizing shapes. Keep the eight-byte BRF1 format and stable order.
#define BACKFILL_LIBRARY
#define REPAIR_LIBRARY
#include "backfill.cpp"
#include "repair_front.cpp"
#include <omp.h>
#include <chrono>
#include <string>

namespace {
constexpr U TABLE = 3 + 24 * 16;
struct Offset {
    U e, q;
};
std::vector<Offset> select(const Probe &a, U s, U label) {
    std::vector<Offset> v;
    for (U e = 0; e < 81; ++e) {
        if (a.t[TABLE + 82 * s + 1 + e] != label)
            continue;
        U q = Q;
        for (U i = 0; i < Q; ++i) {
            U p = PAT + 58 * i;
            if (a.t[p] >> 8 != s)
                continue;
            for (U j = 1; j <= (a.t[p] & 255); ++j)
                if (a.t[p + j] == e) {
                    check(q == Q);
                    q = i;
                }
        }
        check(q < Q);
        v.push_back({e, q});
    }
    return v;
}
std::array<U, 81> canonical(const Probe &a, U s) {
    std::array<U, 81> result;
    result.fill(Q);
    for (U i = 0; i < Q; ++i) {
        U p = PAT + 58 * i;
        if (a.t[p] >> 8 != s)
            continue;
        for (U j = 1; j <= (a.t[p] & 255); ++j)
            if (a.t[p + j] < 81) {
                U e = a.t[p + j];
                check(result[e] == Q);
                result[e] = i;
            }
    }
    for (auto x : result)
        check(x < Q);
    return result;
}

// Independent of Masks::missing. For each terminal corner displacement,
// precompute which of the three selected offsets each radius would miss.
// Keys declared complete must leave no bit at any corner. This needs no
// second copy of the frontiers and skips the much more expensive 81-bit
// calculation on the complete keys.
W checkComplete(const Probe &a, U s, const std::vector<Counts> &counts,
                const std::vector<Offset> &selected) {
    check(selected.size() == 3);
    std::vector<uint8_t> fail(5 * H);
    for (U b = 0; b < 81; ++b)
        for (U c = 0; c < C; ++c) {
            for (U j = 0; j < 3; ++j) {
                U d = a.dist[81 * c + a.sub[selected[j].e][b]];
                check(d <= 11);
                for (U radius = 6; radius < d; ++radius)
                    fail[(radius - 6) * H + b * C + c] |= 1 << j;
            }
        }
    W keys = 0;
#pragma omp parallel for schedule(dynamic, 64) reduction(+ : keys)
    for (U k = s * M; k < (s + 1) * M; ++k) {
        if (counts[k].n)
            continue;
        ++keys;
        U begin = a.offset[k], end = a.offset[k + 1];
        check(begin < end);
        if (a.anchors[begin] >> 20 <= 11)
            continue;
        struct Ref {
            const uint16_t *relative;
            const uint8_t *miss;
        };
        Ref ref[96];
        for (U i = begin; i < end; ++i) {
            U entry = a.anchors[i], h = entry & 0xfffff;
            ref[i - begin] = {a.rel.data() + (h % C) * C,
                              fail.data() + (16 - (entry >> 20)) * H + (h / C) * C};
        }
        for (U c = 0; c < C; ++c) {
            U live = 7;
            for (U i = 0; i < end - begin && live; ++i)
                live &= ref[i].miss[ref[i].relative[c]];
            check(!live);
        }
    }
    return keys;
}
} // namespace
int main(int argc, char **argv) {
    if (argc < 5 || argc > 6) {
        std::cerr
            << "label_front words.bin counts22.bin label newDirectory [--check-zero|--zero-only]\n";
        return 2;
    }
    U label = std::stoul(argv[3]);
    bool zeros = argc == 6 && std::string(argv[5]) == "--zero-only";
    bool audit = argc == 6 && !zeros;
    check(label && label < 27 && (!audit || std::string(argv[5]) == "--check-zero"));
    auto start = std::chrono::steady_clock::now();
    Probe a(argv[1], false);
    Masks m(a);
    std::vector<Counts> counts(N);
    In f(argv[2]);
    f.read(counts.data(), N);
    f.end();
    for (U j = 0; j < 16; ++j)
        check(a.t[3 + j] == j);
    for (U c = 0; c < C; ++c)
        check(a.sym[24 * c] == c);
    for (U v = 0; v < M; ++v)
        check(a.t[SYM + v] == v);
    W overall = 0, size = 0;
    std::cout << "label " << label << (zeros ? " zero_only " : " check_zero ") << (zeros || audit)
              << " threads " << omp_get_max_threads() << std::endl;
    for (U s = 1; s < 27; ++s) {
        auto offsets = select(a, s, label);
        if (offsets.empty())
            continue;
        auto pattern = canonical(a, s);
        Bits chosen = 0;
        std::cout << "offsets " << s;
        for (auto x : offsets) {
            check(pattern[x.e] == x.q);
            chosen |= Bits(1) << x.e;
            std::cout << " " << x.e << "=" << x.q;
        }
        std::cout << std::endl;
        U weight = a.t[TABLE + 82 * s];
        if (zeros) {
            W total = checkComplete(a, s, counts, offsets);
            size += weight * offsets.size();
            overall += weight * offsets.size() * C * total;
            std::cout
                << "zero " << s << " keys " << total << " elapsed "
                << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                << std::endl;
            continue;
        }
        W allOpen = 0, partial = 0;
        int threads = omp_get_max_threads();
        using List = std::array<std::vector<Pair>, 81>;
        std::vector<List> byThread(threads);
#pragma omp parallel reduction(+ : allOpen, partial)
        {
            auto &out = byThread[omp_get_thread_num()];
            // All keys for one thread form a contiguous interval.
            U first = W(M) * omp_get_thread_num() / omp_get_num_threads();
            U last = W(M) * (omp_get_thread_num() + 1) / omp_get_num_threads();
            for (U v = first; v < last; ++v) {
                U k = s * M + v, expected = counts[k].n;
                if (!expected && !audit)
                    continue;
                U n = 0;
                for (U c = 0; c < C; ++c) {
                    Bits bits = m.missing(a, k, c, 22);
                    n += __builtin_popcountll(W(bits)) + __builtin_popcountll(W(bits >> 64));
                    for (Bits x = bits & chosen; x; x &= x - 1) {
                        U e = W(x) ? __builtin_ctzll(W(x)) : 64 + __builtin_ctzll(W(x >> 64));
                        out[e].push_back({a.bMap[v], c});
                    }
                }
                check(n == expected);
                allOpen += n;
                partial += expected != 0;
            }
        }
        W total = 0;
        std::array<U, 81> sizes{};
        for (auto &rows : byThread)
            for (U e = 0; e < 81; ++e) {
                total += rows[e].size();
                sizes[e] += rows[e].size();
            }
        check(total <= UINT32_MAX);
        std::string path = std::string(argv[4]) + "/s" + std::to_string(s) + ".brf";
        FILE *o = fopen(path.c_str(), "wbx");
        check(o != nullptr);
        U head[] = {0x31465242, s, 0, M, 22, U(total)};
        check(fwrite(head, 4, 6, o) == 6);
        for (U e = 0; e < 81; ++e) {
            U h[] = {pattern[e], sizes[e]};
            check(fwrite(h, 4, 2, o) == 2);
            for (auto &rows : byThread)
                if (!rows[e].empty())
                    check(fwrite(rows[e].data(), 8, rows[e].size(), o) == rows[e].size());
        }
        check(!fclose(o));
        overall += weight * total;
        size += weight * offsets.size();
        std::cout << "shape " << s << " weight " << weight << " positive " << partial << " all "
                  << allOpen << " selected " << total << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                  << std::endl;
    }
    check(size > 0);
    std::cout << "label " << label << " offsets " << size << " entries " << size * C * M
              << " weighted " << overall << std::endl;
}
