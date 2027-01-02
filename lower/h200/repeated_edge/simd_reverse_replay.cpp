// SIMD reverse physical replay with precomposed move chunks. Tables use pullback indices.
// The physical start is obtained by applying the inverse scramble to the goal.
// Each physical move is checked bijective with the stated inverse below.
// Consequently forward replay of the reconstructed start is the same goal.
// Input and table formats are identical to dual_replay.cpp.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <cstring>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
using Byte=uint8_t;
template<size_t N> using Row=std::array<Byte,N>;
void need(bool x,const char* s){if(!x)throw std::runtime_error(s);}
template<class T> void read(std::istream& f,T& x){
    need(bool(f.read(reinterpret_cast<char*>(&x),sizeof x)),"short input");
}
template<size_t N> Row<N> permuteSites(const Row<N>& s,const Row<N>& p){
#if defined(__aarch64__)
    if constexpr(N==60 || N==72) {
        // Padding is never selected by a valid permutation.
        alignas(16) Byte src[80]={},idx[80],out[80];
        std::memcpy(src,s.data(),N);
        std::memset(idx,255,sizeof idx);
        std::memcpy(idx,p.data(),N);
        uint8x16x4_t table={{vld1q_u8(src),vld1q_u8(src+16),
                            vld1q_u8(src+32),vld1q_u8(src+48)}};
        uint8x16_t extra=vld1q_u8(src+64);
        for(size_t i=0;i<(N+15)/16;i++) {
            auto index=vld1q_u8(idx+16*i);
            auto value=vqtbl4q_u8(table,index);
            if constexpr(N>64)
                value=vorrq_u8(value,vqtbl1q_u8(extra,vsubq_u8(index,vdupq_n_u8(64))));
            vst1q_u8(out+16*i,value);
        }
        Row<N> result;std::memcpy(result.data(),out,N);
#ifdef FTO_SIMD_VALIDATE
        for(size_t i=0;i<N;i++)need(result[i]==s[p[i]],"SIMD permutation");
#endif
        return result;
    }
#endif
    Row<N> t;for(size_t i=0;i<N;i++)t[i]=s[p[i]];return t;
}
template<size_t N> Row<N> inv(const Row<N>& p){
    Row<N> t;std::array<bool,N> seen{};
    for(size_t i=0;i<N;i++){need(p[i]<N&&!seen[p[i]],"permutation");seen[p[i]]=true;t[p[i]]=i;}
    return t;
}
template<size_t N> Row<N> identity(){Row<N> a;for(size_t i=0;i<N;i++)a[i]=i;return a;}
struct Chunk{Row<60> native;Row<72> geo,reverse;};
int main(int argc,char**argv)try{
    need(argc==4,"tables records chunk-size");
    int k=std::stoi(argv[3]);need(k>=1&&k<=4,"chunk size");
    std::ifstream table(argv[1],std::ios::binary),input(argv[2],std::ios::binary);
    need(bool(table)&&bool(input),"open");
    std::array<Row<60>,16> native;
    std::array<Row<72>,16> geo;
    std::array<Row<60>,12> goals;
    std::array<Row<72>,12> physicalGoals;
    for(auto& x:native)read(table,x);
    for(auto& x:geo)read(table,x);
    for(auto& x:goals)read(table,x);
    for(auto& x:physicalGoals)read(table,x);
    std::array<Row<2>,60> sites;std::array<Row<64>,60> values;
    for(auto& x:sites){read(table,x);need(x[0]<72&&x[1]<72,"site");}
    for(auto& x:values)read(table,x);
    for(int m=0;m<16;m++){
        need(inv(native[m])==native[m^8]&&inv(geo[m])==geo[m^8],"inverse law");
    }
    size_t size=size_t(1)<<(4*k);
    std::vector<Chunk> chunks(size);
    for(size_t code=0;code<size;code++){
        auto a=identity<60>();auto b=identity<72>();
        for(int j=0;j<k;j++){
            int m=(code>>(4*j))&15;
            a=permuteSites(a,native[m]);b=permuteSites(b,geo[m]);
        }
        chunks[code]={a,b,inv(b)};
    }
    uint64_t count=0;
    while(input.peek()!=std::char_traits<char>::eof()){
        Row<60> state;Byte n;Row<23> path;
        read(input,state);read(input,n);read(input,path);need(n<=23,"length");
        for(unsigned j=0;j<n;j++)need(path[j]<16,"move");
        // Keep the final short segment as individual moves.
        unsigned full=n/k,rest=n%k;
        std::array<unsigned,23> codes{};
        for(unsigned q=0;q<full;q++)
            for(int j=0;j<k;j++)codes[q]|=unsigned(path[q*k+j])<<(4*j);
        auto end=state;
        for(unsigned q=0;q<full;q++)end=permuteSites(end,chunks[codes[q]].native);
        for(unsigned j=full*k;j<n;j++)end=permuteSites(end,native[path[j]]);
        auto it=std::find(goals.begin(),goals.end(),end);need(it!=goals.end(),"native replay");
        size_t g=it-goals.begin();auto stickers=physicalGoals[g];
        for(unsigned j=n;j>full*k;j--)stickers=permuteSites(stickers,geo[path[j-1]^8]);
        for(unsigned q=full;q>0;q--)stickers=permuteSites(stickers,chunks[codes[q-1]].reverse);
        for(size_t i=0;i<60;i++){
            auto [a,b]=sites[i];
            need(stickers[a]<8&&stickers[b]<8&&values[i][8*stickers[a]+stickers[b]]==state[i],
                 "physical projection");
        }
        // Reverse reconstruction plus projection implies forward replay:
        // inverse(geo[m]) == geo[m^8], checked for every generator above.
        count++;
    }
    std::cout<<count<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
