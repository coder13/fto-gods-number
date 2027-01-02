// Exact constructive cost in the restricted pure-center three-cycle language.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <utility>
#include <vector>
struct Cycle {int a,b,c,w;};
uint32_t apply(uint32_t s,Cycle m) {
    uint32_t a=(s>>(2*m.a))&3,b=(s>>(2*m.b))&3,c=(s>>(2*m.c))&3;
    uint32_t mask=(3u<<(2*m.a))|(3u<<(2*m.b))|(3u<<(2*m.c));
    return (s&~mask)|(b<<(2*m.a))|(c<<(2*m.b))|(a<<(2*m.c));
}
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    std::ifstream f(argv[1]);if(!f)return 3;
    auto start=std::chrono::steady_clock::now();
    std::cout<<"{\"sides\":[";
    for(int side=0;side<2;side++) {
        uint32_t goal;int n;f>>goal>>n;
        if(!f||n!=440)throw std::runtime_error("cycle count");
        std::vector<Cycle> moves(n);
        for(auto& m:moves) {
            f>>m.a>>m.b>>m.c>>m.w;
            if(!f||m.a<0||m.a>=12||m.b<0||m.b>=12||m.c<0||m.c>=12||
               m.a==m.b||m.b==m.c||m.a==m.c||m.w<1)throw std::runtime_error("cycle");
        }
        std::vector<uint16_t> dist(1<<24,65535);
        using Item=std::pair<uint16_t,uint32_t>;
        std::priority_queue<Item,std::vector<Item>,std::greater<Item>> q;
        dist[goal]=0;q.emplace(0,goal);uint64_t settled=0;
        std::array<uint64_t,256> hist{};
        while(!q.empty()) {
            auto [d,s]=q.top();q.pop();
            if(d!=dist[s])continue;
            ++settled;
            if(d>=hist.size())throw std::runtime_error("distance");
            ++hist[d];
            for(auto m:moves) {
                auto t=apply(s,m);int nd=d+m.w;
                if(nd<dist[t]){dist[t]=nd;q.emplace(nd,t);}
            }
        }
        if(settled!=369600)throw std::runtime_error("disconnected colors");
        if(side)std::cout<<",";
        std::cout<<"{\"states\":"<<settled<<",\"histogram\":{";
        bool first=true;
        for(size_t i=0;i<hist.size();i++)if(hist[i]) {
            if(!first)std::cout<<",";first=false;
            std::cout<<"\""<<i<<"\":"<<hist[i];
        }
        std::cout<<"}}";
    }
    std::cout<<"],\"seconds\":"
      <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
