// Dense version of centre_tail.cu for 9+20 or 10+19. Also compute 21 on
// every key. For each 128-corner tile, write one bit set per physical
// colouring and corner, transpose in warp registers and count edge bits.
#define CENTRE_TAIL_LIBRARY
#include "centre_tail.cu"

namespace {
struct alignas(32) PairMask {
    uint4 a, b;
};
constexpr U Width = 128;
static_assert(C % Width == 0);
#ifndef FINISH_BUDGET
#define FINISH_BUDGET 20
#endif
constexpr U budget = FINISH_BUDGET, low = budget-16, gap = 21-budget;
static_assert(budget == 19 || budget == 20);

__global__ void tileMasks(U shape, U start, const U *offset, const U *anchors,
                          const uint16_t *rel, const PairMask *masks, const U *bMap,
                          const U *rank, const uint8_t *pull, uint4 *tile, uint2 *totals) {
    U v = blockIdx.x, k = shape * M + v, t = threadIdx.x, c = start + t;
    U begin = offset[k], n = offset[k+1] - begin;
    __shared__ uint2 steps[96];
    if (t < n) {
        U s = anchors[begin+t], h = s & 0xfffffu;
        U depth = min(11u, budget - (s >> 20));
        steps[t] = make_uint2((h % C)*C, (depth-low)*H + (h/C)*C);
    }
    __syncthreads();
    uint4 x = make_uint4(~0u, ~0u, (1u << 17) - 1, 0), y = x;
    for (U i = 0; i < n; ++i) {
        uint2 z = steps[i];
        auto m = masks[z.y + rel[z.x + c]];
        x.x &= m.a.x;
        x.y &= m.a.y;
        x.z &= m.a.z;
        y.x &= m.b.x;
        y.y &= m.b.y;
        y.z &= m.b.z;
        if (!(x.x | x.y | x.z))
            break;
    }
    U b = bMap[v], code = 0;
#pragma unroll
    for (U i = 0; i < 12; ++i)
        code |= ((b >> (2 * pull[12*c+i])) & 3) << (2*i);
    // At fixed c, pull is a permutation. Consequently the rows of the
    // tile have exactly one writer, including when the bit set is empty.
    tile[rank[code]*Width+t] = x;
    U u = __popc(x.x)+__popc(x.y)+__popc(x.z);
    U w = __popc(y.x)+__popc(y.y)+__popc(y.z);
    for (U gap = 16; gap; gap /= 2) {
        u += __shfl_down_sync(~0u, u, gap);
        w += __shfl_down_sync(~0u, w, gap);
    }
    if (!(t & 31)) {
        atomicAdd(&totals[v].x,u);
        atomicAdd(&totals[v].y,w);
    }
}

// Swap bit i of the lane index with bit i of the bit index.
__device__ __forceinline__ U transpose(U x, U lane) {
#pragma unroll
    for (U d = 1; d < 32; d *= 2) {
        U mask = 0xffffffffu / ((1u << d) + 1u);
        U other = __shfl_xor_sync(~0u, x, d);
        x = lane & d ? (x & ~mask) | ((other >> d) & mask)
                     : (x & mask) | ((other & mask) << d);
    }
    return x;
}

__global__ void tileSum(const uint4 *tile, U *counts) {
    U id = blockIdx.x*blockDim.x + threadIdx.x;
    U v = id >> 5, lane = id & 31;
    if (v >= M) return;
    U a = 0, b = 0, c = 0;
#pragma unroll
    for (U i = 0; i < Width; i += 32) {
        uint4 x = tile[Width*v + i + lane];
        a += __popc(transpose(x.x, lane));
        b += __popc(transpose(x.y, lane));
        c += __popc(transpose(x.z, lane));
    }
    counts[v*81 + lane] += a;
    counts[v*81 + 32 + lane] += b;
    if (lane < 17)
        counts[v*81 + 64 + lane] += c;
}
} // namespace

