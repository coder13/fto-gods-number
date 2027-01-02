// Shared CPU/CUDA scanner using the existing pipeline's token replay primitives.
// CPU build: clang++ -x c++ -O3 -std=c++17 repeated_edge/scan_replay.cu -o scan-replay
#include "../family_wave_pipe_replay.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <fstream>
#include <numeric>
#include <memory>
#include <stdexcept>
#include <vector>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#endif
using namespace std;
using namespace wavegpu;
using P=array<Byte,60>;
using Q=array<Byte,36>;
using HitRow=array<Word,3>;
#define need(ok) do { if(!(ok)) throw runtime_error("invalid input or overflow at line " + to_string(__LINE__)); } while(0)
template<class T>void readone(istream& f,T& v){need(bool(f.read((char*)&v,sizeof v)));}
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
struct Key {Word code;UInt row;};
struct Input {
    P moves[16],frames[12],core[11520],post[2];
    Byte expected[2][12];
    Q bodies[2][4096];
    Key keys[2][4096];
    Replay replay;
};
#ifdef __CUDACC__
#define HD __host__ __device__ __forceinline__
#else
#define HD inline
#endif
HD int targetSite(int i){const int a[]={45,46,46,48,49,50,54,55,56,57,58,59};return a[i];}
HD int otherSite(int i){const int a[]={36,37,38,39,40,41,42,43,44,51,52,53};return a[i];}
Word codebody(const Q& b){Word v=0;for(int i=0;i<12;i++)v=8*v+b[targetSite(i)-24]-36;return v;}
void setup(Input& d,const char* path){
    ifstream f(path,ios::binary);need(bool(f));
    readone(f,d.moves);readone(f,d.frames);readone(f,d.core);
    for(int j=0;j<2;j++){
        Byte face;P tr;array<Byte,12> edge;
        readone(f,face);readone(f,tr);readone(f,edge);readone(f,d.bodies[j]);
        need(face<16);copy(edge.begin(),edge.end(),d.expected[j]);d.post[j]=mul(d.moves[face],tr);
        for(UInt k=0;k<4096;k++){
            d.keys[j][k]={codebody(d.bodies[j][k]),k};
        }
        sort(d.keys[j],d.keys[j]+4096,[](Key a,Key b){return a.code<b.code;});

    }
    need(f.peek()==EOF);
    for(int j=0;j<12;j++)copy(d.frames[j].begin(),d.frames[j].end(),d.replay.goals[j]);
    P id; iota(id.begin(),id.end(),0);
    for(int k=0;k<4369;k++){
        int len=k<4096?3:k<4352?2:k<4368?1:0;
        int base=len==3?0:len==2?4096:4352;
        int raw=k-base;
        P p=id;
        for(int i=len-1;i>=0;i--)p=mul(p,d.moves[(raw>>(4*i))&15]);
        for(int j=0;j<60;j++){
            d.replay.fwd[k][j]=p[j];d.replay.rev[k][p[j]]=j;
        }
    }
}
#ifdef __CUDACC__
#define LOCAL __device__ __forceinline__
#else
#define LOCAL inline
#endif
LOCAL Word tokenCode(const Input& d,Word tok,UInt bank,Slot& s,bool& ok){
    s=decodeToken(d.replay,tok);ok=s.valid;Word code=0;
    for(int i=0;i<12;i++)ok &= valueAt(d.replay,s,24+i,ok)==d.expected[bank][i];
    for(int i=0;i<12;i++){
        UInt v=valueAt(d.replay,s,d.post[bank][targetSite(i)],ok);
        code=8*code+v-36;
    }
    return code;
}
LOCAL int locate(const Input& d,UInt bank,Word code){
    int lo=0,hi=4096;
    while(lo<hi){int mid=(lo+hi)/2;if(d.keys[bank][mid].code<code)lo=mid+1;else hi=mid;}
    return lo<4096&&d.keys[bank][lo].code==code?lo:-1;
}
LOCAL bool match(const Input& d,Slot s,UInt bank,UInt row,UInt core,bool& ok){
    for(int z=0;z<12;z++){
        int site=d.post[bank][d.core[core][otherSite(z)]];
        if(valueAt(d.replay,s,site,ok)!=d.bodies[bank][row][otherSite(z)-24])return false;
    }
    return ok;
}
// Cache post-transformed centre values. Core actions preserve centre sites.
HD bool cachedMatch(const Input& d,const Byte* values,UInt bank,UInt row,UInt core){
    for(int z=0;z<12;z++){
        int at=d.core[core][otherSite(z)]-36;
        if(values[at]!=d.bodies[bank][row][otherSite(z)-24])return false;
    }
    return true;
}
#ifdef __CUDACC__
struct Candidate{Word token;UInt row;};
__global__ void findRows(const Input* d,const Word* tokens,UInt n,UInt bank,
                         Candidate* candidates,UInt* count,UInt* fail){
    UInt i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=n)return;
    Slot s;bool ok;Word code=tokenCode(*d,tokens[i],bank,s,ok);
    if(!ok){atomicExch(fail,1u);return;}
    int row=locate(*d,bank,code);
    if(row>=0)for(int r=row;r<4096&&d->keys[bank][r].code==code;r++){
        UInt k=atomicAdd(count,1u);
        if(k<(1u<<20))candidates[k]={tokens[i],d->keys[bank][r].row};else atomicExch(fail,1u);
    }
}
__global__ void findCorners(const Input* d,const Candidate* candidates,UInt n,UInt bank,
                            HitRow* out,UInt cap,UInt* count,UInt* fail){
    // 45 blocks of 256 threads cover the 11520 core actions per candidate.
    UInt k=blockIdx.x/45,core=(blockIdx.x%45)*256+threadIdx.x;
    if(k>=n)return;
    __shared__ Byte values[24];
    auto c=candidates[k];
    if(threadIdx.x<24){
        Slot s=decodeToken(d->replay,c.token);bool ok=s.valid;
        values[threadIdx.x]=valueAt(d->replay,s,d->post[bank][36+threadIdx.x],ok);
        if(!ok)atomicExch(fail,1u);
    }
    __syncthreads();
    if(cachedMatch(*d,values,bank,c.row,core)){
        UInt j=atomicAdd(count,1u);
        if(j<cap)out[j]={c.token,c.row,core};else atomicExch(fail,1u);
    }
}

