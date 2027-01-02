// Construct short center-pair witnesses fixing all edges, allowing corners to move.
// Input: half depth, solved 4-bit center colours, 16 maps for edge/A/B,
// then the 16x16 trace grammar. Output: cheapest selected witness per colour pair.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr uint64_t id=0xba9876543210ULL;
uint64_t tr[3][16],sol[2];
int depth,allow[16][16],include66;
uint64_t mix(uint64_t x) {
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);
}
uint64_t image(uint64_t x,uint64_t p) {
    uint64_t y=0;for(int i=0;i<12;i++)y|=((x>>(4*((p>>(4*i))&15)))&15)<<(4*i);
    return y;
}
uint64_t inverse(uint64_t p) {
    uint64_t y=0;for(int i=0;i<12;i++)y|=uint64_t(i)<<(4*((p>>(4*i))&15));return y;
}
uint32_t colour(uint64_t x,uint64_t p) {
    uint32_t y=0;for(int i=0;i<12;i++)y|=((x>>(4*((p>>(4*i))&15)))&15)<<(2*i);
    return y;
}
struct Half {uint64_t e,a,b;uint32_t w;uint8_t d;};
vector<Half> halves;
void walk(uint64_t e,uint64_t a,uint64_t b,uint32_t w,int d,int last) {
    halves.push_back({e,a,b,w,uint8_t(d)});
    if(d==depth)return;
    for(int m=0;m<16;m++)if(last==16||allow[last][m])
        walk(image(e,tr[0][m]),image(a,tr[1][m]),image(b,tr[2][m]),
             w|(uint32_t(m)<<(4*d)),d+1,m);
}
struct Witness {uint32_t u,v;uint8_t du,dv;};
int main(int argc,char**argv) {
    if(argc!=2||!(cin>>depth)||depth<1||depth>6)return 2;
    for(auto& x:sol)if(!(cin>>x))return 3;
    for(auto& row:tr)for(auto& x:row)if(!(cin>>x))return 3;
    for(auto& row:allow)for(int& x:row)if(!(cin>>x))return 3;
    if(!(cin>>include66))return 3;
    walk(id,id,id,0,0,16);
    sort(halves.begin(),halves.end(),[](const Half& a,const Half& b){
        if(a.e!=b.e)return a.e<b.e;
        if(a.d!=b.d)return a.d<b.d;
        return a.w<b.w;
    });
    uint64_t pairs=0,buckets=0,maxbucket=0;
    for(size_t i=0;i<halves.size();) {
        size_t j=i+1;while(j<halves.size()&&halves[j].e==halves[i].e)j++;
        uint64_t n=j-i, outer=0;
        for(size_t t=i;t<j;t++)outer+=halves[t].d<6;
        // At depth 6 retain 5+6 and 6+5, omitting 6+6.
        bool take66=include66>0 && mix(halves[i].e)%include66==0;
        pairs+=n*(n-1)-(take66?0:(n-outer)*(n-outer-1));
        buckets++;maxbucket=max(maxbucket,n);i=j;
    }
    // Bound the pilot's resource use before allocating a large colour table.
    if(pairs>500000000) {
        cout<<"{\"aborted\":true,\"pairs\":"<<pairs<<",\"halves\":"<<halves.size()<<"}\n";
        return 0;
    }
    unordered_map<uint64_t,Witness> best;
    best[uint64_t(colour(sol[0],id))|(uint64_t(colour(sol[1],id))<<24)]={0,0,0,0};
    for(size_t i=0;i<halves.size();) {
        size_t j=i+1;while(j<halves.size()&&halves[j].e==halves[i].e)j++;
        for(size_t l=i;l<j;l++)for(size_t r=i;r<j;r++)if(l!=r) {
            auto x=halves[l],y=halves[r];
            if(x.d==6 && y.d==6 && !(include66>0 && mix(x.e)%include66==0))continue;
            uint64_t a=image(x.a,inverse(y.a)),b=image(x.b,inverse(y.b));
            uint64_t key=colour(sol[0],a)|(uint64_t(colour(sol[1],b))<<24);
            Witness w{x.w,y.w,x.d,y.d};
            auto [it,ok]=best.emplace(key,w);
            if(!ok&&w.du+w.dv<it->second.du+it->second.dv)it->second=w;
            if(ok && best.size()>30000000)throw runtime_error("distinct limit");
        }
        i=j;
    }
    array<uint64_t,13> hist{};
    ofstream out(argv[1],ios::binary);if(!out)return 4;
    for(auto [key,w]:best) {
        uint64_t e=id,a=id,b=id;
        auto apply=[&](int m) {
            e=image(e,tr[0][m]);a=image(a,tr[1][m]);b=image(b,tr[2][m]);
        };
        for(int i=0;i<w.du;i++)apply((w.u>>(4*i))&15);
        for(int i=w.dv-1;i>=0;i--)apply(((w.v>>(4*i))&15)^8);
        uint64_t actual=colour(sol[0],a)|(uint64_t(colour(sol[1],b))<<24);
        if(e!=id || actual!=key)throw runtime_error("physical replay");
        hist[w.du+w.dv]++;
        out.write((char*)&key,8);out.write((char*)&w.u,4);out.write((char*)&w.v,4);
        out.write((char*)&w.du,1);out.write((char*)&w.dv,1);
    }
    if(!out)return 5;
    cout<<"{\"aborted\":false,\"halves\":"<<halves.size()<<",\"buckets\":"<<buckets
        <<",\"ordered_pairs\":"<<pairs<<",\"max_bucket\":"<<maxbucket
        <<",\"distinct\":"<<best.size()<<",\"hist\":[";
    for(int i=0;i<=2*depth;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
