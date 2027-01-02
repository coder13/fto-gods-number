// Same code for serial CPU tests and CUB batch processing on the device.
#include "family_wave_device.hpp"
#ifdef WAVE_PIPELINE
#include "family_wave_pipe_replay.hpp"
#endif
#include <cstdio>
#include <chrono>
#include <algorithm>
#include <vector>
#include <stdexcept>
#include <string>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#include <cub/cub.cuh>
#define FN __device__ __forceinline__
#else
#define FN inline
#endif
namespace wavegpu {
using namespace std;
FN UInt gather(UInt v,Word map){
    UInt answer=0;
    #pragma unroll
    for(int i=0;i<12;i++)answer|=((v>>(2*((map>>(4*i))&15)))&3)<<(2*i);
    return answer;
}
FN Word hash64(Word k){
    k=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
    k=(k^(k>>27))*0x94d049bb133111ebULL;
    return k^(k>>31);
}
FN Word project(const Tables& t,Word v,UInt i){
    UInt c=(v>>2)&16383;
    UInt u=gather((v>>16)&0xffffff,t.map[i][c]),b=gather(v>>40,t.bmap[i]);
    return (((Word(b)<<24)|u)<<14)|t.next[i][c];
}
FN UInt flags(const Tables& t,Word tok,UInt i){
    UInt n=tok>>60;
    return t.flags[i][(n>10?n-10:0)*256+(tok&255)];
}
FN bool test(const Condition& p,Word v){
    for(UInt k=0;k<p.n;k+=2)
        if(((v>>p.eq[k])^(v>>p.eq[k+1]))&3)return false;
    return true;
}
struct Group {
    const Tables& t;
    const SourceRow* rows;
    const Word* keys;
    const UInt* ids;
    UInt lane,n;
    FN UInt next(UInt& j,UInt stop,UInt& c)const{
        Word key=keys[j];c=key&16383;UInt bits=0;
        do{bits|=flags(t,rows[ids[j]].token,lane);j++;}while(j<stop&&keys[j]==key);
        return bits;
    }
    FN UInt shift(UInt f,UInt bit)const{
        return bit==2?0:t.unit[f]*(bit==4?2:1);
    }
    FN UInt corner(UInt f,UInt bit,UInt c)const{
        return bit==2?c:t.arc[c][f+(bit==4?4:0)];
    }
    // Pick the shortest entry. Transport its misses back, then check
    // all other entries. Equal corners can have different edge shifts.
    FN UInt misses(UInt begin,UInt end)const{
        UInt f=t.face[lane],first=NC,second=NC,ten=NC,tr=0,count=0;
        for(UInt j=begin;j<end;){
            UInt c,bits=next(j,end,c);
            if(bits&1)return 0;
            if(bits==16){
                if(first==NC)first=c;
                else if(second==NC)second=c;
                count++;
            }
            for(UInt b=2;b<=8;b*=2)if(bits&b){
                ten=corner(f,b,c);tr=shift(f,b);count++;
            }
        }
        if(count==1)return ten==NC?2489:32;
        UInt lo=0,hi=32;
        if(ten==NC){
            UInt d=t.prod[t.inv[second]][first];
            lo=t.off[d];hi=t.off[d+1];
            if(count==2)return hi-lo;
        }
        UInt gaps=0;
        for(UInt h=lo;h<hi;h++){
            UInt z=ten==NC?t.keep[h]:t.tail[h];
            UInt x=t.prod[ten==NC?first:ten][z/81],r=t.diff[z%81][t.diff[0][tr]];
            bool good=false;
            for(UInt j=begin;j<end&&!good;){
                UInt c,bits=next(j,end,c);
                if(bits==16)good=t.cost[81*t.prod[t.inv[c]][x]+r]<=9;
                for(UInt b=2;b<=8;b*=2)if(bits&b){
                    UInt y=t.prod[t.inv[corner(f,b,c)]][x];
                    good|=t.cost[81*y+t.diff[r][shift(f,b)]]<=10;
                }
            }
            gaps+=!good;
        }
        return gaps;
    }
    FN bool one(UInt j,Counts& s,Hit& out)const{
        Word key=keys[j]>>14;
        if(j&&keys[j-1]>>14==key)return false;
        UInt stop=j+1;
        while(stop<n&&keys[stop]>>14==key)stop++;
        UInt gaps=misses(j,stop);
        s.blocks++;s.complete+=!gaps;s.gaps+=gaps;s.digest^=hash64((key<<16)|gaps);
        if(!gaps)return false;
        for(;j<stop;j++){
            auto p=rows[ids[j]];
            if(!(p.v&1))continue;
            UInt canon=t.canon[lane][p.token&(lim-1)];
            if(!canon)continue;
            auto r=t.range[canon&(lim-1)];
            if(!r.n)continue;
            UInt u=gather(key&0xffffff,t.ap[keys[j]&16383]);
            Word v=(Word(gather(key>>24,t.symB[lane]))<<24)|gather(u,t.symA[lane]);
            for(UInt k=r.start;k<r.start+r.n;k++){
                auto rule=t.rule[k];
                if(test(t.cond[rule.a],v)&&(!rule.b||test(t.cond[rule.b],v))){
                    s.newBlocks++;s.repaired+=gaps;s.checksum^=hash64(key);
                    out={p.token,lane,k};return true;
                }
            }
        }
        return false;
    }
};
double sec(){
    static auto start=chrono::steady_clock::now();
    return chrono::duration<double>(chrono::steady_clock::now()-start).count();
}
void check(bool v){if(!v)throw runtime_error("I/O or size error");}
template<class T>vector<T> load(const char* file){
    FILE* f=fopen(file,"rb");check(f);check(!fseek(f,0,SEEK_END));
    long len=ftell(f);check(len>0&&len%sizeof(T)==0);
    rewind(f);vector<T> v(len/sizeof(T));check(fread(v.data(),sizeof(T),v.size(),f)==v.size());
    check(!fclose(f));return v;
}
void show(UInt i,Counts s){
    printf("lane %u blocks %llu old %llu gaps %llu digest %llu new %llu repaired %llu checksum %llu\n",
           i,s.blocks,s.complete,s.gaps,s.digest,s.newBlocks,s.repaired,s.checksum);
    fflush(stdout);
}
void save(const string& path,const vector<Hit>& out){
    FILE* f=fopen((path+".hits").c_str(),"wb");check(f);
    check(fwrite(out.data(),sizeof(Hit),out.size(),f)==out.size());check(!fclose(f));
}
#ifndef __CUDACC__
void run(const Tables* t,const char* file,int){
    auto rows=load<SourceRow>(file);UInt n=rows.size();
    vector<pair<Word,UInt>> pairs(n);
    vector<Word> keys(n);vector<UInt> ids(n);vector<Hit> out;
    for(UInt lane=0;lane<8;lane++){
        for(UInt j=0;j<n;j++)pairs[j]={project(*t,rows[j].v,lane),j};
        sort(pairs.begin(),pairs.end());
        for(UInt j=0;j<n;j++){keys[j]=pairs[j].first;ids[j]=pairs[j].second;}
        Group g{*t,rows.data(),keys.data(),ids.data(),lane,n};
        Counts s{};Hit h;
        for(UInt j=0;j<n;j++)if(g.one(j,s,h))out.push_back(h);
        show(lane,s);
    }
    save(file,out);
}
#else
void cudaCheck(cudaError_t e){if(e!=cudaSuccess)throw runtime_error(cudaGetErrorString(e));}
template<class T>struct Device{
    T* p;size_t n;
    explicit Device(size_t count):n(count){cudaCheck(cudaMalloc((void**)&p,n*sizeof(T)));}
    void put(const T* h){cudaCheck(cudaMemcpy(p,h,n*sizeof(T),cudaMemcpyHostToDevice));}
    void get(T* h){cudaCheck(cudaMemcpy(h,p,n*sizeof(T),cudaMemcpyDeviceToHost));}
    ~Device(){cudaFree(p);}
};
__global__ void generate(const Tables* t,const SourceRow* input,UInt lane,UInt n,Word* keys,UInt* ids){
    UInt j=blockIdx.x*blockDim.x+threadIdx.x;
    if(j<n){keys[j]=project(*t,input[j].v,lane);ids[j]=j;}
}
constexpr UInt capacity=1048576;
__global__ void evaluate(const Tables* t,const SourceRow* input,UInt lane,UInt n,const Word* keys,
                         const UInt* ids,Counts* total,Hit* out,UInt* hits){
    Group g{*t,input,keys,ids,lane,n};
    Counts s{};
    for(UInt j=blockIdx.x*blockDim.x+threadIdx.x;j<n;j+=gridDim.x*blockDim.x){
        Hit h;
        if(g.one(j,s,h)){
            UInt pos=atomicAdd(hits,1u);
            if(pos<capacity)out[pos]=h;
        }
    }
    for(int delta=16;delta;delta>>=1){
        s.blocks+=__shfl_down_sync(~0u,s.blocks,delta);
        s.complete+=__shfl_down_sync(~0u,s.complete,delta);
        s.gaps+=__shfl_down_sync(~0u,s.gaps,delta);
        s.digest^=__shfl_down_sync(~0u,s.digest,delta);
        s.newBlocks+=__shfl_down_sync(~0u,s.newBlocks,delta);
        s.repaired+=__shfl_down_sync(~0u,s.repaired,delta);
        s.checksum^=__shfl_down_sync(~0u,s.checksum,delta);
    }
    if(!(threadIdx.x&31)){
        atomicAdd(&total->blocks,s.blocks);atomicAdd(&total->complete,s.complete);
        atomicAdd(&total->gaps,s.gaps);atomicXor(&total->digest,s.digest);
        atomicAdd(&total->newBlocks,s.newBlocks);atomicAdd(&total->repaired,s.repaired);
        atomicXor(&total->checksum,s.checksum);
    }
}
void run(const Tables* t,const char* file,int reps
#ifdef WAVE_PIPELINE
    ,const Replay* rp,Word expected
#endif
){
    check(reps>0&&reps<=100);
#ifdef WAVE_PIPELINE
    auto tokens=rp?load<Word>(file):vector<Word>();
    auto rows=rp?vector<SourceRow>():load<SourceRow>(file);
    UInt n=rp?tokens.size():rows.size();
    check(n>0&&n<100000000);
    double begin=sec();
    Device<SourceRow> input(n);
    if(rp){
        Device<Word> raw(n);raw.put(tokens.data());
        Device<UInt> failure(1);cudaCheck(cudaMemset(failure.p,0,sizeof(UInt)));
        cudaCheck(cudaDeviceSynchronize());double start=sec();
        replayAll<<<(n+3)/4,128>>>(rp,raw.p,input.p,n,expected,failure.p);
        cudaCheck(cudaGetLastError());UInt flag;failure.get(&flag);check(!flag);
        printf("replay_gpu_s %.6f\n",sec()-start);
    }else input.put(rows.data());
#else
    auto rows=load<SourceRow>(file);check(rows.size()<100000000);
    UInt n=rows.size();
    double begin=sec();
    Device<SourceRow> input(n);input.put(rows.data());
#endif
    Device<Word> k0(n),k1(n);Device<UInt> v0(n),v1(n),size(1);
    Device<Counts> stats(8);Device<Hit> out(capacity);
    size_t bytes=0;
    auto sortAll=[&](void* temp){
        cudaCheck(cub::DeviceRadixSort::SortPairs(temp,bytes,k0.p,k1.p,v0.p,v1.p,int(n),0,62));
    };
    sortAll(nullptr);Device<Byte> scratch(bytes);
    cudaEvent_t a,b;cudaCheck(cudaEventCreate(&a));cudaCheck(cudaEventCreate(&b));
    size_t freeMem,totalMem;cudaCheck(cudaMemGetInfo(&freeMem,&totalMem));
    printf("input %s n %u prepare_s %.6f allocated_MiB %.1f\n",file,n,sec()-begin,(totalMem-freeMem)/1048576.);
    for(int rep=0;rep<reps;rep++){
        cudaCheck(cudaEventRecord(a));
        cudaCheck(cudaMemset(stats.p,0,8*sizeof(Counts)));cudaCheck(cudaMemset(size.p,0,4));
        for(UInt i=0;i<8;i++){
            generate<<<(n+255)/256,256>>>(t,input.p,i,n,k0.p,v0.p);
            sortAll(scratch.p);
            evaluate<<<4096,128>>>(t,input.p,i,n,k1.p,v1.p,stats.p+i,out.p,size.p);
        }
        cudaCheck(cudaGetLastError());
        cudaCheck(cudaEventRecord(b));cudaCheck(cudaEventSynchronize(b));
        float ms;cudaCheck(cudaEventElapsedTime(&ms,a,b));
        printf("rep %d gpu_ms %.4f\n",rep,ms);
        if(rep==0||rep==reps-1){
            Counts host[8];stats.get(host);UInt count;size.get(&count);check(count<=capacity);
            for(UInt i=0;i<8;i++)show(i,host[i]);
            vector<Hit> hits(count);
            cudaCheck(cudaMemcpy(hits.data(),out.p,count*sizeof(Hit),cudaMemcpyDeviceToHost));
            save(file,hits);
        }
    }
    cudaCheck(cudaEventDestroy(a));cudaCheck(cudaEventDestroy(b));
}
#endif
}
#ifndef WAVE_PIPELINE
int main(int argc,char** argv)try{
    using namespace wavegpu;
    check(argc==5);
    sec();auto tables=load<Tables>(argv[1]);check(tables.size()==1);
    auto t=tables.data();
#ifdef __CUDACC__
    Device<Tables> d(1);d.put(t);t=d.p;
#endif
    printf("device_setup_s %.6f\n",sec());
    for(int i=2;i<4;i++){
        double start=sec();run(t,argv[i],stoi(argv[4]));
        printf("finished %s seconds %.6f\n",argv[i],sec()-start);fflush(stdout);
    }
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
#endif
