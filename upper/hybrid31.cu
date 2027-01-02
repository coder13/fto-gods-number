// Test the intersection of the two certified failure supersets on the
// same (B centres, inverse corner) labels. See THIRTY_ONE.md.
// nvcc -std=c++17 -O3 -arch=sm_90 upper/hybrid31.cu -o hybrid31
#define main original_sieve_main
#include "uniform_gpu.cu"
#undef main
#include <map>

struct Row31 {
    U ns, na;
    Shuffle s[32], a[32];
};

__device__ U remaining31(const U *masks, const U *ranks, uint3 y,
                         const Shuffle *ops, U n, U lane) {
    // The last two words are padding. One lane per gather and one
    // lane per mask word, reusing the 32-lane warp in both roles.
    U rank = lane < n ? transform(y, ops[lane], ranks) : 0;
    U bits = lane < 30 ? ~0u : 0;
    for (U j = 0; j < n; ++j) {
        U r = __shfl_sync(0xffffffff, rank, j);
        if (bits)
            bits &= masks[L*r+lane];
        if (!__any_sync(0xffffffff,bits))
            break;
    }
    return bits;
}

__global__ void paired31(const U *s, const U *a, const U *ranks, const uint3 *colours,
                         const Row31 *rows, U *counts, const U *offsets, U *survivors) {
    U i = (blockIdx.x * blockDim.x + threadIdx.x) / 32;
    if (i >= M)
        return;
    U k = blockIdx.y, lane = threadIdx.x % 32;
    const Row31 &row = rows[k];
    U x = remaining31(s, ranks, colours[i], row.s, row.ns, lane);
    U y = remaining31(a, ranks, colours[i], row.a, row.na, lane);
    U both = x & y;
    U local[3] = {U(__popc(x)), U(__popc(y)), U(__popc(both))};
    for (U j = 0; j < 3; ++j) {
        U v = local[j];
        for (U d = 16; d; d >>= 1)
            v += __shfl_down_sync(0xffffffff, v, d);
        if (lane == 0 && v)
            atomicAdd(counts + 3*k + j, v);
    }
    if (survivors && both) {
        U dst = offsets[k] + atomicAdd(counts + 3*gridDim.y + k, __popc(both));
        while (both) {
            if (dst < offsets[k+1])
                survivors[dst] = (32*lane + __ffs(both)-1)*M + i;
            ++dst;
            both &= both - 1;
        }
    }
}

static Shuffle op(const Perm &h) {
    return {selectors(h,0),selectors(h,4),selectors(h,8)};
}
static Perm compose31(const Perm &a, const Perm &b) {
    Perm x{};
    for (U i = 0; i < 12; ++i) x[i] = a[b[i]];
    return x;
}

