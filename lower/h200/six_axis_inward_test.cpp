// Check the boundary under real turn renamings with arbitrary changing
// frames. No graph allocation or search required. See six_axis_inward_test.py.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main retained_half_main
#include "six_half_sample.cpp"
#undef main
#pragma clang diagnostic pop
#include "six_axis_join.hpp"
#include "six_axis_joint.hpp"
#include "six_axis_inward.hpp"
#include <set>
namespace axisjoin {
std::array<S,24> rotations;
using Frame=std::array<B,16>;
using Word=std::array<B,4>;
bool standard(Word& w,U n){
    for(U j=1;j<n;j++){
        if(axis(w[j-1])!=axis(w[j]))continue;
        if(j>1&&axis(w[j-2])==axis(w[j]))return false;
        B a=w[j-1]&7,b=w[j]&7;
        if(a==b)return false;
        if(a>b)std::swap(w[j-1],w[j]);
    }
    return true;
}
void test(U seed,U n,B blocked){
    std::set<Word> expected,actual;
    for(U w=0;w<(1u<<(4*(n+1)));w++){
        Word v{};
        for(U j=0;j<=n;j++)v[j]=(w>>(4*j))&15;
        if(axis(v[0])!=blocked&&standard(v,n+1))expected.insert(v);
    }
    Layer shell(1);
    inwardcut::active=&shell;
    inwardcut::bounds.resize(1);
    iota(inwardcut::bounds[0].begin(),inwardcut::bounds[0].end(),0);
    U tried=0;
    for(U w=0;w<(1u<<(4*n));w++){
        Route r;r.n=2;
        Frame frame{};
        iota(frame.begin(),frame.end(),0);
        U state=seed;
        Word v{};
        bool valid=true,prior=false;
        for(U j=0;j<=n;j++){
            B m=j<n?((w>>(4*j))&15):16;
            state=state*1664525u+m*1013904223u+12345u;
            S g=rotations[(state>>7)%24]+G*((state>>19)%4);
            A a={0,g,m};
            if(j<n){
                if(!j&&axis(m)==blocked)valid=false;
                if(j){
                    auto s=halfprune::boundary(graph,r.links[r.n-1],a);
                    if(s==halfprune::reject||(prior&&s==halfprune::pair))valid=false;
                    prior=s==halfprune::pair;
                }
                v[j]=frame[m];
            }
            r.links[r.n++]=a;
            Frame next{};
            for(B i=0;i<16;i++)next[turn(g,i)]=frame[i];
            frame=next;
        }
        if(!valid)continue;
        auto [lo,hi]=inwardcut::excluded(shell,r);
        for(U mask=0;mask<256;mask++){
            B i=inwardcut::classify(mask);
            if(i<lo||i>=hi)continue;
            bool justified=false;
            for(B f=0;f<8;f++)if(mask>>f&1)
                justified|=axis(frame[f])==axis(v[n-1])&&
                    ((frame[f]&7)==(v[n-1]&7)||prior||
                     (r.links[n+1].m&7)>halfprune::opposite[r.links[n+1].m&7]);
            check(justified,"unauthorized mask rejection");
        }
        for(B f=0;f<16;f++){
            tried++;
            B i=inwardcut::classify(1u<<(f&7));
            if(lo<=i&&i<hi)continue;
            Word q=v;q[n]=frame[f];
            check(standard(q,n+1),"uncancelled repeat");
            check(actual.insert(q).second,"duplicated order");
        }
    }
    check(actual==expected,"lost normal words");
    if(seed==1&&!blocked)cout<<"stream "<<n<<" single inward trials "<<tried<<" retained "<<actual.size()<<endl;
    inwardcut::active=nullptr;
}
void tests(){
    for(auto& g:rotations){
        cin>>g;check(g<G,"action number");
        for(auto& m:graph.undoMove[g]){
            U i;cin>>i;check(cin.good()&&i<16,"bad conjugation");m=i;
        }
    }
    for(U seed:{1u,42u,327u,405685u})for(B b=0;b<4;b++)for(U n=1;n<=3;n++)test(seed,n,b);
}
}
int main(){axisjoin::tests();}
