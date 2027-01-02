// Bounded exact enumeration of labelled site permutations under two grammars.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_set>
using Perm = std::array<uint8_t,60>;
struct Hash {
    size_t operator()(const Perm& p) const {
        uint64_t h=1469598103934665603ULL;
        for (auto x:p) { h^=x; h*=1099511628211ULL; }
        return h;
    }
};
std::array<Perm,16> moves;
std::array<uint8_t,256> allow;
std::array<std::unordered_set<uint32_t>,8> patterns;
std::array<bool,8> lengths{};
using Clock=std::chrono::steady_clock;
double seconds(Clock::time_point t) {
    return std::chrono::duration<double>(Clock::now()-t).count();
}
void run(int depth,bool rewrite) {
    auto begin=Clock::now();
    std::unordered_set<Perm,Hash> seen;
    std::array<uint64_t,8> paths{}, fresh{};
    uint64_t pruned=0;
    auto visit=[&](auto&& self,const Perm& p,int d,int last,uint32_t code)->void {
        ++paths[d];
        if (seen.insert(p).second) ++fresh[d];
        if (d==depth) return;
        // Fix the first turn to 0 in both runs.
        for (int m=0;m<16;++m) {
            if ((d==0 && m!=0) || (d>0 && !allow[16*last+m])) continue;
            uint32_t next=((code<<4)|m)&0x0fffffff;
            bool reject=false;
            if (rewrite) for (int k=2;k<=7 && k<=d+1;++k)
                if (lengths[k] && patterns[k].count(next & ((1u<<(4*k))-1))) {
                    reject=true; break;
                }
            if (reject) { ++pruned; continue; }
            Perm q;
            for (int j=0;j<60;++j) q[j]=p[moves[m][j]];
            self(self,q,d+1,m,next);
        }
    };
    Perm id; for(int i=0;i<60;++i) id[i]=i;
    visit(visit,id,0,-1,0);
    std::cout << "{\"seconds\":" << seconds(begin) << ",\"pruned_extensions\":" << pruned << ",\"paths\":[";
    for(int i=0;i<=depth;++i) std::cout << (i?",":"") << paths[i];
    std::cout << "],\"new_permutations\":[";
    for(int i=0;i<=depth;++i) std::cout << (i?",":"") << fresh[i];
    std::cout << "],\"total_permutations\":" << seen.size() << "}";
}
int main(int argc,char**argv) {
    if(argc!=4) return 2;
    std::ifstream m(argv[1],std::ios::binary), p(argv[2]);
    m.read(reinterpret_cast<char*>(moves.data()),sizeof(moves));
    m.read(reinterpret_cast<char*>(allow.data()),sizeof(allow));
    if(!m || !p) return 3;
    std::string s;
    while(p>>s) {
        if(s.size()<2 || s.size()>7) return 4;
        lengths[s.size()]=true;
        patterns[s.size()].insert(std::stoul(s,nullptr,16));
    }
    int depth=std::stoi(argv[3]); if(depth<1 || depth>7) return 5;
    std::cout << "{\"normal\":"; run(depth,false);
    std::cout << ",\"rewritten\":"; run(depth,true);
    std::cout << "}\n";
}
