// Full, lossless state keys grouped by canonical edge. Each bucket has a
// single owner per pass. No search path, Bloom filter or persisted index.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <unordered_map>
#include <vector>
#include <utility>
using namespace std;
using B=uint8_t; using U=uint32_t; using L=uint64_t; using S=uint16_t;
constexpr U N=416888,C=11520,G=576;
using State=array<B,60>;
using Corner=array<B,24>;
using Edge=array<B,12>;
using Bucket=vector<L>;
using Layer=vector<Bucket>;
void check(bool b,const char* msg){if(!b)throw runtime_error(msg);}
template<class T> void read(ifstream& f,T& x){
    f.read(reinterpret_cast<char*>(&x),sizeof x);check(bool(f),"truncated model");
}
auto start=chrono::steady_clock::now();
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
int threads;
template<class F> void parallel(U n,F f){
    atomic<U> cursor{0};
    vector<thread> workers;
    for(int i=0;i<threads;i++)workers.emplace_back([&](){
        for(;;){
            U j=cursor.fetch_add(64,memory_order_relaxed);
            if(j>=n)break;
            for(U k=j;k<min(n,j+64);k++)f(k);
        }
    });
    for(auto& t:workers)t.join();
}

State solved,D,moves[17],pos[G],col[G],control[4];
Corner corners[C];
Edge edges[N];
B orderH[N];
array<array<int,12>,48> bySite;
vector<S> ties[N];
struct Link { U from; S g; B m; };
vector<Link> incoming[N];
unordered_map<L,U> edgeId;
unordered_map<L,S> cornerId;
S moveCorner[17][C],symCorner[G][C],flipCorner[C];
constexpr L MASK=(L(1)<<48)-1;
#if defined(__aarch64__) && !defined(TWIST_SCALAR)
#include "twist_transform.hpp"
using Centre=twist_fast::Shuffle;
#else
struct Centre {
    L lut[8][64];
    L operator()(L x)const{
        L r=0;
        for(int i=0;i<8;i++) r|=lut[i][(x>>(6*i))&63];
        return r;
    }
};
#endif
Centre centre[17][G];
constexpr int alph[2][4]={{36,37,38,41},{39,40,42,43}};
constexpr int digit[8]={0,1,2,0,1,3,2,3};
int part(int i){int a=solved[i];return a==39 || a==40 || a==42 || a==43;}
template<class T> L cornerCode(const T& c){
    // The first two labels of each corner determine the piece and its pose.
    L v=0;for(int i=0;i<24;i++)if(i%4<2)v=v*8+c[i];
    return v;
}
L edgeCode(const Edge& e){
    L v=0;for(B x:e)v=v*16+x-24;return v;
}
L pack(const State& s){
    L v=cornerId.at(cornerCode(s));
    check(equal(corners[v].begin(),corners[v].end(),s.begin()),"seed corner");
    for(int i=36;i<60;i++){
        check(s[i]>=36&&s[i]<44&&alph[part(i)][digit[s[i]-36]]==s[i],"seed centre");
        v=v*4+digit[s[i]-36];
    }
    return v;
}
U edgeOf(const State& s){
    Edge x;copy_n(s.begin()+24,12,x.begin());return edgeId.at(edgeCode(x));
}
void buildMoves(){
    for(S i=0;i<C;i++)check(cornerId.emplace(cornerCode(corners[i]),i).second,"corner alias");
    auto& index=as_const(cornerId);
    parallel(G+18,[&](int a){
        const State& p=a<G?pos[a]:a==G+17?D:moves[a-G];
        const State& c=a<G?col[a]:moves[16];
        auto* out=a<G?symCorner[a]:a==G+17?flipCorner:moveCorner[a-G];
        for(int i=0;i<C;i++){
            Corner x;
            for(int j=0;j<24;j++)x[j]=c[corners[i][p[j]]];
            out[i]=index.at(cornerCode(x));
            check(corners[out[i]]==x,"invalid corner");
        }
    });
    // Combine a move and a transporter. Each group of three input
    // labels contributes disjoint pairs of bits to the result.
    for(int m=0;m<17;m++)for(int g=0;g<G;g++){
        auto& t=centre[m][g];
#if defined(__aarch64__) && !defined(TWIST_SCALAR)
        twist_fast::Mapping mapping;
        mapping.build(moves[m],pos[g],col[g]);
        t.build(mapping);
#else
        for(int j=36;j<60;j++){
            int k=moves[m][pos[g][j]];
            for(int v=0;v<64;v++){
                int x=alph[part(k)][(v>>(2*((59-k)%3)))&3];
                int y=col[g][x];
                check(y>=36&&y<44&&alph[part(j)][digit[y-36]]==y,"palette");
                t.lut[(59-k)/3][v]|=L(digit[y-36])<<(2*(59-j));
            }
        }
#endif
    }
}
pair<Edge,S> canonical(const Edge& x,vector<S>* stabilizer=nullptr){
    Edge best{};best[0]=255;S pick=0;
    for(auto& choice:bySite){
        auto& p=pos[choice[0]];
        S g=choice[x[p[24]-24]-24];
        auto& c=col[g];
        for(int j=0;j<12;j++){
            int y=c[x[p[24+j]-24]];
            if(y>best[j])break;
            if(y<best[j]){
                if(stabilizer)stabilizer->clear();
                pick=g;
                for(;j<12;j++)best[j]=c[x[p[24+j]-24]];
                break;
            }
            if(j==11&&stabilizer)stabilizer->push_back(g);
        }
    }
    return {best,pick};
}
void buildGraph(){
    for(auto& row:bySite)row.fill(-1);
    vector<State> sites;
    for(int g=0;g<G;g++){
        int a=find(sites.begin(),sites.end(),pos[g])-sites.begin();
        if(a==int(sites.size()))sites.push_back(pos[g]);
        int b=find(col[g].begin(),col[g].end(),24)-col[g].begin()-24;
        check(a<48&&b>=0&&b<12&&bySite[a][b]<0,"invalid group");
        bySite[a][b]=g;
    }
    for(int i=0;i<60;i++)check(pos[0][i]==i&&col[0][i]==i,"identity");
    for(U e=0;e<N;e++)check(edgeId.emplace(edgeCode(edges[e]),e).second,"edge alias");
    auto& index=as_const(edgeId);
    vector<array<U,16>> transition(N);
    parallel(N,[&](U e){
        auto [rep,first]=canonical(edges[e],&ties[e]);
        check(rep==edges[e]&&first==0&&ties[e].size()+1==orderH[e],"edge stabilizer");
        for(int m=0;m<16;m++){
            Edge x;
            for(int j=0;j<12;j++)x[j]=edges[e][moves[m][24+j]-24];
            auto [y,g]=canonical(x);
            transition[e][m]=(index.at(edgeCode(y))<<10)|g;
        }
    });
    for(U e=0;e<N;e++)for(B m=0;m<16;m++){
        auto t=transition[e][m];
        incoming[t>>10].push_back({e,S(t&1023),m});
    }
    for(U e=0;e<N;e++){
        check(!incoming[e].empty(),"isolated edge");
        for(auto a:incoming[e]){
            bool ok=false;
            for(auto x:transition[e])if((x>>10)==a.from){ok=true;break;}
            check(ok,"asymmetric transition");
        }
    }
}
L normalize(U dst,L v){
    L best=v;
    for(S g:ties[dst])
        best=min(best,(L(symCorner[g][v>>48])<<48)|centre[16][g](v));
    return best;
}
template<bool flip> inline L transport(U dst,L x,Link a){
    S c=symCorner[a.g][moveCorner[a.m][x>>48]];
    if(flip)c=flipCorner[c];
    L v=(L(c)<<48)|centre[a.m][a.g](x);
    return orderH[dst]==1?v:normalize(dst,v);
}
L flipped(U dst,L x){return normalize(dst,(L(flipCorner[x>>48])<<48)|(x&MASK));}
struct Keys{
    static constexpr L EMPTY=~L(0);
    Bucket a;
    size_t mask;
    void clear(size_t n){
        size_t k=8;
        while(k<2*n)k*=2;
        a.assign(k,EMPTY);mask=k-1;
    }
    size_t slot(L x)const{
        size_t i=((x^(x>>29))*0x9e3779b97f4a7c15ULL>>16)&mask;
        while(a[i]!=EMPTY&&a[i]!=x)i=(i+1)&mask;
        return i;
    }
    bool has(L x)const{return a[slot(x)]==x;}
    bool insert(L x){auto& y=a[slot(x)];if(y==x)return false;y=x;return true;}
};
struct Counts{L probes=0,states=0,hits=0;};
Counts screen(const Layer& front,bool both){
    vector<Counts> stats(N);
    parallel(N,[&](U e){
        auto& rows=front[e];if(rows.empty())return;
        auto& t=stats[e];
        thread_local Keys table;
        table.clear(rows.size());
        for(L x:rows)check(table.insert(x),"duplicate");
        for(L x:rows)t.hits+=table.has(flipped(e,x));
        t.probes+=rows.size();
        for(auto a:incoming[e]){
            if(!both&&a.from>e)continue;
            t.probes+=front[a.from].size();
            for(L x:front[a.from])t.hits+=table.has(transport<true>(e,x,a));
        }
    });
    Counts total;
    for(auto c:stats){total.probes+=c.probes;total.hits+=c.hits;}
    return total;
}
vector<pair<U,L>> matches;
mutex protect;
void recover(ofstream& f, const vector<Layer>& history, U e,L v){
    for(auto it=history.rbegin();;it++){
        f<<e<<" "<<v<<" ";
        if(it==history.rend())break;
        bool found=false;
        for(auto a:incoming[e]){
            for(L x:(*it)[a.from])if(transport<false>(e,x,a)==v){
                e=a.from; v=x; found=true; break;
            }
            if(found)break;
        }
        check(found,"missing parent");
    }
    f<<endl;
}
Counts advance(const Layer& front,const Layer& prev,Layer* next){
    vector<Counts> stats(N);
    parallel(N,[&](U e){
        auto& t=stats[e];
        for(auto a:incoming[e])t.probes+=front[a.from].size();
        if(t.probes==0)return;
        thread_local Keys table;
        thread_local Bucket out;
        out.clear();
        table.clear(t.probes+front[e].size()+prev[e].size());
        for(L x:prev[e])table.insert(x);
        for(L x:front[e])table.insert(x);
        for(auto a:incoming[e])
            for(L x:front[a.from]){
                L v=transport<false>(e,x,a);
                if(table.insert(v))out.push_back(v);
            }
        t.states=out.size();
        if(next)(*next)[e]=out;
        else{
            table.clear(out.size());
            for(L x:out)table.insert(x);
            for(L x:out)if(table.has(flipped(e,x))){
                ++t.hits;
                lock_guard<mutex> guard(protect);
                matches.emplace_back(e,x);
            }
        }
    });
    Counts total;
    for(auto c:stats){total.states+=c.states;total.probes+=c.probes;total.hits+=c.hits;}
    return total;
}
// Every shortest path of length 2r+2, 2r+3 or 2r+4 has a middle
// split whose halves are of length r+1 or r+2. Each half therefore
// starts (reading from its solved frame) with an exact shell-r prefix.
// Form that superset one edge bucket at a time. Intermediates need
// only edge normalization since all 16 continuations are retained.
Counts bridge(const Layer& front){
    vector<Counts> stats(N);
    atomic<U> done{0};
    parallel(N,[&](U e){
        auto& t=stats[e];
        for(auto a:incoming[e]){
            t.probes+=front[a.from].size();
            for(auto b:incoming[a.from])t.probes+=front[b.from].size();
        }
        thread_local Keys table;
        table.clear(t.probes);
        auto visit=[&](L v){
            if(table.insert(v)){
                ++t.states;
                if(table.has(flipped(e,v)))++t.hits;
            }
        };
        for(auto a:incoming[e]){
            for(L x:front[a.from])visit(transport<false>(e,x,a));
            for(auto b:incoming[a.from])
                for(L x:front[b.from]){
                    L v=(L(symCorner[b.g][moveCorner[b.m][x>>48]])<<48)|centre[b.m][b.g](x);
                    visit(transport<false>(e,v,a));
                }
        }
        if((done.fetch_add(1)+1)%32768==0)
            cout<<"bridge buckets "<<done.load()<<"/"<<N<<" elapsed_s "<<seconds()<<endl;
    });
    Counts total;
    for(auto c:stats){total.states+=c.states;total.probes+=c.probes;total.hits+=c.hits;}
    return total;
}

