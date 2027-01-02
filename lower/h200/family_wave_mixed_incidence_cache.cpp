// Factor cross-side coverage by (cell, checkerboard coordinate).
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
constexpr int W=K/64;
static_assert(W*64==K);
using Mask=array<L,W>;
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==5,"bodies complete keys output");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    vector<pair<P,cross::Match>> targets;
    ifstream keys(argv[3]);while(keys>>s){
        P key=parseBody(s);auto it=join.all.find(key);
        ck(it!=join.all.end(),"key");targets.emplace_back(key,it->second.m);
    }
    ck(keys.eof()&&!targets.empty(),"keys");
    set<pair<int,int>> unique;
    for(auto& [key,m]:targets){unique.emplace(m.first,m.v);unique.emplace(m.second,m.w);}
    cout<<"targets "<<targets.size()<<" unique_sides "<<unique.size()<<endl;
    if(getenv("WAVE_INCIDENCE_COUNT_ONLY"))return 0;
    auto t=Clock::now();
    vector<array<uint16_t,K>> frame(G);
    for(int g=0;g<G;g++){
        P p=inv(action[g].p),c=inv(action[g].c);array<bool,K> seen{};
        for(int i=0;i<K;i++){
            C x;for(int j=0;j<24;j++)x[j]=c[rows[i][p[j]]];
            int k=ledgers.rank(x);ck(!seen[k],"frame bijection");seen[k]=true;frame[g][i]=k;
        }
    }
    double frameMs=millis(t);
    map<pair<int,int>,Mask> cache;
    L evaluations=0,queries=0;
    auto get=[&](int cell,int v)->const Mask&{
        auto [it,fresh]=cache.try_emplace({cell,v});queries++;
        if(!fresh)return it->second;
        evaluations++;
        cross::Side side(cell,v,0);auto& bits=it->second;bits.fill(0);
        for(int i=0;i<K;i++){
            C c;for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
            int idx=ledgers.rank(c);bool yes=false;
            for(auto& src:side.src){
                Ball b=src.get(idx);
                if(metric[0].path[metric[0].walk(side.base,b.a)].n<=b.r){yes=true;break;}
            }
            if(yes)bits[i/64]|=L(1)<<(i%64);
        }
        return bits;
    };
    auto start=Clock::now();ofstream out(argv[4]);ck(bool(out),"output");
    L sumA=0,sumB=0,sumU=0;int complete=0;
    for(auto& [key,m]:targets){
        const auto& a=get(m.first,m.v);const auto& b=get(m.second,m.w);
        int na=0,nb=0,nu=0;
        for(int i=0;i<K;i++){
            int j=frame[m.g][i];bool x=(a[i/64]>>(i%64))&1,y=(b[j/64]>>(j%64))&1;
            na+=x;nb+=y;nu+=x||y;
        }
        sumA+=na;sumB+=nb;sumU+=nu;complete+=nu==K;
        out<<text(key)<<" "<<na<<" "<<nb<<" "<<nu<<"\n";
    }
    ck(bool(out),"write");
    cout<<"targets "<<targets.size()<<" side_queries "<<queries<<" unique_sides "<<evaluations
        <<" A "<<sumA<<" B "<<sumB<<" union "<<sumU<<" complete "<<complete
        <<" frame_ms "<<frameMs<<" incidence_ms "<<millis(start)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
