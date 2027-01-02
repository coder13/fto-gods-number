// CPU-only replay of the final survivor count. Uses no CUDA headers or runtime.
// c++ -O3 -march=native -std=c++17 -fopenmp upper/cpu_sieve.cpp -o cpu_sieve
// OMP_NUM_THREADS=2 ./cpu_sieve r0.plans r0.fast 128
// Optional stride samples rows evenly. Stride 1 checks the whole block.
#define main original_sieve_main
#include "uniform_gpu.cu"
#undef main
#include <ctime>
#include <omp.h>
#ifdef __AVX512F__
#include <immintrin.h>
#endif

static int survivors(const Instance &x, const Plan &p) {
    if (!p.n) return -1;
    if (p.n == 1) return x.failures * K;
#ifdef __AVX512F__
    std::vector<Gather> lut;
    lut.reserve(p.n-1);
    for (U j=1; j<p.n; ++j) lut.emplace_back(p.h[j]);
    U count=0;
    for (U i=0; i<M; ++i) {
        const U *mask=x.masks.data()+L*i;
        auto a=_mm512_loadu_si512(mask);
        auto b=_mm512_loadu_si512(mask+16);
        for (const auto &g : lut) {
            U row=x.rank.index(g(x.rank.colours[i]));
            const U *m=x.masks.data()+L*row;
            a=_mm512_and_si512(a,_mm512_loadu_si512(m));
            b=_mm512_and_si512(b,_mm512_loadu_si512(m+16));
            auto live=_mm512_or_si512(a,b);
            if (!_mm512_test_epi64_mask(live,live)) goto skip;
        }
        {
            alignas(64) uint64_t words[16];
            _mm512_store_si512(words,a);
            _mm512_store_si512(words+8,b);
            for (auto v: words) count+=__builtin_popcountll(v);
        }
        skip:;
    }
    return count;
#else
    U hist[P]{};
    x.cpu(p,hist);
    return hist[p.n-1];
#endif
}

int main(int argc,char **argv) {
    CHECK(argc==4);
    auto f=std::fopen(argv[1],"rb");
    CHECK(f);
    Instance x(f,false);
    auto ref=std::fopen(argv[2],"r");
    CHECK(ref);
    U stride=std::stoul(argv[3]);
    CHECK(stride>0 && stride<=x.plans.size());
    std::vector<int> expected;
    for (auto &p : x.plans) {
        U s,n;
        int v;
        CHECK(std::fscanf(ref,"%u %u %d",&s,&n,&v)==3 && s==p.slot && n==p.n);
        expected.push_back(v);
    }
    int extra;
    CHECK(std::fscanf(ref,"%d",&extra)==EOF);
    std::fclose(ref);
    int checked=0,positive=0;
    double start=omp_get_wtime();
    auto cpu=std::clock();
    #pragma omp parallel for schedule(dynamic) reduction(+:checked,positive)
    for (int i=0; i<int(x.plans.size()); i+=int(stride)) {
        int v=survivors(x,x.plans[i]);
        CHECK(v==expected[i]);
        ++checked;
        positive+=v>0;
    }
    double used=double(std::clock()-cpu)/CLOCKS_PER_SEC;
#ifdef __AVX512F__
    const char *mode="avx512";
#else
    const char *mode="scalar";
#endif
    std::printf("%s %s threads %d stride %u matched %d positive %d CPU seconds %.6f wall seconds %.6f\n",
        argv[1],mode,omp_get_max_threads(),stride,checked,positive,used,omp_get_wtime()-start);
    return 0;
}
