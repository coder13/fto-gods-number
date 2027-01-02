// Conjugate short corner/center-colour-preserving loops by projected paths.
// Pointwise seeds need only edge coordinates; other seeds also need center colours.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_set>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <functional>
using namespace std;
using P=array<uint8_t,12>;
using Q=array<uint8_t,24>;
P unit;
int fact[13];
P mul(const P& a,const P& b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P& a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t code(const P& p){uint64_t n=0;for(int i=0;i<12;i++)n|=uint64_t(p[i])<<(4*i);return n;}
int rankEven(const P& p){
    int rank=0,mask=4095;
    for(int i=0;i<12;i++){
        int x=p[i];rank+=__builtin_popcount(unsigned(mask&((1<<x)-1)))*fact[11-i];
        mask^=1<<x;
    }
    return rank/2;
}
uint64_t colorMove(uint64_t c,const Q& m){
    uint64_t z=0;for(int i=0;i<24;i++)z|=((c>>(2*m[i]))&3)<<(2*i);
    return z;
}
struct Seed{P e;Q c;int cost;bool pointwise;};
struct Node{P e;uint64_t c;};
struct Key{uint64_t e,c;bool operator==(const Key& b)const{return e==b.e&&c==b.c;}};
struct Hash{size_t operator()(Key k)const{
    uint64_t x=k.e*0x9e3779b97f4a7c15ULL ^ k.c;
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;return x^(x>>31);
}};
int main(){
    for(int i=0;i<12;i++)unit[i]=i;
    fact[0]=1;for(int i=1;i<=12;i++)fact[i]=i*fact[i-1];
    int n;uint64_t solved;cin>>n>>solved;
    vector<P> em(16);vector<Q> cm(16);vector<Seed> seeds(n);
    int allowed[16][16];
    auto readP=[](auto& p){for(auto& x:p){int v;cin>>v;x=v;}};
    for(int m=0;m<16;m++){readP(em[m]);readP(cm[m]);}
    for(auto& s:seeds){int b;cin>>s.cost>>b;s.pointwise=b;readP(s.e);readP(s.c);}
    for(auto& row:allowed)for(auto& x:row)cin>>x;
    if(!cin)throw runtime_error("input");
    vector<uint8_t> best(239500800,255);best[0]=0;
    auto mark=[&](const P& p,int cost){int r=rankEven(p);best[r]=min(best[r],uint8_t(cost));};
    // For pointwise seeds, center coordinates are immaterial.
    unordered_set<uint64_t> es{code(unit)};
    vector<P> el{unit};
    for(int d=0;d<=5;d++){
        for(const P& g:el){P gi=inv(g);
            for(const auto& s:seeds)if(s.pointwise&&s.cost+2*d<=23)
                mark(mul(mul(g,s.e),gi),s.cost+2*d);
        }
        if(d==5)break;
        vector<P> next;
        for(const P& g:el)for(const P& m:em){P q=mul(g,m);
            if(es.insert(code(q)).second)next.push_back(q);}
        el.swap(next);
    }
    // Other seeds require preservation of the moved center colours after g.
    unordered_set<Key,Hash> seen{{code(unit),solved}};
    vector<Node> layer{{unit,solved}};
    cout<<"[";
    for(int d=0;d<=6;d++){
        uint64_t compatible=0;
        for(const auto& g:layer){P gi=inv(g.e);
            for(const auto& s:seeds){
                if(s.pointwise||s.cost+2*d>23)continue;
                bool ok=true;
                for(int i=0;i<24;i++)if(((g.c>>(2*i))&3)!=((g.c>>(2*s.c[i]))&3)){
                    ok=false;break;
                }
                if(ok){compatible++;mark(mul(mul(g.e,s.e),gi),s.cost+2*d);}
            }
        }
        if(d)cout<<",";
        cout<<"{\"depth\":"<<d<<",\"projected_layer\":"<<layer.size()
            <<",\"compatible_pairs\":"<<compatible<<"}";
        if(d==6)break;
        vector<Node> next;
        for(const auto& g:layer)for(int m=0;m<16;m++){
            Node q{mul(g.e,em[m]),colorMove(g.c,cm[m])};
            if(seen.insert({code(q.e),q.c}).second)next.push_back(q);
        }
        layer.swap(next);
    }
    // At depth seven, enumerate trace-normal spellings without retaining a
    // multi-gigabyte frontier. Duplicate endpoints are harmless in best[].
    uint64_t spellings=0,compatible=0;
    vector<const Seed*> eligible;
    for(const auto& s:seeds)if(s.cost<=9)eligible.push_back(&s);
    function<void(const Node&,int,int)> walk=[&](const Node& g,int d,int last){
        if(d==7){
            spellings++;
            P gi=inv(g.e);
            for(const Seed* sp:eligible){
                const auto& s=*sp;bool ok=true;
                for(int i=0;i<24;i++)if(((g.c>>(2*i))&3)!=((g.c>>(2*s.c[i]))&3)){
                    ok=false;break;
                }
                if(ok){compatible++;mark(mul(mul(g.e,s.e),gi),s.cost+14);}
            }
            return;
        }
        for(int m=0;m<16;m++)if(last<0||allowed[last][m])
            walk(Node{mul(g.e,em[m]),colorMove(g.c,cm[m])},d+1,m);
    };
    walk(Node{unit,solved},0,-1);
    cout<<", {\"depth\":7,\"trace_normal_spellings\":"<<spellings
        <<",\"compatible_spellings\":"<<compatible<<"}"; 
    // Also conjugate products of two short loops. Both factors fix all
    // corners pointwise and restore solved centre colours. Retain their
    // labelled centre actions for compatibility with the conjugator.
    vector<Seed> pairs;
    for(const auto& a:seeds)for(const auto& b:seeds){
        int cost=a.cost+b.cost;if(cost>23)continue;
        Seed p{mul(a.e,b.e),{},cost,false};
        for(int i=0;i<24;i++)p.c[i]=a.c[b.c[i]];
        pairs.push_back(p);
    }
    sort(pairs.begin(),pairs.end(),[](const Seed& a,const Seed& b){return a.cost<b.cost;});
    unordered_set<Key,Hash> ps{{code(unit),solved}};
    vector<Node> pl{{unit,solved}};
    cerr<<"pairs "<<pairs.size()<<"\n";
    for(int d=0;d<=3;d++){
        uint64_t compatible=0;
        for(const auto& g:pl){P gi=inv(g.e);
            for(const auto& p:pairs){
                if(p.cost+2*d>23)break;
                bool ok=true;
                for(int i=0;i<24;i++)if(((g.c>>(2*i))&3)!=((g.c>>(2*p.c[i]))&3)){
                    ok=false;break;
                }
                if(ok){compatible++;mark(mul(mul(g.e,p.e),gi),p.cost+2*d);}
            }
        }
        cout<<", {\"pair_depth\":"<<d<<",\"compatible_pairs\":"<<compatible<<"}";
        if(d==3)break;
        vector<Node> next;
        for(const auto& g:pl)for(int m=0;m<16;m++){
            Node q{mul(g.e,em[m]),colorMove(g.c,cm[m])};
            if(ps.insert({code(q.e),q.c}).second)next.push_back(q);
        }
        pl.swap(next);
    }
    // Independently conjugated loops can be concatenated. Since each
    // preserves the solved nonedge colours, only its edge action and cost
    // matter for this last product. Three factors cost at least 24.
    struct Entry{P p;int cost;};
    unordered_map<uint64_t,Entry> bank;
    auto add=[&](const P& p,int cost){
        auto [it,ok]=bank.emplace(code(p),Entry{p,cost});
        if(!ok)it->second.cost=min(it->second.cost,cost);
    };
    add(unit,0);
    unordered_set<Key,Hash> bs{{code(unit),solved}};
    vector<Node> bl{{unit,solved}};
    for(int d=0;d<=3;d++){
        for(const auto& g:bl){P gi=inv(g.e);
            for(const auto& s:seeds){
                int cost=s.cost+2*d;if(cost>15)continue;
                bool ok=true;
                for(int i=0;i<24;i++)if(((g.c>>(2*i))&3)!=((g.c>>(2*s.c[i]))&3)){
                    ok=false;break;
                }
                if(ok)add(mul(mul(g.e,s.e),gi),cost);
            }
        }
        if(d==3)break;
        vector<Node> next;
        for(const auto& g:bl)for(int m=0;m<16;m++){
            Node q{mul(g.e,em[m]),colorMove(g.c,cm[m])};
            if(bs.insert({code(q.e),q.c}).second)next.push_back(q);
        }
        bl.swap(next);
    }
    vector<Entry> entries;
    for(auto& item:bank)entries.push_back(item.second);
    sort(entries.begin(),entries.end(),[](const Entry& a,const Entry& b){return a.cost<b.cost;});
    uint64_t products=0;
    for(const auto& a:entries){
        mark(a.p,a.cost);
        for(const auto& b:entries){
            if(a.cost+b.cost>23)break;
            products++;mark(mul(a.p,b.p),a.cost+b.cost);
        }
    }
    cout<<", {\"independent_loop_bank\":"<<entries.size()
        <<",\"affordable_ordered_products\":"<<products<<"}";
    cout<<"]\n";
    cerr<<"hist";
    array<uint64_t,24> hist{};
    for(auto b:best)if(b<24)hist[b]++;
    for(int i=0;i<24;i++)if(hist[i])cerr<<" "<<i<<":"<<hist[i];
    cerr<<"\n";
}
