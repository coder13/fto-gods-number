// Compile against a disposable pilot tree patched with midrange.patch.
#define main engine_main
#include "engine.cu"
#undef main

#ifdef __CUDACC__
__global__ void fill_test(Filter f, U n) {
    U i=blockIdx.x*blockDim.x+threadIdx.x;
    if (i<n) bloom(f,mix(i),true);
}
__global__ void query_test(Filter f, U n, U* misses) {
    U i=blockIdx.x*blockDim.x+threadIdx.x;
    if (i<n && !bloom(f,mix(i),false)) atomicAdd(misses,1u);
}
#endif

void trial(U mib,U probes,L paths) {
    constexpr L blocks=32771;
    L actual=L(mib)*32768;
    check(blockIndex(0,actual)==0 && blockIndex(~L(0),actual)==actual-1,"block range");
    U n=U(paths*blocks/actual);
    std::vector<U> words(blocks*8);
    Filter f{words.data(),blocks,probes};
    // Emulate the host's root and one-turn staging, including boundary hashes.
    for (L h : {L(0),~L(0),mix(42)}) {
        U* p=f.words+8*blockIndex(h,blocks);
        bloom({p,1,probes},h,true);
    }
#ifdef __CUDACC__
    Filter gpu{allocate<U>(words.size(),f.words),blocks,probes};
    fill_test<<<(n+255)/256,256>>>(gpu,n);
    GPU(cudaGetLastError());
    U zero=0,*misses=allocate<U>(1,&zero);
    query_test<<<(n+255)/256,256>>>(gpu,n,misses);
    GPU(cudaGetLastError());
    GPU(cudaMemcpy(&zero,misses,sizeof(U),cudaMemcpyDeviceToHost));
    check(zero==0,"device false negative");
    std::vector<U> observed(words.size());
    GPU(cudaMemcpy(observed.data(),gpu.words,words.size()*sizeof(U),cudaMemcpyDeviceToHost));
    GPU(cudaFree(gpu.words));
    GPU(cudaFree(misses));
#endif
    for (U i=0;i<n;++i) bloom(f,mix(i),true);
#ifdef __CUDACC__
    check(observed==words,"device bitmap differs from CPU");
#endif
    for (L h : {L(0),~L(0),mix(42)}) check(bloom(f,h,false),"seed missing");
    for (U i=0;i<n;++i) check(bloom(f,mix(i),false),"insert missing");
    U bits=0, positives=0;
    for (U w:words) bits+=__builtin_popcount(w);
    constexpr U absent=2000000;
    for (U i=n;i<n+absent;++i) positives+=bloom(f,mix(i),false);
    std::cout<<mib<<" MiB, "<<probes<<" probes, scaled inserts "<<n
             <<", fill "<<bits/double(blocks*256)<<", false positives "
             <<positives/double(absent)<<", no misses\n";
}
int main() {
    trial(122880,16,47610310392ULL); // H200 probe policy, same random model
    trial(768,8,284855544);
#ifdef FTO_A100
    trial(7680,8,3682670328ULL);
    trial(68400,8,47610310392ULL);
#else
    trial(5120,8,3682670328ULL);
    trial(35840,4,47610310392ULL);
#endif
}
