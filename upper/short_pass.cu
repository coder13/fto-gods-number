// A bounded, streaming survey of every incomplete key in the short family.
// Recompute its input mask on the CPU, try detours on the GPU, and sample
// against the uncompressed CPU implementation. This writes counts only.
#define REPAIR_LIBRARY
#include "repair.cu"
#include "repair_front.cpp"
#include <omp.h>

namespace {
struct Paths {
    U q, end[4];
    std::vector<Route> words;
};
// Within a team each lane tests a different stored anchor. A team owns
// one input row. The early exit is collective, including the last partial
// team of anchors. No implicit warp synchronisation is required.
template <U L>
__global__ void grouped(Tables a, const Route *paths, uint4 ends, const Row *rows, U n, U *sol) {
    U t = blockIdx.x * blockDim.x + threadIdx.x, i = t / L, lane = t % L;
    if (i >= n)
        return;
    constexpr U team = 0xffffffffu >> (32 - L);
    U mask = team << ((t & 31) / L * L);
    Row r = rows[i];
    U j = 0;
    // Identity normalization was checked at input. Shapes with a unique
    // normalizer can skip this first probe.
    if ((a.t[PAT + 58 * paths[0].q()] & 255) == 1)
        ++j;
    for (; j < ends.w; ++j) {
        U d = (j >= ends.x) + (j >= ends.y) + (j >= ends.z);
        Row x = r;
        Route path = paths[j];
        for (U z = 0; z < d; ++z) {
            U k = a.t[COR + 16 * x.c + path.move(z)];
            U p = (k >> 16) & 31, q = (k >> 21) & 31, s = k >> 26;
            U b = x.b >> p, c = x.b >> q, e = x.b >> s;
            x.b ^= (((b ^ c) & 3) << p) ^ (((c ^ e) & 3) << q) ^ (((e ^ b) & 3) << s);
            x.c = k & 65535;
        }
        U p = PAT + 58 * path.q(), tag = a.t[p], v = a.t[RANK + x.b];
        bool ok = false;
        for (U m = 1; m <= (tag & 255); ++m) {
            U z = a.t[p + m], g = z >> 8, e = z & 255;
            U c = a.sym[24 * x.c + g], k = (tag >> 8) * M + a.t[SYM + g * M + v];
            U end = a.offset[k + 1];
            for (U l = a.offset[k] + lane; l < end; l += L) {
                U s = a.anchors[l], h = s & 0xfffff;
                U u = h % C, f = a.diff[360 * (u >> 5) + (c >> 5)];
                U y = f ^ a.action[(f & ~31u) + (u & 31)] ^ (c & 31);
                U cost = (s >> 20) + a.dist[81 * y + a.sub[81 * e + h / C]];
                if (d + cost <= 22) {
                    ok = true;
                    break;
                }
            }
            ok = __any_sync(mask, ok);
            if (ok)
                break;
        }
        if (ok)
            break;
    }
    if (!lane)
        sol[i] = j;
}
__global__ void firstHit(Tables a, const Route *routes, U e0, U e1, U e2, const Row *rows, U n,
                         U *sol) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n)
        return;
    Row x = rows[i];
    for (U j = 0; j < e2; ++j) {
        U d = (j >= e0) + (j >= e1);
        if (finish(a, x, routes[j], d, 22 - d)) {
            sol[i] = j;
            return;
        }
    }
    sol[i] = e2;
}
std::array<Paths, 81> makePaths(const Probe &a, U ring, U unit, U depth) {
    std::array<Paths, 81> p{};
    for (U q = 0; q < Q; ++q) {
        U base = PAT + 58 * q;
        if ((a.t[base] >> 8) != ring)
            continue;
        for (U i = 1; i <= (a.t[base] & 255); ++i) {
            U z = a.t[base + i];
            if ((z >> 8) != unit)
                continue;
            auto &v = p.at(z & 255);
            check(v.words.empty());
            v.q = q;
            auto emit = [&](Route x) { v.words.push_back(x); };
            for (U d = 0; d <= depth; ++d) {
                routes(a, q, 16, d, 0, 0, emit, false);
                v.end[d] = v.words.size();
            }
            check(v.end[0] == 1 && v.end[depth] <= 512);
        }
    }
    for (auto &v : p)
        check(v.end[0] == 1);
    return p;
}
} // namespace
int main(int argc, char **argv) {
    check(argc == 3 || argc == 5 || argc == 6);
    U depth = argc > 3 ? 3 : 2;
    U width = argc > 3 ? std::stoul(argv[3]) : 1;
    check(depth == 2 || width == 4 || width == 8 || width == 16 || width == 32);
    U single = argc == 6 ? std::stoul(argv[5]) : 0;
    std::vector<uint8_t> xb(C * 12);
    if (depth == 3) {
        In f(argv[4]);
        f.read(xb.data(), xb.size());
        f.end();
        for (U c = 0; c < C; ++c) {
            U seen = 0;
            for (U j = 0; j < 12; ++j) {
                U k = xb[12 * c + j];
                check(k < 12);
                seen |= 1u << k;
            }
            check(seen == 4095);
        }
    }
    auto start = std::chrono::steady_clock::now();
    Probe cpu(argv[1], depth == 3);
    In file(argv[2]);
    std::vector<Counts> counts(N);
    file.read(counts.data(), N);
    file.end();
    Masks masks(cpu);
    U unit = 24;
    for (U g = 0; g < 24; ++g) {
        bool identity = true;
        for (U m = 0; m < 16; ++m)
            identity &= cpu.t[3 + 16 * g + m] == m;
        if (identity) {
            check(unit == 24);
            unit = g;
        }
    }
    check(unit < 24);
    Product product(cpu);
    std::vector<U> sub;
    for (auto &row : cpu.sub)
        sub.insert(sub.end(), row, row + 81);
    auto sym = cpu.sym;
    for (auto &c : sym)
        c = product.code[c];
    auto scores = cpu.anchors;
    for (auto &s : scores) {
        U c = (s & 0xfffff) % C;
        s = s - c + product.code[c];
    }
    Tables a{load(cpu.t), load(cpu.offset),   load(scores),         load(sub),
             load(sym),   load(product.diff), load(product.action), load(product.dist)};
    Row *rows = alloc<Row>(cap);
    U *sol = alloc<U>(cap);
    Route *paths = alloc<Route>(512);
    std::vector<U> result(cap);
    std::vector<Row> host;
    W total[5]{}, weight = 0;
    std::vector<std::array<std::vector<Row>, 81>> lanes(omp_get_max_threads());
    for (U ring : {1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 19}) {
        if (single && ring != single)
            continue;
        auto plans = makePaths(cpu, ring, unit, depth);
        U w = cpu.t[3 + 24 * 16 + 82 * ring];
        check(w == ((ring == 1 || ring == 10 || ring == 19) ? 8 : 24));
        weight += w;
        W hist[5]{}, byEdge[81]{}, expected = 0, checked = 0;
        std::vector<uint16_t> byCentre(depth == 3 ? 81 * M : 0);
        U positive = 0;
        std::vector<U> keys;
        for (U v = 0; v < M; ++v) {
            U n = counts[ring * M + v].n;
            check(n <= H);
            if (n) {
                keys.push_back(v);
                expected += n;
                ++positive;
            }
        }
        for (U first = 0; first < keys.size();) {
            U end = first;
            W batch = 0;
            while (end < keys.size() && batch < 80000000)
                batch += counts[ring * M + keys[end++]].n;
            for (auto &thread : lanes)
                for (auto &group : thread)
                    group.clear();
#pragma omp parallel for schedule(dynamic, 32)
            for (U k = first; k < end; ++k) {
                U v = keys[k], n = 0;
                auto &thread = lanes[omp_get_thread_num()];
                for (U c = 0; c < C; ++c) {
                    for (Bits x = masks.missing(cpu, ring * M + v, c, 22); x; x &= x - 1) {
                        U e = W(x) ? __builtin_ctzll(W(x)) : 64 + __builtin_ctzll(W(x >> 64));
                        thread[e].push_back({cpu.bMap[v], c});
                        ++n;
                    }
                }
                check(n == counts[ring * M + v].n);
            }
            W done = 0;
            for (U e = 0; e < 81; ++e) {
                auto &p = plans[e];
                host.clear();
                for (auto &thread : lanes)
                    host.insert(host.end(), thread[e].begin(), thread[e].end());
                done += host.size();
                gpu(cudaMemcpy(paths, p.words.data(), p.words.size() * 8, cudaMemcpyHostToDevice));
                for (U lo = 0; lo < host.size(); lo += cap) {
                    U n = std::min(U(host.size()) - lo, cap);
                    gpu(cudaMemcpy(rows, host.data() + lo, 8ull * n, cudaMemcpyHostToDevice));
                    auto ends = make_uint4(p.end[0], p.end[1], p.end[2], p.end[depth]);
#define LAUNCH(L) grouped<L><<<(n * L + 127) / 128, 128>>>(a, paths, ends, rows, n, sol)
                    switch (width) {
                    case 4: LAUNCH(4); break;
                    case 8: LAUNCH(8); break;
                    case 16: LAUNCH(16); break;
                    case 32: LAUNCH(32); break;
                    default:
                        firstHit<<<(n + 127) / 128, 128>>>(a, paths, p.end[0], p.end[1], p.end[2],
                                                           rows, n, sol);
                    }
#undef LAUNCH
                    gpu(cudaGetLastError());
                    gpu(cudaMemcpy(result.data(), sol, 4ull * n, cudaMemcpyDeviceToHost));
                    for (U i = 0; i < n; ++i) {
                        U x = result[i];
                        check(x <= p.end[depth]);
                        ++hist[(x >= p.end[0]) + (x >= p.end[1]) + (x >= p.end[2]) +
                               (depth == 3 && x >= p.end[3])];
                        byEdge[e] += x == p.end[depth];
                        if (depth == 3 && x == p.end[depth]) {
                            // Opposite centres in physical order, before the
                            // corner normalization used in the ORW1 keys.
                            Row b = host[lo + i];
                            U value = 0;
                            for (U k = 0; k < 12; ++k)
                                value |= ((b.b >> (2 * xb[12 * b.c + k])) & 3) << (2 * k);
                            U v = cpu.t[RANK + value];
                            check(v < M && cpu.bMap[v] == value);
                            check(++byCentre[e * M + v] <= C);
                        }
                        if ((i & 65535) != 0)
                            continue;
                        Row b = host[lo + i];
                        U j = 0;
                        for (; j < p.end[depth]; ++j) {
                            U d = (j >= p.end[0]) + (j >= p.end[1]) + (j >= p.end[2]);
                            State y{p.q, b.c, b.b};
                            auto r = p.words[j];
                            W tests = 0;
                            for (U m = 0; m < d; ++m)
                                y = cpu.step(y, r.move(m), r.q());
                            if (cpu.hit(y, 22 - d, tests))
                                break;
                        }
                        check(j == x);
                        ++checked;
                    }
                }
            }
            check(done == batch);
            first = end;
        }
        for (int i = depth; i >= 0; --i)
            hist[i] += hist[i + 1];
        check(hist[0] == expected);
        if (ring == 1)
            check(hist[1] == 81742546 && hist[2] == 58554805 && hist[3] == 21874291);
        if (depth == 3) {
            if (ring == 1)
                check(hist[4] == 6001313);
            check(std::accumulate(byEdge, byEdge + 81, W(0)) == hist[4]);
            std::cout << "edge " << ring;
            for (W x : byEdge)
                std::cout << " " << x;
            std::cout << std::endl;
            std::vector<U> freq(C + 1);
            for (U e = 0; e < 81; ++e) {
                W n = 0;
                for (U v = 0; v < M; ++v) {
                    U t = byCentre[e * M + v];
                    ++freq[t];
                    n += t;
                }
                check(n == byEdge[e]);
            }
            std::cout << "multiplicity " << ring;
            for (U h = 0; h <= C; ++h)
                if (freq[h])
                    std::cout << " " << h << "=" << freq[h];
            std::cout << std::endl;
        }
        std::cout << "shape " << ring << " weight " << w << " positive " << positive << " open";
        for (U i = 0; i <= depth + 1; ++i) {
            total[i] += w * hist[i];
            std::cout << " " << hist[i];
        }
        std::cout << " audited " << checked << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                  << std::endl;
    }
    check(weight && (single || (weight == 216 && total[0] == 184078938424ULL &&
                                total[3] == 42371536344ULL)));
    std::cout << "weighted";
    for (U i = 0; i <= depth + 1; ++i)
        std::cout << " " << total[i];
    std::cout << std::endl;
}
