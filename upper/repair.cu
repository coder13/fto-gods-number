// Try bounded additional paths from a BRF1 frontier. Success narrows an
// upper bound. A surviving shift is not a lower bound on puzzle distance.
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include <cuda_runtime.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <numeric>
#include "repair_product.hpp"
#include "repair_returns.hpp"
namespace {
void gpu(cudaError_t x) {
    if (x != cudaSuccess)
        throw std::runtime_error(cudaGetErrorString(x));
}
template <class T> T *alloc(size_t n) {
    T *p;
    gpu(cudaMalloc(&p, n * sizeof(T)));
    return p;
}
template <class T> T *load(const std::vector<T> &v) {
    auto p = alloc<T>(v.size());
    gpu(cudaMemcpy(p, v.data(), v.size() * sizeof(T), cudaMemcpyHostToDevice));
    return p;
}
struct Tables {
    const U *t, *offset, *anchors, *sub;
    const uint16_t *sym, *diff;
    const uint8_t *action, *dist;
};
// Routes are shared by the entire edge pattern, independently of corner
// and B colours. Low nibble is the first move. Length is the current pass.
struct Route {
    W code;
    __host__ __device__ U q() const { return code >> 48; }
    __host__ __device__ U move(U j) const { return (code >> (4 * j)) & 15; }
};
static_assert(sizeof(Route) == 8);
struct Row {
    U b, c;
};
static_assert(sizeof(Row) == 8);
template <class F>
void routes(const Probe &a, U q, U last, U left, U used, W word, F &emit, bool needLong) {
    if (needLong && left < 6)
        return;
    if (!left) {
        check(!(word >> (4 * used)) && q < Q);
        emit(Route{word | (W(q) << 48)});
        return;
    }
    U p = PAT + 58 * q, s = a.t[p + 25 + last];
    if (left == 1)
        s &= a.t[1];
    for (; s; s &= s - 1) {
        U m = __builtin_ctz(s), target = a.t[p + 42 + m] & 65535;
        check(target < Q);
        routes(a, target, m, left - 1, used + 1, word | (W(m) << (4 * used)), emit, needLong);
    }
    if (left >= 3)
        for (auto j : a.jumps[q]) {
            if (j.d > left)
                break;
            routes(a, j.dst, (j.code >> (4 * (j.d - 1))) & 15, left - j.d, used + j.d,
                   word | (W(j.code) << (4 * used)), emit, needLong);
        }
    if (needLong) {
        U code = a.t[extra::CODE + q], r = extra::longRow(code);
        for (U i = a.t[extra::OFF + r]; i < a.t[extra::OFF + r + 1]; ++i) {
            auto j = extra::liftedJump(a.t.data(), code, i);
            if (j.len > left)
                break;
            // The symmetry decoder renames whole bytes, including padding.
            // A renamed zero move need not be zero. Clear unused nibbles
            // before concatenating another move or adjoining the destination.
            j.word &= (W(1) << (4 * j.len)) - 1;
            routes(a, j.q, (j.word >> (4 * (j.len - 1))) & 15, left - j.len, used + j.len,
                   word | (j.word << (4 * used)), emit, false);
        }
    }
}
__device__ __forceinline__ bool finish(Tables a, Row x, Route route, U d, U fuel) {
    for (U j = 0; j < d; ++j) {
        U m = route.move(j), k = a.t[COR + x.c * 16 + m];
        U i = (k >> 16) & 31, l = (k >> 21) & 31, r = k >> 26;
        U y = x.b >> i, z = x.b >> l, w = x.b >> r;
        x.b ^= (((y ^ z) & 3) << i) ^ (((z ^ w) & 3) << l) ^ (((w ^ y) & 3) << r);
        x.c = k & 65535;
    }
    U p = PAT + 58 * route.q(), v = a.t[RANK + x.b], tag = a.t[p];
    for (U j = 1; j <= (tag & 255); ++j) {
        U u = a.t[p + j], g = u >> 8, e = u & 255;
        U c = a.sym[x.c * 24 + g], k = (tag >> 8) * M + a.t[SYM + g * M + v];
        U end = a.offset[k + 1];
        for (U i = a.offset[k]; i < end; ++i) {
            U s = a.anchors[i], cost = s >> 20, h = s & 0xfffff;
            if (cost > fuel)
                break;
            if (cost + 11 <= fuel)
                return true;
            U u = h % C, p = a.diff[360 * (u >> 5) + (c >> 5)];
            U r = p ^ a.action[(p & ~31u) + (u & 31)] ^ (c & 31);
            if (cost + a.dist[81 * r + a.sub[81 * e + h / C]] <= fuel)
                return true;
        }
    }
    return false;
}
template <int L>
__global__ void solve(Tables a, const Route *paths, U n, U d, U fuel, const Row *rows, U size,
                      U *sol) {
    U t = blockIdx.x * blockDim.x + threadIdx.x, i = t / L, lane = t % L;
    if (i >= size)
        return;
    Row x = rows[i];
    U answer = ~0u;
    for (U j = 0; j < n; j += L) {
        U k = j + lane;
        if (k < n && finish(a, x, paths[k], d, fuel))
            answer = k;
        if constexpr (L > 1) {
            constexpr U group = 0xffffffffu >> (32 - L);
            U mask = group << ((threadIdx.x & 31) / L * L);
            if (__any_sync(mask, answer != ~0u)) {
                for (U step = L / 2; step; step /= 2)
                    answer = min(answer, __shfl_xor_sync(mask, answer, step, L));
                break;
            }
        } else if (answer != ~0u)
            break;
    }
    if (!lane)
        sol[i] = answer;
}
// For small batches the one-warp-per-row launch would idle most of the
// device. Split a row into independent strided lists and keep the least hit.
__global__ void sparse(Tables a, const Route *paths, U n, U d, U fuel, const Row *rows, U *sol) {
    U i = blockIdx.y;
    Row x = rows[i];
    for (U j = blockDim.x * blockIdx.x + threadIdx.x; j < n; j += blockDim.x * gridDim.x) {
        if (finish(a, x, paths[j], d, fuel)) {
            atomicMin(sol + i, j);
            return;
        }
    }
}
struct Batch {
    U q;
    std::vector<Row> rows;
    std::vector<U> index;
};
constexpr U cap = 1u << 21;
} // namespace

