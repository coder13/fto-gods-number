// Exact bytewise union and overlap of two packed 2-bit coverage ledgers.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <stdexcept>
#include <vector>
#include <zlib.h>
using U=uint32_t;using L=uint64_t;using B=uint8_t;
int main(int argc,char**argv)try{
    if(argc!=3)throw std::runtime_error("ledger-a.gz ledger-b.gz");
    auto start=std::chrono::steady_clock::now();
    gzFile a=gzopen(argv[1],"rb"),b=gzopen(argv[2],"rb");
    if(!a||!b)throw std::runtime_error("open");
    static std::array<std::array<std::array<B,16>,256>,256> tab{};
    for(U x=0;x<256;x++)for(U y=0;y<256;y++)for(U j=0;j<4;j++)
        tab[x][y][4*((x>>(2*j))&3)+((y>>(2*j))&3)]++;
    std::array<L,16> hist{};
    std::vector<B> p(1<<20),q(1<<20);
    L bytes=0;
    for(;;){
        int n=gzread(a,p.data(),p.size()),m=gzread(b,q.data(),q.size());
        if(n<0||m<0||n!=m)throw std::runtime_error("read length");
        if(!n)break;bytes+=n;
        for(int i=0;i<n;i++){
            auto& z=tab[p[i]][q[i]];
            for(U k=0;k<16;k++)hist[k]+=z[k];
        }
    }
    if(gzclose(a)!=Z_OK||gzclose(b)!=Z_OK)throw std::runtime_error("close");
    if(bytes!=1064448000ULL)throw std::runtime_error("ledger size");
    printf("{\"bytes\":%llu,\"matrix\":[",(unsigned long long)bytes);
    for(U i=0;i<4;i++){
        printf("%s[",i?",":"");
        for(U j=0;j<4;j++)printf("%s%llu",j?",":"",(unsigned long long)hist[4*i+j]);
        printf("]");
    }
    printf("],\"seconds\":%.6f}\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