int main(int argc, char **argv) {
    check(argc == 4 || argc == 5);
    U single = argc == 5 ? std::stoul(argv[4]) : 0;
    auto start = std::chrono::steady_clock::now();
    Probe a(argv[1], false);
    In scores(argv[2]), map(argv[3]);
    std::vector<Counts> reference(N);
    scores.read(reference.data(), N);
    scores.end();
    std::vector<uint8_t> pull(C*12);
    map.read(pull.data(), pull.size());
    map.end();
    for (U c = 0; c < C; ++c) {
        U used = 0;
        for (U j = 0; j < 12; ++j) {
            U x = pull[12*c+j];
            check(x < 12);
            used |= 1u << x;
        }
        check(used == 4095);
    }
    std::vector<PairMask> table((12-low)*H);
#pragma omp parallel for
    for (U i = 0; i < H; ++i) {
        U b = i/C, c = i%C;
        Bits layers[12]{}, alive = (Bits(1) << 81) - 1;
        for (U e = 0; e < 81; ++e)
            layers[a.dist[c*81 + a.sub[e][b]]] |= Bits(1) << e;
        for (U j = 0; j <= 11; ++j) {
            alive &= ~layers[j];
            uint4 x = make_uint4(U(alive), U(alive>>32), U(alive>>64), 0);
            if (j >= low) table[(j-low)*H+i].a = x;
            if (j >= low+gap) table[(j-low-gap)*H+i].b = x;
        }
        check(!alive);
    }
    auto masks = load(table);
    auto relative = load(a.rel);
    auto centres = load(pull);
    auto offset = load(a.offset), anchors = load(a.anchors), bMap = load(a.bMap);
    auto rank = load(std::vector<U>(a.t.begin()+RANK,a.t.begin()+SYM));
    auto tile = alloc<uint4>(M * Width);
    auto totals = alloc<uint2>(M);
    auto rows = alloc<U>(M*81);
    std::vector<uint2> perKey(M);
    std::vector<U> counts(81*M);
    W mass = 0, prior = 0, weight = 0;
    std::mt19937 gen(290900+budget);
    for (U shape : {1,2,3,4,5,6,7,8,10,11,19}) {
        if (single && single != shape) continue;
        U w = a.t[3+24*16+82*shape];
        gpu(cudaMemset(totals,0,M*sizeof(uint2)));
        gpu(cudaMemset(rows,0,M*81*sizeof(U)));
        for (U c = 0; c < C; c += Width) {
            tileMasks<<<M, Width>>>(shape,c,offset,anchors,relative,masks,bMap,rank,centres,tile,totals);
            gpu(cudaGetLastError());
            tileSum<<<(M+3)/4,128>>>(tile,rows);
            gpu(cudaGetLastError());
        }
        gpu(cudaMemcpy(perKey.data(),totals,M*sizeof(uint2),cudaMemcpyDeviceToHost));
        gpu(cudaMemcpy(counts.data(),rows,M*81*sizeof(U),cudaMemcpyDeviceToHost));
        W n = 0, old = 0, seen = 0;
        for (U v = 0; v < M; ++v) {
            auto p = perKey[v];
            check(p.x <= H && p.x >= p.y && p.y == reference[shape*M+v].n);
            n += p.x;
            old += p.y;
        }
        std::vector<U> freq(C+1);
        for (U x : counts) {
            check(x <= C);
            ++freq[x];
            seen += x;
        }
        check(seen == n);
        for (U i = 0; i < 64; ++i) {
            U v = gen() % M, e = gen() % 81;
            check(reverseCount(a,pull,shape,e,v,budget) == counts[v*81+e]);
        }
        std::cout << "multiplicity " << shape;
        for (U j = 0; j <= C; ++j)
            if (freq[j]) std::cout << " " << j << "=" << freq[j];
        std::cout << std::endl;
        std::cout << "shape " << shape << " weight " << w << " prior " << old
                  << " open " << n << " audited 64 elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
                  << std::endl;
        weight += w;
        mass += w*n;
        prior += w*old;
    }
    check(single ? weight > 0 : weight == 216 && prior == 2660541035864ULL);
    std::cout << "budget " << budget << " weight " << weight << " weighted " << mass << std::endl;
}