int main(int argc, char **argv) {
    CHECK(argc == 3);
    auto open = [](const char *p) { auto f = std::fopen(p,"rb"); CHECK(f); return f; };
    Instance sh(open("short.plans"),false), all(open("all.plans"),false);
    CHECK(sh.failures == 78975 && all.failures == 170783);
    CHECK(sh.rank.colours == all.rank.colours);
    std::map<U,Plan> bySlot;
    std::map<U,int> ref;
    auto shortFile = open("short.fast");
    auto allFile = open("all.fast");
    for (auto &p : sh.plans) {
        U slot,n;
        int c;
        CHECK(std::fscanf(shortFile,"%u %u %d",&slot,&n,&c)==3);
        CHECK(slot == p.slot && n == p.n && n <= 20 && bySlot.emplace(slot,p).second);
        ref[slot] = c;
    }
    std::vector<Row31> rows;
    std::vector<int> fast;
    for (auto &p : all.plans) {
        U slot,n;
        int c;
        CHECK(std::fscanf(allFile,"%u %u %d",&slot,&n,&c)==3);
        CHECK(slot == p.slot && p.n == n && n && c >= 0);
        fast.push_back(c);
        auto &q = bySlot.at(p.slot);
        Row31 r{};
        r.na = p.n;
        r.ns = q.n;
        for (U j = 0; j < p.n; ++j) r.a[j] = op(p.h[j]);
        if (q.n) {
            // Stored first = D0^-1. Use y = X D_all,0 for both families.
            // y D_all,0^-1 D_short,0 H_short,j = X D_short,j.
            Perm ds{};
            for (U i = 0; i < 12; ++i) ds[q.first[i]] = i;
            auto change = compose31(p.first,ds);
            for (U j = 0; j < q.n; ++j)
                r.s[j] = op(compose31(change,q.h[j]));
        }
        rows.push_back(r);
    }
    int extra;
    CHECK(std::fscanf(shortFile,"%d",&extra)==EOF && std::fscanf(allFile,"%d",&extra)==EOF);
    std::fclose(shortFile);
    std::fclose(allFile);
    auto expand = [](U b) {
        return (b & 3) | ((b & 12)<<6) | ((b & 48)<<12) | ((b & 192)<<18);
    };
    std::vector<uint3> y;
    for (U z : all.rank.colours)
        y.push_back({expand(z),expand(z>>8),expand(z>>16)});
    std::vector<U> rank(all.rank.base,all.rank.base+R);
    rank.insert(rank.end(),all.rank.offset,all.rank.offset+R);
    auto s = upload(sh.masks.data(),sh.masks.size());
    auto a = upload(all.masks.data(),all.masks.size());
    auto ranks = upload(rank.data(),rank.size());
    auto cols = upload(y.data(),y.size());
    auto run = [&](const std::vector<Row31> &jobs, U *offs, U *dst) {
        auto js = upload(jobs.data(),jobs.size());
        std::vector<U> result(jobs.size()*4);
        auto counts = upload(result.data(),result.size());
        paired31<<<dim3((M+3)/4,jobs.size()),128>>>(s,a,ranks,cols,js,counts,offs,dst);
        CUDA(cudaGetLastError());
        CUDA(cudaMemcpy(result.data(),counts,result.size()*4,cudaMemcpyDeviceToHost));
        CUDA(cudaFree(counts));
        CUDA(cudaFree(js));
        return result;
    };
    auto counts = run(rows,nullptr,nullptr);
    U limit = std::stoul(argv[1]);
    std::vector<U> ids,offsets{0};
    std::vector<Row31> subset;
    for (U k = 0; k < rows.size(); ++k) {
        auto &p = all.plans[k];
        U x = counts[3*k], v = counts[3*k+1], b = counts[3*k+2];
        int c = ref.at(p.slot);
        CHECK((c == -1 && !rows[k].ns && x == M*K) || (c >= 0 && U(c) == x));
        CHECK(v == U(fast[k]) && b <= std::min(x,v));
        std::printf("%u %d %u %u\n",p.slot,c,v,b);
        // Only new conjunctions beyond both individual capture limits.
        if (std::min(x,v)>limit && b && b<=limit) {
            CHECK(uint64_t(offsets.back())+b<=64000000);
            ids.push_back(k);
            offsets.push_back(offsets.back()+b);
            subset.push_back(rows[k]);
        }
    }
    FILE *f = std::fopen(argv[2],"wb");
    CHECK(f);
    U header[] = {0x31525053,U(ids.size()),all.failures};
    CHECK(std::fwrite(header,4,3,f)==3);
    if (!ids.empty()) {
        std::vector<U> values(offsets.back());
        auto dst = upload(values.data(),values.size());
        auto offs = upload(offsets.data(),offsets.size());
        auto check = run(subset,offs,dst);
        CUDA(cudaGetLastError());
        CUDA(cudaMemcpy(values.data(),dst,4*values.size(),cudaMemcpyDeviceToHost));
        for (U j = 0; j < ids.size(); ++j) {
            U k=ids[j];
            auto p = all.plans[k];
            p.pending = counts[3*k+2];
            CHECK(check[3*j+2] == p.pending && check[3*ids.size()+j] == p.pending);
            write_pairs(f,p,values.begin()+offsets[j],values.begin()+offsets[j+1]);
        }
        CUDA(cudaFree(dst));
        CUDA(cudaFree(offs));
    }
    CHECK(std::fclose(f)==0);
    std::fprintf(stderr,"matched both marginal counts for %zu slots, extra captures %zu pairs %u\n",
                 rows.size(),ids.size(),offsets.back());
}
