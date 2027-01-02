// Enumerate corner-only visible actions from a 6+6 projected join.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int C=11520,M=16;
uint16_t cm[C][M];
uint8_t ep[M][12],ap[M][12],bp[M][12],allowed[M][M];
uint64_t ca,cb;
int startc;
template<class T> void readin(T& x){cin.read((char*)&x,sizeof(x));if(!cin)throw runtime_error("input");}
uint64_t image(uint64_t x,const uint8_t* p,int bits){
    uint64_t y=0, mask=(1ULL<<bits)-1;
    for(int i=0;i<12;i++)y|=((x>>(bits*p[i]))&mask)<<(bits*i);
    return y;
}
constexpr uint64_t id=0xba9876543210ULL;
struct Half{uint64_t e,a,b;uint32_t word;uint16_t c;uint8_t depth;};
struct Witness{uint32_t u=0,v=0;int du=99,dv=0,m=0,n=0;};
vector<Half> halves;
void walk(int c,uint64_t e,uint64_t a,uint64_t b,uint32_t w,int d,int last){
    halves.push_back({e,a,b,w,uint16_t(c),uint8_t(d)});
    if(d==6)return;
    for(int m=0;m<M;m++)if(last==M||allowed[last][m])
        walk(cm[c][m],image(e,ep[m],4),image(a,ap[m],2),image(b,bp[m],2),
             w|(uint32_t(m)<<(4*d)),d+1,m);
}
int main(){
    readin(cm);readin(ep);readin(ap);readin(bp);readin(allowed);readin(startc);readin(ca);readin(cb);
    halves.reserve(6500000);walk(startc,id,ca,cb,0,0,M);
    auto less=[](const Half& x,const Half& y){
        if(x.e!=y.e)return x.e<y.e;
        if(x.a!=y.a)return x.a<y.a;
        return x.b<y.b;
    };
    auto same=[](const Half& x,const Half& y){return x.e==y.e&&x.a==y.a&&x.b==y.b;};
    sort(halves.begin(),halves.end(),less);
    array<Witness,C> best{};
    uint64_t pairs=0;
    for(auto x:halves)for(int m=0;m<M;m++)for(int n=0;n<M;n++){
        if(!allowed[m][n])continue;
        Half mid{image(x.e,ep[m],4),image(x.a,ap[m],2),image(x.b,bp[m],2)};
        Half t{image(mid.e,ep[n],4),image(mid.a,ap[n],2),image(mid.b,bp[n],2)};
        auto it=lower_bound(halves.begin(),halves.end(),t,less);
        for(;it!=halves.end()&&same(*it,t);it++){
            auto y=*it;pairs++;
            int c=cm[cm[x.c][m]][n];
            for(int k=y.depth-1;k>=0;k--)c=cm[c][((y.word>>(4*k))&15)^8];
            if(x.depth+2+y.depth<best[c].du+2+best[c].dv)
                best[c]={x.word,y.word,x.depth,y.depth,m,n};
        }
    }
    cout<<"{\"halves\":"<<halves.size()<<",\"pairs\":"<<pairs<<",\"rows\":[";
    bool first=true;
    for(int c=0;c<C;c++)if(best[c].du<99){
        auto w=best[c];if(!first)cout<<",";first=false;
        cout<<"["<<c<<","<<w.u<<","<<w.du<<","<<w.v<<","<<w.dv<<","<<w.m<<","<<w.n<<"]";
    }
    cout<<"]}\n";
}
