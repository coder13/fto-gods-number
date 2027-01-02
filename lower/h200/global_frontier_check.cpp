// Compare the two coarse tests against unfiltered 0, 1 and 2-step
// normal extensions to the exact radius-nine table. Count every surviving
// extension, even if some endpoints agree in the projection.
#include "global_frontier_filter.hpp"
#include <memory>
#include <random>
using namespace frontier;
using Key=pair<U,U>;
struct Arc{U to;S g;const Shuffle* t;};
vector<array<Arc,16>> out(N);
array<array<B,16>,G> turn;
vector<U> children[16];
void prepareSteps(){
    for(U e=0;e<N;e++)for(auto a:incoming[e])out[a.from][a.m]={e,a.g,sh[a.m][a.g]};
    for(U m=0;m<16;m++){
        for(U g=0;g<G;g++){
            U matches=0;
            for(U j=0;j<16;j++){
                bool ok=true;
                for(U i=0;i<60;i++)ok&=moves[m][pos[g][i]]==pos[g][moves[j][i]];
                if(ok){turn[g][m]=j;matches++;}
            }
            check(matches==1,"conjugation");
        }
        for(U n=0;n<16;n++){
            bool commute=true;
            for(U i=0;i<60;i++)commute&=moves[m][moves[n][i]]==moves[n][moves[m][i]];
            if(m%8!=n%8 && (m%8<n%8 || !commute))children[m].push_back(n);
        }
        check(children[m].size()==12||children[m].size()==14,"normal children");
    }
}
Key stepKey(Key x,U m){
    auto a=out[x.first][m];
    return {a.to,transportKey(a.to,*a.t,x.second)};
}
struct Index{
    LayerIndex nine;
    vector<unique_ptr<Filter<9>>> ten=vector<unique_ptr<Filter<9>>>(N);
    vector<unique_ptr<Filter<5>>> eleven=vector<unique_ptr<Filter<5>>>(N);
    L checked10=0,checked11=0;
    void setup(const Input& in,const Ten& shell,const vector<Key>& roots){
        vector<B> d(N);
        for(auto [e,v]:roots){
            d[e]=11;
            for(auto a:out[e])if(!d[a.to])d[a.to]=10;
        }
        nine.offsets.resize(N+1);nine.values.reserve(265420322);
        Seen seen;
        for(U e=0;e<N;e++){
            for(int i=0;i<=9;i++)in.each(i,e,[&](U x){nine.values.push_back(x);});
            auto lo=nine.values.begin()+nine.offsets[e],hi=nine.values.end();
            sort(lo,hi);
            check(adjacent_find(lo,hi)==hi,"duplicate in union");
            nine.offsets[e+1]=nine.values.size();
            if(!d[e])continue;
            base(in,shell,e,seen);
            ten[e]=make_unique<Filter<9>>(seen.codes);
            checked10+=audit(*ten[e],seen,e);
            if(d[e]==11){
                expand(in,shell,e,seen,[](U){});
                eleven[e]=make_unique<Filter<5>>(seen.codes);
                checked11+=audit(*eleven[e],seen,e);
            }
        }
        check(nine.values.size()==265420322,"radius nine");
    }
    template<U R> static L audit(const Filter<R>& f,const Seen& s,U e){
        // For each supplied code test one alias. Also check the inverse
        // assertion on sparse, empty and boundary groups.
        for(U y:s.codes)check(f.has(y*64),"encoded code absent");
        for(U i=0;i<256;i++){
            U v=U((L(i)*925819+L(e)*19997)%range);
            check(f.has(v)==bool(s.bits[v>>6]),"code mismatch");
        }
        return s.codes.size();
    }
};
struct Trial{
    L t11=0,t10=0,t9=0,pass11=0,pass10=0,passChildren=0,rootsHit=0;
    vector<array<U,3>> hits;
    double elapsed=0;
    void run(const Index& a,const vector<Key>& roots,int gate){
        double begin=seconds();
        for(U i=0;i<roots.size();i++){
            auto x=roots[i];
            size_t old=hits.size();
            if(gate>=11){
                t11++;
                if(!a.eleven[x.first]->has(x.second))continue;
            }
            pass11++;
            auto test=[&](Key y,U m,U n){
                t9++;
                if(a.nine.has(y.first,y.second))hits.push_back({i,m,n});
            };
            test(x,16,16);
            for(U m=0;m<16;m++){
                auto a1=out[x.first][m];
                Key raw={a1.to,a1.t->apply(x.second)};
                auto y=raw;
                if(orderH[y.first]>1)y.second=normKey(y.first,y.second);
                if(gate>=10){
                    t10++;
                    if(!a.ten[y.first]->has(y.second))continue;
                    pass10++;
                    passChildren+=children[m].size();
                }
                test(y,m,16);
                // Keep the first transporter for the second move.
                // Tie minimization of y affects only its own lookups.
                for(U n:children[m])test(stepKey(raw,turn[a1.g][n]),m,n);
            }
            rootsHit+=hits.size()>old;
        }
        elapsed=seconds()-begin;
    }
};
// Direct site replay in the original edge frame, independent of the
// transition graph and the incremental partition shuffles in Trial.
State advanceSites(const State& x,U m){
    State y;for(int i=0;i<60;i++)y[i]=x[moves[m][i]];
    return y;
}
void replay(const Index& a,const vector<Key>& roots,const Trial& result,bool known){
    size_t next=0;
    for(U i=0;i<roots.size();i++){
        bool hit=next<result.hits.size()&&result.hits[next][0]==i;
        if(!known && !hit && i%32)continue;
        State x=solved;
        auto [e,v]=roots[i];copy_n(edges[e].begin(),12,x.begin()+24);
        for(int s:{0,1})for(int j=0;j<12;j++)
            x[slots[s][j]]=alph[s][pat[s?v%P:v/P][j]];
        check(query(x)==roots[i],"unrank");
        auto test=[&](const State& y,U m,U n){
            auto [f,w]=query(y);
            if(a.nine.has(f,w)){
                check(next<result.hits.size()&&result.hits[next]==array<U,3>{i,m,n},"site replay differs");
                next++;
            }
        };
        test(x,16,16);
        for(U m=0;m<16;m++){
            auto y=advanceSites(x,m);
            test(y,m,16);
            for(U n:children[m])test(advanceSites(y,n),m,n);
        }
    }
    check(next==result.hits.size(),"extra hits");
}
void compare(const Index& a,const vector<Key>& roots,bool known){
    Trial plain,thin,filtered,plain2,thin2,filtered2;
    plain.run(a,roots,9);thin.run(a,roots,10);filtered.run(a,roots,11);
    filtered2.run(a,roots,11);thin2.run(a,roots,10);plain2.run(a,roots,9);
    check(plain.hits==filtered.hits&&plain.hits==plain2.hits&&plain.hits==filtered2.hits,
          "lost or added an extension");
    check(plain.hits==thin.hits&&plain.hits==thin2.hits&&thin.t10==16*roots.size()&&
          thin.t9==roots.size()+thin.pass10+thin.passChildren,"single gate disagreement");
    check(plain.t9==225*roots.size() && filtered.t11==roots.size() &&
          filtered.t10==16*filtered.pass11 &&
          filtered.t9==filtered.pass11+filtered.pass10+filtered.passChildren,
          "probe accounting");
    check(!known||filtered.rootsHit==roots.size(),"lost control");
    replay(a,roots,filtered,known);
    cout<<"{\"roots\":"<<roots.size()<<",\"positive_roots\":"<<plain.rootsHit
        <<",\"extensions\":"<<plain.hits.size()<<",\"direct_probes\":"<<plain.t9
        <<",\"thin_tested10\":"<<thin.t10<<",\"thin_tested9\":"<<thin.t9
        <<",\"thin_seconds\":["<<thin.elapsed<<","<<thin2.elapsed<<"]"
        <<",\"tested11\":"<<filtered.t11<<",\"tested10\":"<<filtered.t10
        <<",\"tested9\":"<<filtered.t9<<",\"pass10\":"<<filtered.pass10
        <<",\"direct_seconds\":["<<plain.elapsed<<","<<plain2.elapsed
        <<"],\"filtered_seconds\":["<<filtered.elapsed<<","<<filtered2.elapsed<<"]}";
}
template<U R> void artificial(){
    Seen s;
    Filter<R> empty(s.codes);
    for(U i:{0u,1u,63u,range-1})check(!empty.has(i),"nonempty");
    // Several consecutive fully populated groups, a long interior gap,
    // a partly filled final group, and a repeated entry.
    for(U i=0;i<3*(64u<<R);i++)s.insert(64*i);
    for(U i=range-1;i>range-100000;i-=139)s.insert(i);
    check(!s.insert(range-1),"duplicate");
    reverse(s.codes.begin(),s.codes.end());
    Filter<R> full(s.codes);
    Index::audit(full,s,0);
    for(U i=0;i<(range+63)/64;i++)
        check(full.has(i*64)==bool(s.bits[i]),"artificial group mismatch");
}
int main()try{
    artificial<5>();artificial<9>();
    init();Input in;Ten shell;
    prepareSteps();
    vector<Key> random,known;
    mt19937_64 gen(981552);
    auto draw=[&](U n){
        L r;
        do{r=gen();}while(r<(L(0)-n)%n);
        return U(r%n);
    };
    // A uniform physical edge row gives probability proportional to
    // 1/|H_e|. Sample 128 independent rank pairs per drawn edge row.
    for(U i=0;i<512;i++){
        U e;
        do{e=draw(N);}while(draw(orderH[e]));
        for(U j=0;j<128;j++)random.emplace_back(e,normKey(e,draw(range)));
    }
    // Interleave edge rows for the timed traversal.
    for(U i=random.size();i>1;i--)swap(random[i-1],random[draw(i)]);
    State x=solved;
    while(cin.read((char*)x.data()+24,36))known.push_back(query(x));
    check(cin.eof()&&!cin.gcount()&&known.size()==4283,"known input");
    vector<Key> all=random;
    all.insert(all.end(),known.begin(),known.end());
    Index a;a.setup(in,shell,all);
    cout<<"{\"setup_seconds\":"<<seconds()<<",\"codes_checked10\":"<<a.checked10
        <<",\"codes_checked11\":"<<a.checked11<<",\"uniform_clustered\":";
    compare(a,random,false);
    cout<<",\"archived\":";compare(a,known,true);cout<<"}"<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
