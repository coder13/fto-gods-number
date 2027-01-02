// Enumerate paths through depth four. Each arc can change frames,
// depending on the prefix and chosen move. Compare in one fixed frame.
#include "six_half_prune.hpp"
#include <iostream>
#include <set>
#include <numeric>
using namespace halfprune;
using sixhalf::U; using sixhalf::check;
Graph graph;
std::array<S,24> actions;
using Frame=std::array<B,16>;
template<size_t n> void test(U seed){
    std::set<U> expected,actual;
    std::array<U,8> allowed{};
    for(U w=0;w<(1u<<(4*n));w++){
        Frame frame;
        std::iota(frame.begin(),frame.end(),0);
        std::array<Link,n> path{};
        std::array<B,n> raw{};
        bool normal=true;
        U state=seed;
        for(U j=0;j<n;j++){
            B m=(w>>(4*j))&15;
            if(j){
                B a=path[j-1].m&7,b=m&7;
                if(a==b||(opposite[a]==b&&a>b))normal=false;
            }
            state=state*1664525u+m*1013904223u+12345u;
            S g=actions[(state>>7)%24];
            path[j]={j,S(g+G*((state>>17)%8)),m};
            raw[j]=frame[m];
            Frame next;
            for(B i=0;i<16;i++)next[graph.undoMove[g][i]^8]=frame[i];
            frame=next;
        }
        if(normal)expected.insert(w);
        B mask=forbidden(graph,path);
        if(mask==255)continue;
        B actualMask=1u<<(raw[0]&7);
        for(U j=1;j<n;j++){
            B a=raw[j-1]&7,b=raw[j]&7;
            check(a!=b,"same face");
            if(opposite[a]==b){
                check(j<2||((raw[j-2]&7)!=b),"triple run");
                if(j==1)actualMask|=1u<<b;
            }
        }
        check(actualMask==mask,"wrong inward mask");
        for(B i=0;i<8;i++)allowed[i]+=!(mask&(1u<<i));
        for(U j=1;j<n;j++){
            B a=raw[j-1]&7,b=raw[j]&7;
            if(opposite[a]==b&&a>b)std::swap(raw[j-1],raw[j]);
        }
        U word=0;
        for(U j=0;j<n;j++)word|=U(raw[j])<<(4*j);
        check(actual.insert(word).second,"duplicate fixed-frame word");
    }
    constexpr U all[]={0,16,208,2688,34752},per[]={0,14,180,2328,30096};
    check(actual==expected&&actual.size()==all[n],"wrong language");
    for(auto x:allowed)check(x==per[n],"wrong boundary count");
    if(seed==1)std::cout<<n<<" turns "<<actual.size()<<" with inward face "<<allowed[0]<<'\n';
}
int main(){
    for(auto& g:actions){
        std::cin>>g;check(g<G,"bad frame");
        for(auto& m:graph.undoMove[g]){
            U i;std::cin>>i;check(std::cin.good()&&i<16,"bad move");m=i;
        }
    }
    for(S g:actions)for(S h:actions)for(B m=0;m<16;m++){
        B v=inward(graph,{0,S(g+2*G),m},S(h+3*G));
        check(v==(graph.undoMove[h][graph.undoMove[g][m]^8]&7),"tie");
    }
    for(U seed:{1u,42u,334u,81199u}){
        test<1>(seed);test<2>(seed);test<3>(seed);test<4>(seed);
    }
}
