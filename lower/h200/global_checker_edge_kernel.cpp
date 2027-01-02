// Find <=12-turn pure edge three-cycles on visible states by a 6+6 join.
// Input: corner transition table, edge and center site maps, allowed moves,
// solved corner rank, and solved center colour codes (2 bits per site).
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int C=11520,M=16;
uint16_t cm[C][M];
uint8_t ep[M][12],ap[M][12],bp[M][12],allowed[M][M];
uint64_t ca,cb;
int startc;
template<class T> void readin(T& x){cin.read((char*)&x,sizeof(x));if(!cin)throw runtime_error("input");}
uint64_t image4(uint64_t x,const uint8_t* p){
    uint64_t y=0;
    for(int i=0;i<12;i++)y|=((x>>(4*p[i]))&15)<<(4*i);
    return y;
}
uint64_t image2(uint64_t x,const uint8_t* p){
    uint64_t y=0;
    for(int i=0;i<12;i++)y|=((x>>(2*p[i]))&3)<<(2*i);
    return y;
}
uint64_t inv4(uint64_t x){
    uint64_t y=0;
    for(int i=0;i<12;i++)y|=uint64_t(i)<<(4*((x>>(4*i))&15));
    return y;
}
uint64_t mul4(uint64_t x,uint64_t y){
    uint64_t z=0;
    for(int i=0;i<12;i++)z|=((x>>(4*((y>>(4*i))&15)))&15)<<(4*i);
    return z;
}
constexpr uint64_t id=0xba9876543210ULL;
struct Half{uint64_t a,b,e;uint32_t word;uint16_t c;uint8_t depth;};
struct Witness{uint32_t u,v;int du,dv;};
vector<Half> halves;
void walk(int c,uint64_t a,uint64_t b,uint64_t e,uint32_t w,int d,int last){
    halves.push_back({a,b,e,w,uint16_t(c),uint8_t(d)});
    if(d==6)return;
    for(int m=0;m<M;m++)if(last==M||allowed[last][m])
        walk(cm[c][m],image2(a,ap[m]),image2(b,bp[m]),image4(e,ep[m]),
             w|(uint32_t(m)<<(4*d)),d+1,m);
}
int main(){
    readin(cm);readin(ep);readin(ap);readin(bp);readin(allowed);readin(startc);readin(ca);readin(cb);
    halves.reserve(6500000);walk(startc,ca,cb,id,0,0,M);
    auto less=[](const Half& x,const Half& y){
        if(x.c!=y.c)return x.c<y.c;
        if(x.a!=y.a)return x.a<y.a;
        if(x.b!=y.b)return x.b<y.b;
        if(x.depth!=y.depth)return x.depth<y.depth;
        return x.word<y.word;
    };
    sort(halves.begin(),halves.end(),less);
    auto same=[](const Half& x,const Half& y){return x.c==y.c&&x.a==y.a&&x.b==y.b;};
    unordered_map<uint64_t,Witness> cycles;
    uint64_t buckets=0,pairs=0,maxbucket=0;
    for(size_t i=0;i<halves.size();){
        size_t j=i+1;while(j<halves.size()&&same(halves[i],halves[j]))j++;
        buckets++;maxbucket=max(maxbucket,uint64_t(j-i));
        // Repeated words may have the same edge action; retaining all is safe.
        for(size_t u=i;u<j;u++)for(size_t v=i;v<j;v++)if(u!=v){
            pairs++;
            auto x=halves[u],y=halves[v];
            uint64_t e=mul4(x.e,inv4(y.e));
            if(e==id)continue;
            Witness w{x.word,y.word,x.depth,y.depth};
            auto it=cycles.find(e);
            if(it==cycles.end()||w.du+w.dv<it->second.du+it->second.dv)cycles[e]=w;
        }
        i=j;
    }
    array<int,13> hist{};
    cout<<"{\"half_paths\":"<<halves.size()<<",\"buckets\":"<<buckets
        <<",\"matching_pairs\":"<<pairs<<",\"max_bucket\":"<<maxbucket<<",\"cycles\":[";
    bool first=true;
    for(auto [e,w]:cycles){
        if(!first)cout<<",";first=false;
        hist[w.du+w.dv]++;
        cout<<"["<<e<<","<<w.u<<","<<w.du<<","<<w.v<<","<<w.dv<<"]";
    }
    cout<<"],\"hist\":[";
    for(int i=0;i<13;i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"]}\n";
}
