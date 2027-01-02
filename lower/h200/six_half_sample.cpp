// Positive samples from the K0 ball. ARM64 as in six_sample.cpp.
// Each comparison expands 8+3 turns and 8+4 turns. Only untied
// meeting edges and selected tasks are tested. No exclusions follow.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include "six_half.hpp"
#include "six_half_prune.hpp"
namespace hsample {
using A=sixhalf::Link;
sixhalf::Spec spec;
sixhalf::Graph graph;
State maps[8];
twist_fast::Shuffle shuf[17][8*G];
S pose(S c,A a){return symCorner[a.g%G][spec.corner[a.g/G][moveCorner[a.m][c]]];}
L act(L x,A a){return (L(pose(x>>48,a))<<48)|shuf[a.m][a.g](x);}
L norm(U e,L x){
    L v=x;
    for(auto g:graph.ties[e])v=min(v,act(x,{e,g,16}));
    return v;
}
template<size_t n> twist_fast::Shuffle plan(const array<A,n>& path){
    State p=moves[16],c=moves[16];
    for(auto a:path){
        auto before=p;
        U g=a.g%G,h=a.g/G;
        for(int j=36;j<60;j++)p[j]=before[moves[a.m][pos[g][j]]];
        for(int j=36;j<44;j++)c[j]=col[g][maps[h][c[j]]];
    }
    twist_fast::Mapping map;
    map.build(moves[16],p,c);
    twist_fast::Shuffle t;t.build(map);return t;
}
void setup(){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,spec);check(f.peek()==EOF,"model tail");
    buildMoves();
    graph.build(edges,moves,pos,col,spec);
    for(U h=0;h<8;h++){
        for(int j=36;j<60;j++)maps[h][solved[j]]=spec.lifts[h][j];
        for(S g=0;g<G;g++)if(spec.active[g])for(B m=0;m<=16;m++){
            S a=h*G+g;
            shuf[m][a]=plan(array<A,1>{{{0,a,m}}});
        }
        check(act(pack(solved),{0,S(h*G),16})==pack(spec.lifts[h]),"wrong lift");
    }
    cout<<"K0 graph "<<spec.expected<<" fixed "<<spec.fixed<<" setup_s "<<seconds()<<endl;
}
vector<Layer> hist;
void build(){
    U n=spec.expected;
    hist.reserve(9);
    hist.emplace_back(n);
    Edge x;copy_n(solved.begin()+24,12,x.begin());
    auto [rep,g]=graph.canonical(x);
    U e=graph.index.at(edgeCode(rep));
    hist[0][e].push_back(norm(e,act(pack(solved),{e,g,16})));
    for(int d=0;d<8;d++){
        hist.emplace_back(n);
        auto& front=hist[d];
        auto& next=hist[d+1];
        parallel(n,[&](U i){
            thread_local Keys keys;
            size_t count=front[i].size()+(d?hist[d-1][i].size():0);
            for(auto a:graph.incoming[i])count+=front[a.from].size();
            if(!count)return;
            keys.clear(count);
            if(d)for(auto v:hist[d-1][i])keys.insert(v);
            for(auto v:front[i])keys.insert(v);
            thread_local Bucket tmp;tmp.clear();
            for(auto a:graph.incoming[i])for(auto v:front[a.from]){
                auto y=norm(i,act(v,a));
                if(keys.insert(y))tmp.push_back(y);
            }
            next[i]=tmp;
        });
        L sum=0;for(auto& row:next)sum+=row.size();
        constexpr L expected[]={1,2,11,112};
        if(d<3)check(sum==expected[d+1],"early shell");
        cout<<"shell "<<d+1<<" rows "<<sum<<" elapsed_s "<<seconds()<<endl;
    }
}
void record(ofstream& out,U e,L v){
    for(B c:graph.edges[e])out<<int(c)<<" ";
    out<<v<<" ";
}
void backtrack(ofstream& out,U e,L v,int d){
    record(out,e,v);
    if(!d){out<<endl;return;}
    for(auto a:graph.incoming[e])for(L x:hist[d-1][a.from]){
        if(norm(e,act(x,a))==v){backtrack(out,a.from,x,d-1);return;}
    }
    check(false,"missing parent");
}
template<size_t n> void save(ofstream& out,L x,const array<A,n>& path){
    // Reconstruct ordinary paths on both sides, dropping any final translation.
    array<L,n+1> vals;
    array<U,n+1> edge;
    vals[0]=x;edge[0]=path[0].from;
    for(int j=0;j<n;j++){
        auto a=graph.out[path[j].from][path[j].m];
        vals[j+1]=act(vals[j],{path[j].from,a.g,path[j].m});
        edge[j+1]=a.to;
    }
    for(int j=n;j>0;j--)record(out,edge[j],norm(edge[j],vals[j]));
    backtrack(out,edge[0],x,8);
}
struct Filter {
    U bits=21,mask=(1u<<21)-1;
    vector<L> a,b;
    void reset(L size){bits=size>900000?24:size>300000?23:21;mask=(1u<<bits)-1;a.assign(1<<(bits-6),0);b.assign(1<<(bits-6),0);}
    L mix(L x)const{return ((x&MASK)*0x9e3779b97f4a7c15ULL)>>(64-2*bits);}
    void add(L x){
        L h=mix(x);U i=h&mask,j=h>>bits;
        a[i>>6]|=L(1)<<(i&63);b[j>>6]|=L(1)<<(j&63);
    }
    bool maybe(L x)const{
        L h=mix(x);U i=h&mask,j=h>>bits;
        return ((a[i>>6]>>(i&63))&(b[j>>6]>>(j&63))&1)!=0;
    }
};
struct Task {U e;L build,probe;};
struct Stats {L build=0,probe=0,maybe=0,skipLeft=0,skipRight=0;};
bool prune=false;
// One unresolved start may have an already covered flip companion.
U wantedMask=3;
atomic<U> found{0};
template<class F> bool left(U e,F emit,L* skipped=nullptr){
    auto& front=hist.back();
    for(auto a:graph.translatedIncoming[e])for(auto b:graph.incoming[a.from])
      for(auto c:graph.incoming[b.from]){
        const auto& rows=front[c.from];
        if(rows.empty())continue;
        array<A,3> path={c,b,a};
        if(prune && halfprune::forbidden(graph,path)==255){
            if(skipped)*skipped+=rows.size();
            continue;
        }
        auto p=plan(path);
        check(p(rows[0])==(act(act(act(rows[0],c),b),a)&MASK),"left plan");
        for(L x:rows){
            auto k=pose(pose(pose(x>>48,c),b),a);
            L v=(L(k)<<48)|p(x);
            if(emit(v,x,path))return true;
        }
    }
    return false;
}
void probe(Task t,Stats& r,ofstream& out){
    U e=t.e;
    thread_local Filter filter;
    thread_local Keys table;
    filter.reset(t.build);table.clear(t.build);
    left(e,[&](L v,L,auto){filter.add(v);table.insert(v);r.build++;return false;},&r.skipLeft);
    check(r.build+r.skipLeft==t.build,"build count");
    for(auto a:graph.incoming[e])for(auto b:graph.incoming[a.from])
      for(auto c:graph.incoming[b.from])for(auto d:graph.incoming[c.from]){
        if((found.load()&wantedMask)==wantedMask)return;
        const auto& rows=hist.back()[d.from];
        if(rows.empty())continue;
        array<A,4> path={d,c,b,a};
        if(prune && halfprune::forbidden(graph,path)==255){
            r.skipRight+=rows.size();
            continue;
        }
        auto p=plan(path);
        check(p(rows[0])==(act(act(act(act(rows[0],d),c),b),a)&MASK),"right plan");
        r.probe+=rows.size();
        for(L x:rows){
            L y=p(x);
            if(!filter.maybe(y))continue;
            r.maybe++;
            auto k=pose(pose(pose(pose(x>>48,d),c),b),a);
            for(U i=0;i<2;i++){
                if(!(wantedMask&(1u<<i)))continue;
                L v=(L(i?flipCorner[k]:k)<<48)|y;
                if(!table.has(v))continue;
                lock_guard<mutex> guard(protect);
                if(found.load()&(1<<i))continue;
                bool ok=left(e,[&](L w,L root,auto lineage){
                    if(w!=v)return false;
                    out<<i<<endl;save(out,root,lineage);save(out,x,path);
                    return true;
                });
                check(ok&&out.good(),"missing route");
                found.fetch_or(1<<i);
                cout<<"candidate "<<i<<" edge "<<e<<" elapsed_s "<<seconds()<<endl;
            }
        }
    }
    check(r.probe+r.skipRight==t.probe,"probe count");
}
void search(U skip,U limit){
    U n=spec.expected;
    vector<L> weight(n),three(n);
    for(U e=0;e<n;e++)weight[e]=hist.back()[e].size();
    for(int i=1;i<=4;i++){
        vector<L> w(n);
        for(U e=0;e<n;e++){
            for(auto a:graph.incoming[e])w[e]+=weight[a.from];
            if(i==3)for(auto a:graph.translatedIncoming[e])three[e]+=weight[a.from];
        }
        weight.swap(w);
    }
    vector<Task> tasks;
    for(U e=0;e<n;e++)if(three[e]&&three[e]<=7000000&&weight[e]&&graph.ties[e].empty())
        tasks.push_back({e,three[e],weight[e]});
    auto score=[](Task t){return double(t.build)*t.probe/(4*t.build+t.probe);};
    sort(tasks.begin(),tasks.end(),[&](Task a,Task b){
        return score(a)==score(b)?a.e<b.e:score(a)>score(b);
    });
    check(skip<tasks.size(),"offset");
    limit=min<U>(limit,tasks.size()-skip);
    cout<<"positive samples "<<limit<<" of "<<tasks.size()<<" offset "<<skip<<endl;
    atomic<U> cursor{0},done{0};
    ofstream out("matches");
    vector<Stats> stats(limit);
    parallel(threads*64,[&](U id){
        if(id%64)return;
        while((found.load()&wantedMask)!=wantedMask){
            auto i=cursor.fetch_add(1);if(i>=limit)break;
            probe(tasks[i+skip],stats[i],out);
            U k=done.fetch_add(1)+1;
            if(k%64==0){lock_guard<mutex> guard(protect);cout<<"done "<<k<<" elapsed_s "<<seconds()<<endl;}
        }
    });
    Stats sum;for(auto r:stats){sum.build+=r.build;sum.probe+=r.probe;sum.maybe+=r.maybe;
        sum.skipLeft+=r.skipLeft;sum.skipRight+=r.skipRight;}
    if(prune)cout<<"pruned builds "<<sum.skipLeft<<" probes "<<sum.skipRight<<endl;
    cout<<"tasks "<<done.load()<<" builds "<<sum.build<<" probes "<<sum.probe<<" qualified "<<sum.maybe<<" elapsed_s "<<seconds()<<endl;
}
}
int main(int argc,char** argv){
    check(argc>=4&&argc<=6,"arguments");
    for(int j=4;j<argc;++j){
        if(string(argv[j])=="--prune")hsample::prune=true;
        else if(string(argv[j])=="--base-only")hsample::wantedMask=1;
        else check(false,"unknown flag");
    }
    threads=stoi(argv[1]);check(threads==1||threads==2,"threads");
    hsample::setup();hsample::build();hsample::search(stoul(argv[2]),stoul(argv[3]));
}
