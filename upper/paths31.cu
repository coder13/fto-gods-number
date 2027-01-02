// Count rank-decreasing entrances and those with one equal-rank step before
// first hitting rank zero. These are word counts, not coverage certificates.
#define FTO_COVER_LIBRARY
#include "cover.cu"

constexpr U Short = 526334, Bins = 65;
__global__ void count31(const U *t, const U *rank, const uint2 *down, uint2 *out,
                        U k, U start, bool extra, U *bad) {
    U q = start + blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= N) return;
    U levels=rank[q], live=0;
    for (U i=0; i<8; i++)
        if (nib(levels,i)==k) live |= 1u<<i;
    if (!live) return;
    uint2 sums[8]{};
    for (U m=0; m<16; ++m) {
        U g,f,r=dest(t,q,m,g,f);
        U target=rank[r];
        for (U s=live; s; s&=s-1) {
            U b=__ffs(s)-1, a=bit(t,g,f,b), h=nib(target,a);
            if (h+1!=k && !(extra && h==k)) continue;
            uint2 add=(h==k ? down : out)[8*r+a];
            uint2 &v=sums[b];
            v.x+=add.x;
            v.y+=add.y;
            if (v.x<add.x || v.y<add.y || v.y>v.x) atomicExch(bad,1u);
        }
    }
    for (U s=live; s; s&=s-1) {
        U b=__ffs(s)-1;
        out[q*8+b]=sums[b];
        if (!extra && !sums[b].x) atomicExch(bad,1u);
    }
}

__global__ void hist31(const U *d,const uint2 *a,const uint2 *b,W *stats,U k) {
    U q=blockIdx.x*blockDim.x+threadIdx.x;
    __shared__ U bins[5*Bins];
    __shared__ W sums[4];
    for (U i=threadIdx.x; i<5*Bins; i+=blockDim.x) bins[i]=0;
    if (threadIdx.x<4) sums[threadIdx.x]=0;
    __syncthreads();
    if (q<N) {
        U x=d[q];
        for (U i=0; i<8; i++) if(nib(x,i)==k) {
            uint2 v=a[q*8+i],w=b[q*8+i];
            U z[]={v.x,v.y,w.x,w.y};
            for (U j=0; j<4; j++) {
                atomicAdd(&bins[j*Bins+min(z[j],Bins-1)],1u);
                atomicAdd(&sums[j],W(z[j]));
            }
            if (!v.y) atomicAdd(&bins[4*Bins+min(w.y,Bins-1)],1u);
        }
    }
    __syncthreads();
    for (U i=threadIdx.x; i<5*Bins; i+=blockDim.x)
        if (bins[i]) atomicAdd(stats+i,W(bins[i]));
    if (threadIdx.x<4) atomicAdd(stats+5*Bins+threadIdx.x,sums[threadIdx.x]);
}

int main() {
    setbuf(stdout,nullptr);
    auto begin=std::chrono::steady_clock::now();
    auto tick=[&](const char* msg,int x,int y) {
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
        printf("%s %d %d seconds %.3f\n",msg,x,y,
            std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count());
    };
    U *t;
    U *d=buildRanks(t,71000000000ULL,tick);
    uint2 *a=alloc<uint2>(8ull*N), *b=alloc<uint2>(8ull*N);
    U *bad=alloc<U>(1);
    GPU(cudaMemset(bad,0,4));
    GPU(cudaMemset(a,0,64ull*N));
    GPU(cudaMemset(b,0,64ull*N));
    FILE *src=fopen("targets.txt","r");
    CHECK(src);
    for (U j=0; j<27; ++j) {
        U label,id,weight,levels;
        CHECK(fscanf(src,"%u%u%u",&label,&id,&weight)==3 && label==j && id<8*N);
        GPU(cudaMemcpy(&levels,d+id/8,4,cudaMemcpyDeviceToHost));
        CHECK(((levels>>(4*(id%8)))&15)==0);
        uint2 v=make_uint2(1,(Short>>label)&1);
        GPU(cudaMemcpy(a+id,&v,8,cudaMemcpyHostToDevice));
    }
    fclose(src);
    for(U k=1;k<=10;k++) {
        for (int extra=0;extra<2;++extra) {
            for (U i=0;i<blocks;i+=batch)
                count31<<<std::min(batch,blocks-i),256>>>(t,d,a,extra?b:a,k,i*256,extra,bad);
            tick("rank extra",k,extra);
        }
        U error;
        GPU(cudaMemcpy(&error,bad,4,cudaMemcpyDeviceToHost));
        CHECK(!error);
        if(k<9) continue;
        W hist[5*Bins+4];
        W *stats=alloc<W>(5*Bins+4);
        GPU(cudaMemset(stats,0,sizeof(hist)));
        hist31<<<blocks,256>>>(d,a,b,stats,k);
        GPU(cudaMemcpy(hist,stats,sizeof(hist),cudaMemcpyDeviceToHost));
        GPU(cudaFree(stats));
        const char *labels[]={"shortest","shortest_short","extra","extra_short","extra_short_if_no_short"};
        for (U j=0; j<5; ++j) {
            W n=0;
            printf("rank %u %s histogram 0..63 64+ ",k,labels[j]);
            for(U i=0;i<Bins;++i) {
                n+=hist[j*Bins+i];
                printf("%llu ",hist[j*Bins+i]);
            }
            printf("slots %llu",n);
            CHECK(n==(j==4?hist[Bins]:k==9?2127853753ULL:TAIL));
            if(j<4) printf(" words %llu",hist[5*Bins+j]);
            puts("");
        }
        if(k==10) CHECK(hist[5*Bins]==1306339487ULL);
    }
    tick("done",9,10);
    return 0;
}
