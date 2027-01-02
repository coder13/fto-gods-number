// Restore the physical opposite centres for every unsuccessful normalized
// shift. Histogram the number of uncovered corners per fixed (q, XB).
// Run in data/upper with the same ORW1, ANC1 and REL1 inputs as repair.cu.
#define REPAIR_LIBRARY
#include "repair.cu"
#include "repair_front.cpp"

namespace {
// One block per key. Adjacent threads handle adjacent corner coordinates.
// Each thread intersects 81 edge tests, then applies the same inverse
// normalization to every remaining bit (the corner does not depend on e).
__global__ void centreCounts(const U *keys, const U *offset, const U *anchors,
                             const uint16_t *rel, const uint4 *masks, const U *bMap,
                             const U *rank, const uint8_t *pull, U budget, U *hist, U *totals) {
    U key = keys[blockIdx.x], b = bMap[key % M], t = threadIdx.x;
    U begin = offset[key], n = offset[key + 1] - begin;
    __shared__ uint2 steps[96];
    if (t < n) {
        U s = anchors[begin + t], h = s & 0xfffffu;
        steps[t] = make_uint2((h % C) * C, (budget - (s >> 20) - 5) * H + (h / C) * C);
    }
    __syncthreads();
    U total = 0;
    for (U c = t; c < C; c += blockDim.x) {
        uint4 live = make_uint4(~0u, ~0u, (1u << 17) - 1, 0);
        for (U j = 0; j < n; ++j) {
            uint2 z = steps[j];
            uint4 a = masks[z.y + rel[z.x + c]];
            live.x &= a.x;
            live.y &= a.y;
            live.z &= a.z;
            if (!(live.x | live.y | live.z))
                break;
        }
        if (!(live.x | live.y | live.z))
            continue;
        U x = 0;
#pragma unroll
        for (U i = 0; i < 12; ++i)
            x |= ((b >> (2 * pull[c * 12 + i])) & 3) << (2 * i);
        U v = rank[x];
        total += __popc(live.x) + __popc(live.y) + __popc(live.z);
#pragma unroll
        for (U i = 0; i < 3; ++i) {
            U bits = !i ? live.x : (i == 1 ? live.y : live.z);
            for (; bits; bits &= bits - 1) {
                U e = 32 * i + __ffs(bits) - 1;
                atomicAdd(hist + e * M + v, 1u);
            }
        }
    }
    for (U gap = 16; gap; gap /= 2)
        total += __shfl_down_sync(0xffffffffu, total, gap);
    if (!(t & 31))
        atomicAdd(totals + key % M, total);
}

// For a physical centre assignment and edge offset, count uncovered
// corners directly, without the mask intersections or a GPU scatter.
U reverseCount(const Probe &a, const std::vector<uint8_t> &pull,
               U shape, U e, U v, U budget) {
    U misses = 0;
    for (U c = 0; c < C; ++c) {
        U x = 0;
        for (U i = 0; i < 12; ++i)
            x |= ((a.bMap[v] >> (2 * i)) & 3) << (2 * pull[c * 12 + i]);
        U k = shape * M + a.t[RANK + x];
        check(a.bMap[k % M] == x);
        bool hit = false;
        for (U j = a.offset[k]; j < a.offset[k + 1]; ++j) {
            U s = a.anchors[j], h = s & 0xfffff;
            if ((s >> 20) + a.dist[81 * a.rel[(h % C) * C + c] + a.sub[e][h / C]] <= budget) {
                hit = true;
                break;
            }
        }
        misses += !hit;
    }
    return misses;
}
} // namespace

