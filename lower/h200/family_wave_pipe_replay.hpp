#pragma once
#include "family_wave_device.hpp"
namespace wavegpu {
// 4096 triples, 256 doubles, 16 singles and the empty permutation.
struct Replay {
    Byte fwd[4369][132],rev[4369][132],goals[12][132];
    Byte site[72],colour[8],edge[64],dest[NC][24];
    UInt digit[5][64];
    unsigned short rank[248832];
    Byte normal[256];
};
struct Slot {
    UInt key[5],frame,valid,normal;
};
#ifdef __CUDACC__
#define PIPE_FN __device__ __forceinline__
#else
#define PIPE_FN inline
#endif
PIPE_FN Slot decodeToken(const Replay& r,Word token){
    UInt length=token>>60;
    Slot s{};s.frame=(token&((Word(1)<<60)-1))>>(length*4);
    s.valid=length<=13&&s.frame<12;
    s.normal=length==13;
    if(!s.valid){s.frame=0;length=0;}
    Word x=token;
    #pragma unroll
    for(int k=0;k<5;k++){
        UInt count=length>=3?3:length;
        s.key[k]=(count==3?0:count==2?4096:count==1?4352:4368)+(x&((1u<<(4*count))-1));
        x>>=4*count;length-=count;
    }
    return s;
}
PIPE_FN UInt valueAt(const Replay& r,const Slot& s,UInt j,bool& ok){
    UInt x=j;
    #pragma unroll
    for(int k=0;k<5;k++)x=r.fwd[s.key[k]][x];
    UInt y=x;
    #pragma unroll
    for(int k=4;k>=0;k--)y=r.rev[s.key[k]][y];
    ok&=y==j;
    return r.goals[s.frame][x];
}
PIPE_FN UInt checkSites(const Replay& r,const Slot& s,UInt lane,Word expected,bool& ok){
    // Each lane handles two of the 60 sites. Twelve also handle an
    // extra sticker so the physical verification uses all 72.
    UInt j=lane%30,k=j+30;
    UInt a=valueAt(r,s,j,ok),b=valueAt(r,s,k,ok);
    UInt x=valueAt(r,s,r.site[j],ok),y=valueAt(r,s,r.site[k],ok);
    if(j>=24)ok&=a==r.edge[8*x+valueAt(r,s,r.site[60+j-24],ok)]&&a==((expected>>(4*(j-24)))&15)+24;
    else ok&=a==r.colour[x];
    if(k<36)ok&=b==r.edge[8*y+valueAt(r,s,r.site[60+k-24],ok)]&&b==((expected>>(4*(k-24)))&15)+24;
    else ok&=b==36+r.colour[y];
    return a|(b<<8);
}
PIPE_FN Word packSite(const Replay& r,UInt c,UInt lane,UInt ab){
    if(lane<6||lane>=30)return 0;
    UInt x=(ab>>8)-36;
    UInt d=x==0||x==3?0:x==1||x==4?1:x==2||x==6?2:3;
    return Word(d)<<r.dest[c][lane-6];
}
#ifdef __CUDACC__
__global__ void replayAll(const Replay* rp,const Word* raw,SourceRow* out,UInt count,Word expected,UInt* fail){
    const Replay& r=*rp;
    UInt j=(blockIdx.x*blockDim.x+threadIdx.x)/32,lane=threadIdx.x&31;
    if(j>=count)return;
    Word token=raw[j];Slot s=decodeToken(r,token);
    bool ok=s.valid;
    UInt ab=checkSites(r,s,lane,expected,ok);
    UInt next=__shfl_down_sync(~0u,ab,1);
    UInt rank=lane<20&&!(lane&3)?r.digit[lane/4][8*(ab&7)+(next&7)]:0;
    #pragma unroll
    for(int d=16;d>=4;d/=2)rank+=__shfl_down_sync(~0u,rank,d);
    rank=__shfl_sync(~0u,rank,0);
    UInt c=rank<248832?r.rank[rank]:NC;
    ok&=c<NC;
    Word v=packSite(r,c<NC?c:0,lane,ab);
    #pragma unroll
    for(int d=16;d;d/=2)v|=__shfl_down_sync(~0u,v,d);
    bool normal=s.normal&&(lane>=12||r.normal[(token>>(4*lane))&255]);
    bool valid=__all_sync(~0u,ok),canonical=__all_sync(~0u,normal);
    if(!lane){
        if(!valid)atomicExch(fail,1u);
        out[j]={v|(c<<2)|canonical,token};
    }
}
#endif
#undef PIPE_FN
}