#ifndef REPAIR_LIBRARY
int main(int argc, char **argv) {
    bool both = argc == 8 && std::string(argv[7]) == "--both";
    bool longer = both || (argc == 8 && std::string(argv[7]) == "--long");
    if (argc != 7 && !longer) {
        std::cerr << "usage: repair words.bin input.brf minDepth maxDepth output.brf "
                     "auditPerPattern [--long|--both]\n";
        return 2;
    }
    U lo = std::stoul(argv[3]), hi = std::stoul(argv[4]), audit = std::stoul(argv[6]);
    check(lo <= hi && hi <= 12 && (!longer || lo >= 6) && (!audit || hi <= 10));
    Probe cpu(argv[1], true);
    In f(argv[2]);
    U head[6];
    f.read(head, 6);
    U budget = head[4];
    check(head[0] == 0x31465242 && head[1] < 27 && head[2] < head[3] && head[3] <= M &&
          (budget == 21 || budget == 22));
    std::array<Batch, 81> groups;
    W n = 0;
    std::array<bool, Q> seen{};
    for (auto &b : groups) {
        b.q = f.word();
        U h = f.word();
        check(b.q < Q && !seen[b.q] && (cpu.t[PAT + 58 * b.q] >> 8) == head[1]);
        seen[b.q] = true;
        n += h;
        check(n <= head[5]);
        b.rows.resize(h);
        f.read(b.rows.data(), h);
        for (auto x : b.rows)
            check(x.c < C && x.b < (1u << 24) && cpu.t[RANK + x.b] >= head[2] &&
                  cpu.t[RANK + x.b] < head[3]);
    }
    f.end();
    check(n == head[5]);
    // One 64-bit result per input row in original BRF1 order. Upper 16
    // bits hold the destination, the next four hold depth, low nibbles are
    // moves. This option is only for the large early passes (at most 11).
    auto ordered = std::getenv("FTO_REPAIR_ORDERED");
    std::vector<W> codes;
    if (ordered) {
        check(hi <= 11);
        codes.resize(n, ~W(0));
        U i = 0;
        for (auto &b : groups) {
            b.index.resize(b.rows.size());
            std::iota(b.index.begin(), b.index.end(), i);
            i += b.index.size();
        }
        check(i == n);
    }
    FILE *trace = nullptr;
    if (auto path = std::getenv("FTO_REPAIR_TRACE")) {
        trace = fopen(path, "wx");
        check(trace != nullptr);
    }
    std::vector<U> sub;
    for (auto &row : cpu.sub)
        sub.insert(sub.end(), row, row + 81);
    Product product(cpu);
    std::vector<uint16_t> packedSym = cpu.sym;
    for (auto &x : packedSym)
        x = product.code[x];
    std::vector<U> packedAnchors = cpu.anchors;
    for (auto &s : packedAnchors) {
        U c = (s & 0xfffff) % C;
        s = s - c + product.code[c];
    }
    Tables a{load(cpu.t),     load(cpu.offset),   load(packedAnchors),  load(sub),
             load(packedSym), load(product.diff), load(product.action), load(product.dist)};
    if (longer) {
        extra::loadLong(cpu.t);
        std::cout << (both ? "including" : "only") << " paths containing a return of length 6 to "
                  << extra::limit << std::endl;
    }
    std::cout << "matched " << C * C << " relative corners" << std::endl;
    Row *rows = alloc<Row>(cap);
    U *sol = alloc<U>(cap);
    std::vector<U> result(cap);
    U maxPaths = 4096;
    Route *paths = alloc<Route>(maxPaths);
    std::cout << "ring " << head[1] << " keys [" << head[2] << "," << head[3] << ") budget "
              << budget << " input " << n << std::endl;
    for (U d = lo; d <= hi && n; ++d) {
        auto start = std::chrono::steady_clock::now();
        W checked = 0, after = 0, possible = 0, replayed = 0;
        for (auto &b : groups) {
            if (b.rows.empty())
                continue;
            std::vector<Route> host;
            auto process = [&] {
                U count = host.size();
                check(count == host.size());
                if (!count)
                    return;
                if (count > maxPaths) {
                    gpu(cudaFree(paths));
                    maxPaths = count * 2;
                    paths = alloc<Route>(maxPaths);
                }
                gpu(cudaMemcpy(paths, host.data(), 8ull * count, cudaMemcpyHostToDevice));
                possible += W(count) * b.rows.size();
                U write = 0;
                for (U first = 0; first < b.rows.size(); first += cap) {
                    U size = std::min(cap, U(b.rows.size()) - first);
                    gpu(cudaMemcpy(rows, b.rows.data() + first, 8ull * size,
                                   cudaMemcpyHostToDevice));
#define RUN(L)                                                                                     \
    solve<L><<<(size * L + 127) / 128, 128>>>(a, paths, count, d, budget - d, rows, size, sol)
                    if (size <= 2048 && count >= 8192) {
                        gpu(cudaMemset(sol, 255, 4ull * size));
                        dim3 blocks(std::min((count + 127) / 128, 4096 / size), size);
                        sparse<<<blocks, 128>>>(a, paths, count, d, budget - d, rows, sol);
                    } else if (count <= 4)
                        RUN(1);
                    else if (count <= 32)
                        RUN(4);
                    else
                        RUN(32);
#undef RUN
                    gpu(cudaGetLastError());
                    gpu(cudaMemcpy(result.data(), sol, 4ull * size, cudaMemcpyDeviceToHost));
                    for (U j = 0; j < size; ++j) {
                        Row x = b.rows[first + j];
                        U pick = result[j];
                        check(pick < count || pick == ~0u);
                        if (ordered) {
                            U i = b.index[first + j];
                            check(codes[i] == ~W(0));
                            if (pick < count)
                                codes[i] = host[pick].code | (W(d) << 44);
                            else
                                b.index[write] = i;
                        }
                        if (trace && pick < count)
                            check(fprintf(trace, "%u %u %u %u %llu\n", b.q, x.c, x.b, d,
                                          (unsigned long long)host[pick].code) > 0);
                        if (first + j < audit) {
                            W visits = 0;
                            State y{b.q, x.c, x.b};
                            if (!longer)
                                check(cpu.visit(y, 16, d, budget - d, visits) == (pick < count));
                            else if (pick == ~0u) {
                                for (auto r : host) {
                                    State z = y;
                                    for (U k = 0; k < d; ++k)
                                        z = cpu.step(z, r.move(k), r.q());
                                    check(!cpu.hit(z, budget - d, visits));
                                }
                            }
                            ++checked;
                        }
                        if (pick < count && (first + j < audit || n <= 100000)) {
                            W visits = 0;
                            State y{b.q, x.c, x.b};
                            auto r = host[pick];
                            for (U k = 0; k < d; ++k)
                                y = cpu.step(y, r.move(k), r.q());
                            check(cpu.hit(y, budget - d, visits));
                            ++replayed;
                        }
                        if (pick == ~0u)
                            b.rows[write++] = x;
                    }
                }
                b.rows.resize(write);
                host.clear();
            };
            // Depth eleven can have hundreds of millions of paths per
            // pattern. Stream them and stop once all rows have witnesses.
            struct Done {};
            auto emit = [&](Route r) {
                host.push_back(r);
                if (!audit && host.size() == (1u << 22)) {
                    process();
                    if (b.rows.empty())
                        throw Done{};
                }
            };
            try {
                // Union the two existing route sets before compacting the
                // survivors. Keep one ordered trace per original input.
                if (both)
                    routes(cpu, b.q, 16, d, 0, 0, emit, false);
                routes(cpu, b.q, 16, d, 0, 0, emit, longer);
            } catch (const Done &) {
            }
            process();
            after += b.rows.size();
        }
        double seconds =
            std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
        std::cout << "depth " << d << " covered " << n - after << " open " << after << " possible "
                  << possible << " cpu_checked " << checked << " hits_replayed " << replayed
                  << " seconds " << seconds << std::endl;
        check(after <= n);
        n = after;
    }
    if (trace)
        check(!fclose(trace));
    if (ordered) {
        FILE *dest = fopen(ordered, "wbx");
        check(dest && fwrite(codes.data(), 8, codes.size(), dest) == codes.size());
        check(!fclose(dest));
    }
    FILE *out = fopen(argv[5], "wbx");
    check(out);
    head[5] = n;
    check(fwrite(head, 4, 6, out) == 6);
    for (auto &b : groups) {
        U h[] = {b.q, U(b.rows.size())};
        check(fwrite(h, 4, 2, out) == 2 && fwrite(b.rows.data(), 8, h[1], out) == h[1]);
    }
    check(!fclose(out));
}
#endif
