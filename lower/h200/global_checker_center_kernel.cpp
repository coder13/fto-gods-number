// Enumerate labelled centre-only actions of length <=12 using 6+6 joins.
// Input is built and independently checked by global_checker_center_kernel.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int C=11520,M=16;
uint16_t cm[C][M];
uint8_t ep[M][12],ap[M][12],bp[M][12],allowed[M][M];
int startc;
uint64_t colourA,colourB;
template<class T> void readin(T& x){cin.read((char*)&x,sizeof(x));if(!cin)throw runtime_error("input");}
uint64_t image(uint64_t x,const uint8_t* p){
    uint64_t y=0;
    for(int i=0;i<12;i++)y|=((x>>(4*p[i]))&15)<<(4*i);
    return y;
}
uint64_t inv(uint64_t x){
    uint64_t y=0;
    for(int i=0;i<12;i++)y|=uint64_t(i)<<(4*((x>>(4*i))&15));
    return y;
}
uint64_t compose(uint64_t x,uint64_t y){
    uint64_t z=0;
    for(int i=0;i<12;i++)z|=((x>>(4*((y>>(4*i))&15)))&15)<<(4*i);
    return z;
}
constexpr uint64_t id=0xba9876543210ULL;
struct Half {uint64_t projection,a,b;uint32_t word;uint8_t depth;};
struct Action {
    uint64_t a,b;
    bool operator==(const Action& x)const{return a==x.a&&b==x.b;}
};
struct Hash {
    size_t operator()(Action x)const{
        uint64_t h=x.a*0x9e3779b97f4a7c15ULL ^ x.b;
        h^=h>>30;h*=0xbf58476d1ce4e5b9ULL;h^=h>>27;return h^(h>>31);
    }
};
struct Witness {uint32_t u,v;uint8_t du,dv;};
vector<Half> halves;
void walk(int c,uint64_t e,uint64_t a,uint64_t b,uint32_t word,int depth,int last) {
    halves.push_back({(uint64_t(c)<<48)|e,a,b,word,uint8_t(depth)});
    if(depth==6)return;
    for(int m=0;m<M;m++)if(last==M||allowed[last][m])
        walk(cm[c][m],image(e,ep[m]),image(a,ap[m]),image(b,bp[m]),
             word|(uint32_t(m)<<(4*depth)),depth+1,m);
}
int main(int argc,char** argv){
    readin(cm);readin(ep);readin(ap);readin(bp);readin(allowed);readin(startc);
    readin(colourA);readin(colourB);
    halves.reserve(5500000);walk(startc,id,id,id,0,0,M);
    sort(halves.begin(),halves.end(),[](const Half& a,const Half& b){
        if(a.projection!=b.projection)return a.projection<b.projection;
        if(a.depth!=b.depth)return a.depth<b.depth;
        return a.word<b.word;
    });
    uint64_t buckets=0,pairs=0,maxBucket=0;
    unordered_map<Action,Witness,Hash> actions;
    constexpr size_t cap=2000000;
    for(size_t i=0;i<halves.size();) {
        size_t j=i+1;while(j<halves.size()&&halves[j].projection==halves[i].projection)j++;
        buckets++;maxBucket=max(maxBucket,uint64_t(j-i));
        for(size_t u=i;u<j;u++)for(size_t v=i;v<j;v++)if(u!=v){
            pairs++;
            auto x=halves[u],y=halves[v];
            Action k{compose(x.a,inv(y.a)),compose(x.b,inv(y.b))};
            if(k.a==id&&k.b==id)continue;
            Witness w{x.word,y.word,x.depth,y.depth};
            auto it=actions.find(k);
            if(it==actions.end()) {
                if(actions.size()>=cap)throw runtime_error("action limit");
                actions.emplace(k,w);
            } else if(w.du+w.dv<it->second.du+it->second.dv)it->second=w;
        }
        i=j;
    }
    array<uint64_t,13> hist{};
    array<int,13> maxSupport{},maxA{},maxB{};
    unordered_map<Action,uint8_t,Hash> colours;
    colours.emplace(Action{colourA,colourB},0);
    vector<pair<Action,Witness>> sample;
    for(auto item:actions){
        int d=item.second.du+item.second.dv;hist[d]++;sample.push_back(item);
        int a=0,b=0;
        for(int j=0;j<12;j++){
            a+=((item.first.a>>(4*j))&15)!=j;
            b+=((item.first.b>>(4*j))&15)!=j;
        }
        maxSupport[d]=max(maxSupport[d],a+b);
        maxA[d]=max(maxA[d],a);maxB[d]=max(maxB[d],b);
        Action c{compose(colourA,item.first.a),compose(colourB,item.first.b)};
        auto [it,inserted]=colours.emplace(c,d);
        if(!inserted && d<it->second)it->second=d;
    }
    array<uint64_t,13> colourHist{};
    for(auto item:colours)colourHist[item.second]++;
    // Exact membership in the restricted one/two-loop inventory.
    vector<pair<Action,int>> reverse;
    for(auto item:actions)reverse.push_back({{inv(item.first.a),inv(item.first.b)},
                                           item.second.du+item.second.dv});
    auto reachable=[&](Action target) {
        if(colours.count(target))return true;
        for(auto [r,d]:reverse){
            Action prev{compose(target.a,r.a),compose(target.b,r.b)};
            auto it=colours.find(prev);
            if(it!=colours.end() && int(it->second)+d<=23)return true;
        }
        return false;
    };
    mt19937 rng(231710);
    int controls=0;
    for(int i=0;i<128;i++) {
        auto [a,da]=sample[rng()%sample.size()];
        auto [b,db]=sample[rng()%sample.size()];
        if(da.du+da.dv+db.du+db.dv>23){--i;continue;}
        Action t{compose(compose(colourA,a.a),b.a),compose(compose(colourB,a.b),b.b)};
        if(!reachable(t))throw runtime_error("two-loop control");
        controls++;
    }
    int hits=0;
    constexpr int trials=1024;
    for(int i=0;i<trials;i++) {
        auto randomColour=[&]() {
            array<int,12> c{};
            for(int j=0;j<12;j++)c[j]=j/3;
            shuffle(c.begin(),c.end(),rng);
            uint64_t out=0;for(int j=0;j<12;j++)out|=uint64_t(c[j])<<(4*j);
            return out;
        };
        Action t{randomColour(),randomColour()};
        hits+=reachable(t);
    }
    auto mix=[](uint64_t x){
        x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;
        x*=0x94d049bb133111ebULL;return x^(x>>31);
    };
    sort(sample.begin(),sample.end(),[&](auto x,auto y){
        int a=x.second.du+x.second.dv,b=y.second.du+y.second.dv;
        if(a!=b)return a<b;
        auto hx=mix(x.first.a ^ mix(x.first.b)),hy=mix(y.first.a ^ mix(y.first.b));
        if(hx!=hy)return hx<hy;
        return x.first.a!=y.first.a?x.first.a<y.first.a:x.first.b<y.first.b;
    });
    if(argc==2) {
        ofstream out(argv[1],ios::binary);
        for(auto [a,w]:sample) {
            out.write((char*)&a.a,8);out.write((char*)&a.b,8);
            out.write((char*)&w.u,4);out.write((char*)&w.v,4);
            out.write((char*)&w.du,1);out.write((char*)&w.dv,1);
        }
        if(!out)throw runtime_error("dump");
    }
    cout<<"{\"half_paths\":"<<halves.size()<<",\"projection_buckets\":"<<buckets
        <<",\"ordered_matching_pairs\":"<<pairs<<",\"max_bucket\":"<<maxBucket
        <<",\"nonidentity_actions\":"<<actions.size()<<",\"by_min_length\":[";
    for(int i=0;i<=12;i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"],\"distinct_solved_colours\":"<<colours.size()<<",\"colour_by_min_length\":[";
    for(int i=0;i<=12;i++){if(i)cout<<",";cout<<colourHist[i];}
    cout<<"],\"max_support\":[";
    for(int i=0;i<=12;i++){if(i)cout<<",";cout<<maxSupport[i];}
    cout<<"],\"max_support_a\":[";
    for(int i=0;i<=12;i++){if(i)cout<<",";cout<<maxA[i];}
    cout<<"],\"max_support_b\":[";
    for(int i=0;i<=12;i++){if(i)cout<<",";cout<<maxB[i];}
    cout<<"],\"two_loop_sample_hits\":"<<hits<<",\"two_loop_sample_trials\":"<<trials
        <<",\"two_loop_controls\":"<<controls<<",\"pure_three\":[";
    bool firstPure=true;
    auto is3=[](uint64_t x){int n=0;for(int j=0;j<12;j++)n+=((x>>(4*j))&15)!=j;return n==3;};
    for(auto [a,w]:sample) {
        if(!((a.a==id&&is3(a.b))||(a.b==id&&is3(a.a))))continue;
        if(!firstPure)cout<<",";firstPure=false;
        cout<<"["<<a.a<<","<<a.b<<","<<w.u<<","<<int(w.du)<<","<<w.v<<","<<int(w.dv)<<"]";
    }
    cout<<"],\"samples\":[";
    // Deterministic samples from each length, including both inverse directions.
    array<int,13> taken{};
    bool first=true;
    for(auto [a,w]:sample) {
        int d=w.du+w.dv;if(taken[d]++>=32)continue;
        if(!first)cout<<",";first=false;
        cout<<"["<<a.a<<","<<a.b<<","<<w.u<<","<<int(w.du)<<","<<w.v<<","<<int(w.dv)<<"]";
    }
    cout<<"]}\n";
}