#ifndef PACKED_LIBRARY
int main(int argc,char** argv){
    check(argc==6,"arguments");
    int depth=stoi(argv[1]);threads=stoi(argv[2]);
    bool even=stoi(argv[3]),both=stoi(argv[4]),extra=stoi(argv[5]);
    check(threads>0&&threads<=8&&depth>=5&&depth<=9&&(!extra||depth<=8),"resource limits");
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    buildMoves();buildGraph();
    cout<<"setup seconds "<<seconds()<<endl;
    Layer prev(N),front(N); vector<Layer> history;
    for(int a:{1,2}){
        Layer seed(N);
        for(int j=a;j<2*a;j++)seed[edgeOf(control[j])].push_back(pack(control[j]));
        check(screen(seed,false).hits&&screen(seed,true).hits,"lost positive control");
    }
    cout<<"seeded crossings passed"<<endl;
    ofstream dump("small",ios::binary);
    front[edgeOf(control[0])].push_back(pack(control[0]));
    L count=1,sum=1;
    static const L known[]={1,1,6,56,726,9341,120275,1545862};
    for(int d=0;d<=depth;d++){
        if(d<=7)check(count==known[d],"wrong shell size");
        if(d<=5)for(U e=0;e<N;e++)for(L x:front[e]){
            dump.write(reinterpret_cast<char*>(&e),4);
            dump.write(reinterpret_cast<char*>(&x),8);
        }
        double before=seconds();
        auto ans=screen(front,false);
        double dur=seconds()-before;
        cout<<"radius "<<d<<" shell "<<count<<" cumulative "<<sum<<" probes "<<ans.probes
            <<" hits "<<ans.hits<<" screen_s "<<dur<<" elapsed_s "<<seconds()<<endl;
        check(!ans.hits,"possible crossing requires path recovery");
        if(both){
            auto all=screen(front,true);
            cout<<"unoriented "<<all.probes<<" hits "<<all.hits<<endl;
            check(!all.hits,"lost crossing");
        }
        if(d==depth&&!even)break;
        Layer next(N);
        before=seconds();
        auto z=advance(front,prev,d==depth?nullptr:&next);
        check(z.probes==16*count,"missing extension");
        count=z.states;sum+=count;
        cout<<"expanded "<<z.probes<<" elapsed_s "<<seconds()-before<<endl;
        if(d==depth){
            cout<<"radius "<<d+1<<" shell "<<count<<" cumulative "<<sum<<" even_hits "<<z.hits<<endl;
            if(z.hits){
                history.push_back(std::move(prev));
                history.push_back(std::move(front));
                ofstream f("matches");
                sort(matches.begin(),matches.end());
                for(auto [e,x]:matches){
                    recover(f,history,e,x);
                    recover(f,history,e,flipped(e,x));
                }
                check(f.good(),"match write");
                return 0;
            }
        }else{
            if(d>0&&even)history.push_back(std::move(prev));
            prev=std::move(front); front=std::move(next);
        }
    }
    if(extra){
        auto z=bridge(front);
        L base=0;for(auto& rows:front)base+=rows.size();
        check(z.probes==272*base,"missing bridge extension");
        cout<<"bridge candidates "<<z.probes<<" distinct "<<z.states<<" hits "<<z.hits<<endl;
        if(z.hits){
            cout<<"possible bridge requires path recovery"<<endl;
            return 0;
        }
    }
    check(bool(dump),"write error");
    cout<<"checked through "<<2*depth+(extra?4:1+even)<<" elapsed_s "<<seconds()<<endl;
}
#endif
