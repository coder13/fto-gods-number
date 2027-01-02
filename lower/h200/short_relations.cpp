// Exact short-word relation discovery. The hash only indexes candidates;
// a collision is checked against the complete 60-site permutation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using P = std::array<uint8_t,60>;
P moves[16], identity;
uint8_t allowed[256];
std::unordered_map<uint64_t,uint64_t> seen;
std::unordered_set<uint32_t> forbidden[7];
int order[16], limit_depth;
uint64_t hash_perm(const P &p) {
    uint64_t h=0x9e3779b97f4a7c15ULL;
    for (int i=0;i<60;i+=4) {
        uint32_t x; std::memcpy(&x,p.data()+i,4);
        h=(h^x)*0x100000001b3ULL;
    }
    return h;
}
P apply_move_perm(P p,int m) {
    P q; for(int i=0;i<60;++i) q[i]=p[moves[m][i]]; return q;
}
// Word moves occupy low nibbles in chronological order, length above bit 32.
P replay(uint64_t w) {
    P p=identity;
    for(unsigned i=0;i<(w>>32);++i) p=apply_move_perm(p,(w>>(4*i))&15);
    return p;
}
void print_word(uint64_t w) {
    const char *digits="0123456789abcdef";
    if (!(w>>32)) { std::cout<<'-'; return; }
    for(unsigned i=0;i<(w>>32);++i) std::cout<<digits[(w>>(4*i))&15];
}
void visit(const P &p,uint32_t word,int n,int target,int last) {
    if(n==target) {
        uint64_t code=uint64_t(word)|(uint64_t(n)<<32), h=hash_perm(p);
        auto result=seen.emplace(h,code);
        if(!result.second) {
            uint64_t old=result.first->second;
            if(replay(old)!=p) throw std::runtime_error("hash collision; abort");
            if(n>=3) {
                forbidden[n].insert(word);
                print_word(code); std::cout<<' '; print_word(old); std::cout<<'\n';
            }
        }
        return;
    }
    for(int m:order) {
        if(n && !allowed[last*16+m]) continue;
        uint32_t w=word|(uint32_t(m)<<(4*n));
        int len=n+1;
        bool bad=false;
        for(int k=3;k<len;++k) {
            uint32_t suffix=(w>>(4*(len-k)))&((uint32_t(1)<<(4*k))-1);
            if(forbidden[k].count(suffix)) {bad=true;break;}
        }
        if(!bad) visit(apply_move_perm(p,m),w,len,target,m);
    }
}
int main() {
    int depth; std::cin>>depth;
    if(depth<3||depth>6) return 2;
    for(int i=0;i<60;++i) identity[i]=i;
    for(auto &m:moves) for(auto &v:m) {int x;std::cin>>x;v=x;}
    for(auto &v:allowed) {int x;std::cin>>x;v=x;}
    if(!std::cin) return 2;
    for(int i=0;i<16;++i) order[i]=i;
    std::sort(order,order+16,[](int a,int b) {
        return (a%8)*2+a/8 < (b%8)*2+b/8;
    });
    seen.emplace(hash_perm(identity),0);
    for(int d=1;d<=depth;++d) {
        visit(identity,0,0,d,0);
        std::cerr<<"depth "<<d<<" canonical "<<seen.size()
                 <<" new rules "<<forbidden[d].size()<<'\n';
    }
}
