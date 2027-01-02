// Exact distances for the positions of ten labelled edges, ignoring other pieces.
#include <array>
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using E=std::array<int,10>;
using S=std::array<uint8_t,60>;
constexpr int N=239500800; // 12P10
int rank10(const E& e) {
    int used=0,r=0;
    for(int i=0;i<10;i++) {
        int x=e[i];
        r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));
        used|=1<<x;
    }
    return r;
}
E decode10(int r) {
    E e;int digits[10];
    for(int i=9;i>=0;i--){digits[i]=r%(12-i);r/=12-i;}
    int available=4095;
    for(int i=0;i<10;i++) {
        int bits=available;
        for(int j=0;j<digits[i];j++)bits&=bits-1;
        int x=__builtin_ctz(unsigned(bits));e[i]=x;available^=1<<x;
    }
    return e;
}
std::vector<S> read_states(const char* p) {
    std::ifstream f(p,std::ios::binary|std::ios::ate);
    if(!f || f.tellg()%60)throw std::runtime_error("states");
    auto n=f.tellg()/60;std::vector<S> out(n);f.seekg(0);
    if(!f.read((char*)out.data(),n*60))throw std::runtime_error("read");
    return out;
}
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    auto ms=read_states(argv[1]),fs=read_states(argv[2]);
    if(ms.size()!=16||fs.size()!=12)return 3;
    int trans[16][12];
    for(int m=0;m<16;m++)for(int j=0;j<12;j++) {
        int old=int(ms[m][24+j])-24;
        if(old<0||old>=12)throw std::runtime_error("edge move");
        trans[m][old]=j;
    }
    auto start=std::chrono::steady_clock::now();
    std::vector<uint8_t> dist(N,255);
    std::vector<uint32_t> queue;queue.reserve(N);
    for(auto f:fs) {
        E e;e.fill(-1);
        for(int j=0;j<12;j++) {
            int label=int(f[24+j])-24;
            if(label<0||label>=12)throw std::runtime_error("edge goal");
            if(label<10)e[label]=j;
        }
        for(int x:e)if(x<0)throw std::runtime_error("missing edge");
        int r=rank10(e);
        if(dist[r]==255){dist[r]=0;queue.push_back(r);}
    }
    int diameter=0;
    for(size_t head=0;head<queue.size();head++) {
        int r=queue[head];E e=decode10(r);
        if(rank10(e)!=r)throw std::runtime_error("rank inverse");
        int d=dist[r]+1;
        for(int m=0;m<16;m++) {
            E next;
            for(int j=0;j<10;j++)next[j]=trans[m][e[j]];
            int k=rank10(next);
            if(dist[k]==255){dist[k]=d;diameter=std::max(diameter,d);queue.push_back(k);}
        }
    }
    if(queue.size()!=N)throw std::runtime_error("disconnected projection");
    // Check every edge for Bellman consistency and every non-goal for a descent.
    for(int r=0;r<N;r++) {
        E e=decode10(r);bool descent=dist[r]==0;
        for(int m=0;m<16;m++) {
            E next;for(int j=0;j<10;j++)next[j]=trans[m][e[j]];
            int d=dist[rank10(next)];
            if(d+1<dist[r])throw std::runtime_error("Bellman");
            descent|=d+1==dist[r];
        }
        if(!descent)throw std::runtime_error("no descent");
    }
    std::ofstream out(argv[3],std::ios::binary);
    out.write((char*)dist.data(),dist.size());
    if(!out)throw std::runtime_error("write");
    std::cout<<"{\"states\":"<<queue.size()<<",\"diameter\":"<<diameter
      <<",\"bellman_edges\":"<<uint64_t(N)*16<<",\"seconds\":"
      <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