void ck(cudaError_t e){if(e!=cudaSuccess)throw runtime_error(cudaGetErrorString(e));}
template<class T>struct Dev{
    T* p=nullptr;
    Dev(size_t n){ck(cudaMalloc((void**)&p,n*sizeof(T)));}
    ~Dev(){if(p)cudaFree(p);}
};
#endif
int main(int argc,char** argv)try{
    need(argc==5); // input.bin bank raw-tokens output-hits
    auto d=make_unique<Input>();setup(*d,argv[1]);int bank=stoi(argv[2]);need(bank==0||bank==1);
    for(UInt c=0;c<11520;c++)for(int j=36;j<60;j++)need(d->core[c][j]>=36&&d->core[c][j]<60);
    ifstream f(argv[3],ios::binary|ios::ate);need(bool(f));auto size=f.tellg();need(size>0&&size%8==0);
    f.seekg(0);vector<HitRow> hits;
    constexpr UInt chunk=1<<18;
#ifdef __CUDACC__
    Dev<Input> gpu(1);ck(cudaMemcpy(gpu.p,d.get(),sizeof(Input),cudaMemcpyHostToDevice));
    cudaEvent_t beginEvent,endEvent;ck(cudaEventCreate(&beginEvent));ck(cudaEventCreate(&endEvent));
    double gpuMs=0;Word h2d=sizeof(Input),d2h=0;
    Dev<Word> tok(chunk);Dev<Candidate> cand(1<<20);Dev<HitRow> out(chunk);
    Dev<UInt> nc(1),nh(1),fail(1);
#endif
    vector<Word> tokens(chunk);
    while(f){
        f.read((char*)tokens.data(),chunk*8);UInt n=f.gcount()/8;if(!n)break;
#ifdef __CUDACC__
        ck(cudaMemcpy(tok.p,tokens.data(),n*8,cudaMemcpyHostToDevice));h2d+=Word(n)*8;d2h+=16;
        ck(cudaMemset(nc.p,0,4));ck(cudaMemset(nh.p,0,4));ck(cudaMemset(fail.p,0,4));
        ck(cudaEventRecord(beginEvent));
        findRows<<<(n+255)/256,256>>>(gpu.p,tok.p,n,bank,cand.p,nc.p,fail.p);
        ck(cudaGetLastError());UInt rows,bad;ck(cudaMemcpy(&rows,nc.p,4,cudaMemcpyDeviceToHost));
        ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));need(!bad&&rows<=(1u<<20));
        Word blocks=(Word(rows)*11520+255)/256;
        if(rows){need(blocks<2147483647ULL);findCorners<<<UInt(blocks),256>>>(gpu.p,cand.p,rows,bank,out.p,chunk,nh.p,fail.p);ck(cudaGetLastError());}
        UInt count;ck(cudaMemcpy(&count,nh.p,4,cudaMemcpyDeviceToHost));ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));
        ck(cudaEventRecord(endEvent));ck(cudaEventSynchronize(endEvent));float ms;ck(cudaEventElapsedTime(&ms,beginEvent,endEvent));gpuMs+=ms;
        need(!bad&&count<=chunk);size_t old=hits.size();hits.resize(old+count);
        if(count)ck(cudaMemcpy(hits.data()+old,out.p,count*sizeof(HitRow),cudaMemcpyDeviceToHost));d2h+=Word(count)*sizeof(HitRow);
#else
        for(UInt i=0;i<n;i++){
            Slot s;bool ok;Word code=tokenCode(*d,tokens[i],bank,s,ok);need(ok);
            int row=locate(*d,bank,code);if(row<0)continue;
            Byte values[24];
            for(int j=0;j<24;j++)values[j]=valueAt(d->replay,s,d->post[bank][36+j],ok);
            for(int r=row;r<4096&&d->keys[bank][r].code==code;r++)
                for(UInt c=0;c<11520;c++)if(cachedMatch(*d,values,bank,d->keys[bank][r].row,c))
                    hits.push_back({tokens[i],d->keys[bank][r].row,c});
            need(ok);
        }
#endif
    }
#ifdef __CUDACC__
    fprintf(stderr,"device_scan_ms %.3f h2d_bytes %llu d2h_bytes %llu\n",gpuMs,h2d,d2h);ck(cudaEventDestroy(beginEvent));ck(cudaEventDestroy(endEvent));
#endif
    sort(hits.begin(),hits.end());ofstream o(argv[4]);need(bool(o));
    for(auto h:hits)o<<bank<<" "<<h[0]<<" "<<h[1]<<" "<<h[2]<<"\n";
    need(bool(o));
}catch(const exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
