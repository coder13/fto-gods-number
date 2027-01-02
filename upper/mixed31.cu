// Mixed 9+22 / 10+21 intersections. Build with nvcc -std=c++17 -O3.
// A resident shape is only a fast path. If a normalization has no resident
// record, try it against the original scores before returning a miss.
#include "mixed31.cpp"
#include <cuda_runtime.h>
#include "repair_product.hpp"

namespace {
using f31::Entry;
void gpu(cudaError_t x) {
    if (x != cudaSuccess)
        throw std::runtime_error(cudaGetErrorString(x));
}
struct Device {
    std::vector<void *> owned;
    W bytes = 0;
    template <class T> T *reserve(size_t n) {
        T *p;
        gpu(cudaMalloc(&p, n * sizeof(T)));
        owned.push_back(p);
        bytes += n * sizeof(T);
        return p;
    }
    template <class T> T *upload(const T *data, size_t n) {
        T *p = reserve<T>(n);
        gpu(cudaMemcpy(p, data, n * sizeof(T), cudaMemcpyHostToDevice));
        return p;
    }
    template <class T> T *load(const std::vector<T> &data) {
        return upload(data.data(), data.size());
    }
    ~Device() {
        for (auto p : owned)
            cudaFree(p);
    }
};
struct Stripe {
    const Entry *index;
    const U *pool;
};
struct Cache {
    Stripe bank[2][27]{};
    // Keep raw corners for the membership index and the compressed product
    // coordinates for the score path. They are not interchangeable.
    const U *t, *offset, *scores, *sub;
    const uint16_t *sym, *code, *diff;
    const uint8_t *action, *dist;
    __device__ bool direct(U key, U c, U e, U fuel) const {
        U v = code[c];
        for (U i = offset[key], end = offset[key + 1]; i < end; i++) {
            U z = scores[i], cost = z >> 20, h = z & 0xfffff;
            if (cost > fuel)
                break;
            U u = h % C, f = diff[360 * (u >> 5) + (v >> 5)];
            U y = f ^ action[(f & ~31u) + (u & 31)] ^ (v & 31);
            if (cost + dist[81 * y + sub[81 * e + h / C]] <= fuel)
                return true;
        }
        return false;
    }
    template <U stride> __device__ bool hit(State x, U j, U &served) const {
        U p = PAT + 58 * x.q, tag = t[p], s = tag >> 8, v = t[RANK + x.b], untried = 0;
        auto panel = bank[j][s];
        // Try the stored representative first, then all uncertified ways.
        for (U k = 1; k <= (tag & 255); k++) {
            U z = t[p + k], g = z >> 8;
            if constexpr (stride != 0) {
                if (panel.index) {
                    U w = t[SYM + M * g + v];
                    Entry row = panel.index[w];
                    if (row.n != f31::absent) {
                        served = 1;
                        if (!f31::missed<stride>(panel.pool, row,
                                                 81 * sym[x.c * 24 + g] + (z & 255)))
                            return true;
                        continue;
                    }
                }
            }
            untried |= 1u << (k - 1);
        }
        while (untried) {
            U k = __ffs(untried);
            untried &= untried - 1;
            U z = t[p + k], g = z >> 8;
            if (direct(s * M + t[SYM + M * g + v], sym[x.c * 24 + g], z & 255, 22 - j))
                return true;
        }
        return false;
    }
};
template <U stride, bool first>
__global__ void join(Cache cache, const Moves31 *moves, const Base31 *row, U n, uint8_t *out) {
    U b = blockIdx.x;
    if (b >= n)
        return;
    for (U i = threadIdx.x; i < fixedC; i += blockDim.x) {
        U flags = 0;
        for (U j = 0; j < 4; j++) {
            Route31 r = row[b].route[j];
            if (r.q == 65535)
                continue;
            U served = 0;
            bool ok = cache.hit<stride>(moves->point(r, j, i), j / 2, served);
            flags |= (U(ok) | (served << 4)) << j;
            if constexpr (first)
                if (ok)
                    break;
        }
        out[W(b) * fixedC + i] = flags;
    }
}
// One block owns a base. Scan in landing order and compact only its first
// misses in shared memory. The inverse corner word maps these to distinct
// source lanes, so no two threads can write the same answer.
template <U stride>
__global__ void compact(Cache cache, const Moves31 *moves, const Base31 *rows, uint8_t *out) {
    __shared__ uint16_t live[fixedC];
    __shared__ uint8_t answer[fixedC], served[fixedC];
    __shared__ U n;
    const auto &row = rows[blockIdx.x];
    U j = 0;
    while (j < 4 && row.route[j].q == 65535)
        ++j;
    Route31 r = row.route[j]; // Input31 checked at least one route per base.
    if (!threadIdx.x)
        n = 0;
    __syncthreads();
    for (U z = threadIdx.x; z < fixedC; z += blockDim.x) {
        U hit = 0;
        if (!cache.hit<stride>(moves->landing(r,z), j/2, hit))
            live[atomicAdd(&n,1u)] = z;
        answer[z] = 1u << j;
        served[z] = hit << j;
    }
    __syncthreads();
    for (U a = threadIdx.x; a < n; a += blockDim.x) {
        U i = live[a];
        for (U k = 9 + j/2; k > 0; --k)
            i = moves->step[i][((r.word >> (4 * (k-1))) & 15) ^ 1u];
        // SWAP_AB exchanges the two classes by a rotation of order four.
        // Its inverse on the fixed-corner coordinate is its third power.
        if (j & 1)
            i = moves->swap[moves->swap[moves->swap[i]]];
        U result = 0;
        for (U k = j+1; k < 4; ++k) {
            Route31 v = row.route[k];
            if (v.q == 65535)
                continue;
            U hit = 0;
            bool ok = cache.hit<stride>(moves->point(v,k,i), k/2, hit);
            // The high nibble is a diagnostic total, indexed by landing.
            served[live[a]] |= hit << k;
            if (ok) {
                result = 1u << k;
                break;
            }
        }
        answer[i] = result;
    }
    __syncthreads();
    for (U i = threadIdx.x; i < fixedC; i += blockDim.x)
        out[W(blockIdx.x) * fixedC + i] = answer[i] | (served[i] << 4);
}
W loadStripe(Cache &a, Device &d, const std::filesystem::path &path, U stride, U b, U s) {
    In f(path.c_str());
    W head[7];
    f.read(head, 7);
    check(head[0] == 0x31464f54460001ull && head[1] == b && head[2] == s && head[3] == stride &&
          head[4] <= M && head[5] % 16 == 0 && head[6] == 0);
    std::vector<Entry> index(M);
    f.read(index.data(), M);
    W bytes = 0, records = 0;
    for (auto r : index) {
        if (r.n == f31::absent)
            continue;
        check(r.offset == bytes && r.ell == f31::layout(r.n, stride, bytes).ell);
        bytes += f31::bytes(r.n, r.ell, stride);
        ++records;
    }
    check(bytes == head[5] && records == head[4]);
    U *pool = d.reserve<U>(bytes / 4 + 2);
    // Stage from NVMe with bounded host memory even on the largest panel.
    const size_t chunk = 1u << 24;
    std::vector<U> buffer(std::min<size_t>(bytes / 4, chunk));
    for (W off = 0; off < bytes / 4; off += chunk) {
        W n = std::min<W>(chunk, bytes / 4 - off);
        f.read(buffer.data(), n);
        gpu(cudaMemcpy(pool + off, buffer.data(), 4 * n, cudaMemcpyHostToDevice));
    }
    f.end();
    a.bank[22 - b][s] = {d.load(index), pool};
    return bytes;
}
template <U stride, bool first, bool sparse = false>
std::vector<uint8_t> measure(const Input31 &in, Cache cache, const Moves31 *moves,
                             const Base31 *base, uint8_t *out, U trials, bool full = false) {
    std::vector<uint8_t> result(in.base.size() * fixedC);
    auto launch = [&]() {
        if constexpr (sparse)
            compact<stride><<<in.base.size(), 192>>>(cache, moves, base, out);
        else
            join<stride,first><<<in.base.size(), 192>>>(cache, moves, base, in.base.size(), out);
        gpu(cudaGetLastError());
    };
    launch();
    gpu(cudaDeviceSynchronize());
    auto start = Time::now();
    for (U i = 0; i < trials; i++)
        launch();
    gpu(cudaDeviceSynchronize());
    auto seconds = std::chrono::duration<double>(Time::now() - start).count();
    gpu(cudaMemcpy(result.data(), out, result.size(), cudaMemcpyDeviceToHost));
    W served = 0;
    for (auto &x : result) {
        served += __builtin_popcount(x >> 4);
        x &= 15;
    }
    if (full && !first) {
        W expected = 0;
        for (const auto &row : in.base)
            for (auto r : row.route)
                expected += r.q != 65535 ? fixedC : 0;
        check(served == expected);
    }
    std::cout << (sparse ? "sparse " : first ? "first " : "") << "stride " << stride
              << " cache queries " << served << " trials " << trials
              << " seconds " << seconds << " cornersPerSecond "
              << trials * double(result.size()) / seconds << std::endl;
    return result;
}
template <U stride>
void compare(const Input31 &in, const Cache &cache, const Moves31 *moves, const Base31 *rows,
             uint8_t *out, U trials, bool full, const std::vector<uint8_t> &gold) {
    check((measure<stride,false>(in, cache, moves, rows, out, trials, full) == gold));
    auto first = measure<stride,true>(in, cache, moves, rows, out, trials);
    for (size_t i = 0; i < first.size(); ++i)
        check(first[i] == (gold[i] & -gold[i]));
    check((measure<stride,true,true>(in, cache, moves, rows, out, trials) == first));
}
} // namespace
int main(int argc, char **argv) {
    if (argc != 8) {
        std::cerr << "mixed31_cuda words.bin input.m31 gold.bits directory stride trials "
                     "full|nine|partial|scores\n";
        return 2;
    }
    namespace fs = std::filesystem;
    U stride = std::stoul(argv[5]), trials = std::stoul(argv[6]);
    std::string mode = argv[7];
    check((mode == "full" || mode == "nine" || mode == "partial" || mode == "scores") && trials > 0);
    check(stride == 8 || stride == 16 || stride == 32 || stride == 64);
    Probe a(argv[1], false);
    Input31 in(argv[2], a);
    const Inverse31 inv(in.moves);
    for (U i = 0; i < fixedC; ++i) {
        auto &p = in.moves.swap;
        check(inv.swap[i] == p[p[p[i]]]);
        for (U m = 0; m < 16; ++m)
            check(inv.step[i][m] == in.moves.step[i][m ^ 1u]);
    }
    std::vector<uint8_t> gold(in.base.size() * fixedC);
    In f(argv[3]);
    f.read(gold.data(), gold.size());
    f.end();
    Product product(a);
    std::vector<U> diff;
    for (auto &v : a.sub)
        diff.insert(diff.end(), v, v + 81);
    for (U &z : a.anchors) {
        U c = (z & 0xfffff) % C;
        z = z - c + product.code[c];
    }
    Device d;
    cudaDeviceProp prop{};
    gpu(cudaGetDeviceProperties(&prop, 0));
    std::cout << "device " << prop.name << " sm " << prop.major << prop.minor << std::endl;
    Cache cache{};
    cache.t = d.load(a.t);
    cache.scores = d.load(a.anchors);
    cache.offset = d.load(a.offset);
    cache.sub = d.load(diff);
    cache.sym = d.load(a.sym);
    cache.code = d.load(product.code);
    cache.diff = d.load(product.diff);
    cache.action = d.load(product.action);
    cache.dist = d.load(product.dist);
    auto moves = d.upload(&in.moves, 1);
    auto rows = d.load(in.base);
    auto out = d.reserve<uint8_t>(gold.size());
    compare<0>(in, cache, moves, rows, out, trials, false, gold);
    if (mode != "scores") {
        auto start = Time::now();
        W bytes = 0;
        U count = 0;
        for (U b : {22u, 21u}) {
            if (b == 21 && mode == "nine")
                continue;
            for (U s = 0; s < 27; s++) {
                if (b == 21 && s > 8 && s != 10 && s != 11 && s != 19)
                    continue;
                auto filename = std::to_string(b) + "-" + std::to_string(s) + "-g" +
                                std::to_string(stride) + ".f31";
                auto path = fs::path(argv[4]) / filename;
                if (mode == "partial" && !fs::exists(path))
                    continue;
                bytes += loadStripe(cache, d, path, stride, b, s);
                ++count;
            }
        }
        check(count && (mode == "partial" || count == (mode == "nine" ? 27 : 39)));
        std::cout << "loaded " << count << " shapes payload " << bytes << " bytes seconds "
                  << std::chrono::duration<double>(Time::now() - start).count() << std::endl;
#define MEASURE(G)                                                                                 \
    if (stride == G)                                                                               \
        compare<G>(in, cache, moves, rows, out, trials, mode == "full", gold)
        MEASURE(8);
        MEASURE(16);
        MEASURE(32);
        MEASURE(64);
#undef MEASURE
    }
    std::cout << "allocated " << d.bytes << " corners " << gold.size() << " mismatches 0"
              << std::endl;
}
