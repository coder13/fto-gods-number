// Exact union of packed two-bit ledgers. Each input may contain any subset.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <stdexcept>
#include <vector>
#include <zlib.h>
using B=uint8_t;using L=uint64_t;
constexpr size_t BLOCK=1<<20;
int main(int argc,char**argv)try{
    if(argc<4)throw std::runtime_error("output.gz input.gz input.gz [...]");
    auto t=std::chrono::steady_clock::now();
    static std::array<std::array<B,256>,256> lut{};
    static std::array<std::array<unsigned,4>,256> counts{};
    for(unsigned a=0;a<256;a++){
        for(unsigned j=0;j<4;j++)counts[a][(a>>(2*j))&3]++;
        for(unsigned b=0;b<256;b++)for(unsigned j=0;j<4;j++){
            unsigned x=(a>>(2*j))&3,y=(b>>(2*j))&3;
            lut[a][b]|=std::max(x,y)<<(2*j);
        }
    }
    std::vector<gzFile> in;
    for(int i=2;i<argc;i++){auto f=gzopen(argv[i],"rb");if(!f)throw std::runtime_error("open input");in.push_back(f);}
    auto out=gzopen(argv[1],"wb1");if(!out)throw std::runtime_error("open output");
    std::vector<B> acc(BLOCK),buf(BLOCK);
    std::array<L,4> hist{};L bytes=0;
    for(;;){
        int n=gzread(in[0],acc.data(),BLOCK);if(n<0)throw std::runtime_error("read");
        for(size_t j=1;j<in.size();j++){
            int m=gzread(in[j],buf.data(),BLOCK);
            if(m!=n)throw std::runtime_error("length mismatch");
            for(int k=0;k<n;k++)acc[k]=lut[acc[k]][buf[k]];
        }
        if(!n)break;
        bytes+=n;
        for(int k=0;k<n;k++)for(unsigned j=0;j<4;j++)hist[j]+=counts[acc[k]][j];
        if(gzwrite(out,acc.data(),n)!=n)throw std::runtime_error("write");
    }
    if(bytes!=1064448000ULL)throw std::runtime_error("size");
    for(auto f:in)if(gzclose(f)!=Z_OK)throw std::runtime_error("close input");
    if(gzclose(out)!=Z_OK)throw std::runtime_error("close output");
    printf("{\"bytes\":%llu,\"inputs\":%zu,\"hist\":[%llu,%llu,%llu,%llu],\"seconds\":%.6f}\n",
        (unsigned long long)bytes,in.size(),(unsigned long long)hist[0],(unsigned long long)hist[1],
        (unsigned long long)hist[2],(unsigned long long)hist[3],
        std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count());
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