#ifndef CENTRE_TAIL_LIBRARY
int main(int argc, char **argv) {
    check(argc == 5);
    U budget = std::stoul(argv[4]);
    check(budget == 22 || budget == 21);
    auto start = std::chrono::steady_clock::now();
    Probe a(argv[1], false);
    In f(argv[2]), map(argv[3]);
    std::vector<Counts> expected(N);
    f.read(expected.data(), N);
    f.end();
    std::vector<uint8_t> pull(C * 12);
    map.read(pull.data(), pull.size());
    map.end();
    for (U c = 0; c < C; ++c) {
        U seen = 0;
        for (U i = 0; i < 12; ++i) {
            U x = pull[c * 12 + i];
            check(x < 12);
            seen |= 1u << x;
        }
        check(seen == 4095);
    }
    Masks masks(a);
    static_assert(sizeof(Bits) == sizeof(uint4));
    auto mask = alloc<uint4>(6 * H);
    gpu(cudaMemcpy(mask, masks.masks.data(), 6 * H * sizeof(Bits), cudaMemcpyHostToDevice));
    auto relative = load(a.rel);
    auto centres = load(pull);
    auto offset = load(a.offset), anchors = load(a.anchors), bMap = load(a.bMap);
    auto rank = load(std::vector<U>(a.t.begin() + RANK, a.t.begin() + SYM));
    auto rows = alloc<U>(M), sums = alloc<U>(M), hist = alloc<U>(81 * M);
    std::vector<U> counts(81 * M), totals(M);
    std::mt19937 gen(312212);
    W mass = 0, weight = 0;
    for (U shape = 1; shape < 27; ++shape) {
        bool isShort = shape <= 8 || shape == 10 || shape == 11 || shape == 19;
        if (isShort != (budget == 21))
            continue;
        U w = a.t[3 + 24 * 16 + 82 * shape];
        weight += w;
        std::vector<U> keys;
        for (U v = 0; v < M; ++v) {
            U k = shape * M + v;
            if (!expected[k].n)
                continue;
            for (U j = a.offset[k]; j < a.offset[k + 1]; ++j) {
                U cost = a.anchors[j] >> 20;
                check(cost + 5 <= budget && cost + 10 >= budget);
            }
            keys.push_back(k);
        }
        check(!keys.empty());
        gpu(cudaMemcpy(rows, keys.data(), keys.size() * sizeof(U), cudaMemcpyHostToDevice));
        gpu(cudaMemset(sums, 0, M * sizeof(U)));
        gpu(cudaMemset(hist, 0, 81 * M * sizeof(U)));
        for (U lo = 0; lo < keys.size(); lo += 4096) {
            U n = std::min(4096u, U(keys.size()) - lo);
            centreCounts<<<n, 128>>>(rows + lo, offset, anchors, relative, mask, bMap, rank,
                                     centres, budget, hist, sums);
            gpu(cudaGetLastError());
        }
        gpu(cudaMemcpy(totals.data(), sums, M * sizeof(U), cudaMemcpyDeviceToHost));
        gpu(cudaMemcpy(counts.data(), hist, 81 * M * sizeof(U), cudaMemcpyDeviceToHost));
        W direct = 0, n = 0;
        for (U v = 0; v < M; ++v) {
            check(totals[v] == expected[shape * M + v].n);
            direct += totals[v];
        }
        std::vector<U> freq(C + 1);
        for (U x : counts) {
            check(x <= C);
            n += x;
            ++freq[x];
        }
        check(n == direct);
        mass += n * w;
        for (U i = 0; i < 32; ++i) {
            U v = gen() % M, e = gen() % 81;
            check(reverseCount(a, pull, shape, e, v, budget) == counts[e * M + v]);
        }
        std::cout << "multiplicity " << shape;
        for (U h = 0; h <= C; ++h)
            if (freq[h])
                std::cout << " " << h << "=" << freq[h];
        std::cout << std::endl;
        std::cout << "shape " << shape << " weight " << w << " positive " << keys.size()
                  << " open " << n << " audited 32 elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count()
                  << std::endl;
    }
    check((budget == 21 && weight == 216 && mass == 2660541035864ULL) ||
          (budget == 22 && weight == 243));
    std::cout << "budget " << budget << " weight " << weight << " weighted " << mass << std::endl;
}
#endif
