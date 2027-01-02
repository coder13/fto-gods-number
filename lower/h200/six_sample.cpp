// Positive-only intersections for a whole body of monochromatic targets.
// Use the ordinary 576-action quotient, never the special H31 quotient.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <random>

namespace sample23 {
struct Target {U id; State value; array<S,C> pose; U group;};
struct Task {U e,f; S g; L builds,probes;};
vector<Target> targets;
vector<vector<Target>> variants;
vector<State> palettes;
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
template<size_t n> twist_fast::Shuffle plan(const array<Link,n>& path,const State& ip,const State& ic){
    State p=moves[16],c=moves[16];
    for(auto a:path){
        State before=p;
        for(int j=36;j<60;j++)p[j]=before[moves[a.m][pos[a.g][j]]];
        for(int j=36;j<44;j++)c[j]=col[a.g][c[j]];
    }
    State before=p;
    for(int j=36;j<60;j++)p[j]=before[ip[j]];
    for(int j=36;j<44;j++)c[j]=ic[c[j]];
    twist_fast::Mapping map; map.build(moves[16],p,c);
    twist_fast::Shuffle t;t.build(map);return t;
}
inline S cornerAfter(S c,Link a){return symCorner[a.g][moveCorner[a.m][c]];}
template<size_t n> L scalar(L x,const array<Link,n>& path){
    for(auto a:path)x=(L(cornerAfter(x>>48,a))<<48)|centre[a.m][a.g](x);
    return x;
}
template<size_t n> void record(ofstream& out,const vector<Layer>& history,U dst,L root,const array<Link,n>& path){
    L v[n+1];v[0]=root;
    for(int i=0;i<int(n);i++)v[i+1]=scalar(v[i],array<Link,1>{path[i]});
    for(int i=n;i>1;i--){
        U e=i==int(n)?dst:path[i].from;
        out<<e<<" "<<normalize(e,v[i])<<" ";
    }
    recover(out,history,path[1].from,normalize(path[1].from,v[1]));
}
template<class F> void left(const Layer& front,Task t,U group,F emit){
    const State& colors=palettes[group];
    // The filter and exact table use translated centres and untranslated
    // corner indices. Translation is applied after the two moves.
    State c=moves[16];
    for(int j=36;j<44;j++)c[j]=col[t.g][colors[j]];
    for(auto a:incoming[t.e])for(auto b:incoming[a.from]){
        array<Link,2> path={b,a};
        State p=moves[16],color=moves[16];
        for(int j=36;j<60;j++)p[j]=moves[b.m][pos[b.g][moves[a.m][pos[a.g][pos[t.g][j]]]]];
        for(int j=36;j<44;j++)color[j]=c[col[a.g][col[b.g][j]]];
        twist_fast::Mapping m;m.build(moves[16],p,color);
        twist_fast::Shuffle f;f.build(m);
        for(L x:front[b.from]){
            S corner=cornerAfter(cornerAfter(x>>48,b),a);
            if(emit((L(corner)<<48)|f(x),x,path))return;
        }
    }
}
// Hash only centres. Store an exact full row and a two-bit group ID.
// All rows sharing a centre assignment lie in the same probe chain.
struct ByCenter {
    static constexpr L empty=~L(0);
    vector<L> data;
    size_t mask;
    void clear(L n){
        size_t m=8;while(m<2*n)m*=2;
        data.assign(m,empty);mask=m-1;
    }
    size_t slot(L x)const{return (((x&MASK)*0x9e3779b97f4a7c15ULL)>>32)&mask;}
    void insert(L x){
        size_t i=slot(x);
        while(data[i]!=empty && data[i]!=x)i=(i+1)&mask;
        data[i]=x;
    }
};
struct Stats{L probes=0,qualify=0,build=0,exact=0;};
#ifdef WHOLE_BODY
#include "six_collect.hpp"
#endif
atomic<L> found{0};
void probe(const vector<Layer>& history,Task t,ofstream& out,Stats& stats,L all){
    auto& front=history.back();
    thread_local Filter filter;
    thread_local ByCenter table;
    bool lifted=!variants.empty();
#ifdef WHOLE_BODY
    Collector collector;
#endif
    Task leftTask=t;
    if(lifted)leftTask.g=0;
    L n=t.builds*palettes.size();
    filter.reset(n);table.clear(n);
    for(U j=0;j<palettes.size();j++)
        left(front,leftTask,j,[&](L v,L,auto){filter.add(v);table.insert(v|(L(j)<<62));++stats.build;return false;});
    check(stats.build==n,"build count");
    for(U index=0;index<(lifted?variants.size():1);index++){
    const auto& batch=lifted?variants[index]:targets;
    State ip=moves[16],ic=moves[16];
    if(lifted){
        // Bring the right centres back into the unmodified left table.
        // All corner variants in the batch have the same body.
        const auto& target=batch[0].value;
        Edge a;for(int j=0;j<12;j++)a[j]=target[edges[t.e][j]];
        auto [canon,g]=canonical(a);
        t.f=as_const(edgeId).at(edgeCode(canon));t.g=g;
        if(orderH[t.f]!=1)continue;
        for(int j=36;j<60;j++){
            ip[pos[g][j]]=j;
            ic[col[g][target[j]]]=solved[j];
        }
    }
    for(auto a:incoming[t.f])for(auto b:incoming[a.from])for(auto c:incoming[b.from]){
        if(found.load()==all)return;
        auto& rows=front[c.from];if(rows.empty())continue;
        array<Link,3> path={c,b,a};
        auto h=plan(path,ip,ic);
        L z=scalar(rows[0],path);
        if(lifted){
            twist_fast::Mapping map;map.build(moves[16],ip,ic);
            z=map.scalar(z);
        }
        check((z&MASK)==h(rows[0]),"inconsistent centre transform");
        for(L x:rows){
            ++stats.probes;
            L y=h(x);
            if(!filter.maybe(y))continue;
            ++stats.qualify;
            for(size_t slot=table.slot(y);table.data[slot]!=ByCenter::empty;slot=(slot+1)&table.mask){
              L full=table.data[slot];
              if((full&MASK)!=y)continue;
              ++stats.exact;
              S k=cornerAfter(cornerAfter(cornerAfter(x>>48,c),b),a);
              U group=full>>62;
              L key=full&((L(1)<<62)-1);
#ifdef WHOLE_BODY
              collector.offer(index,t,key,k,x,path);
              continue;
#endif
              for(U i=0;i<targets.size();i++){
                if(batch[i].group!=group || symCorner[t.g][batch[i].pose[key>>48]]!=k)continue;
                L mask=L(1)<<i;
                lock_guard<mutex> guard(protect);
                if(found.load()&mask)continue;
                bool wrote=false;
                left(front,leftTask,group,[&](L v,L u,auto lineage){
                    if(v!=key)return false;
                    out<<targets[i].id<<" "<<index<<endl;
                    record(out,history,t.e,u,lineage);
                    record(out,history,t.f,x,path);
                    check(out.good(),"route save");
                    wrote=true;return true;
                });
                check(wrote,"missing matching path");
                found.fetch_or(mask);
                cout<<"candidate "<<targets[i].id<<" edge "<<t.e<<" elapsed_s "<<seconds()<<endl;
              }
            }
        }
    }
    }
#ifdef WHOLE_BODY
    collector.flush(front,leftTask,history,out);
#endif
    if(!lifted)check(stats.probes==t.probes,"probe count");
}
void run(int d,U limit,U start,bool balanced){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);U m;read(f,m);check(m>0&&m<=63,"target count");
    targets.resize(m);
    for(auto& t:targets){
        read(f,t.id);read(f,t.value);read(f,t.pose);
        check(equal(t.value.begin()+24,t.value.begin()+36,targets.front().value.begin()+24),"edge mismatch");
        array<B,C> seen{};
        for(S x:t.pose){check(x<C&&!seen[x],"pose");seen[x]=1;}
        State colors=moves[16];
        for(int i=36;i<60;i++)colors[solved[i]]=t.value[i];
        for(int i=36;i<60;i++)check(colors[solved[i]]==t.value[i],"nonuniform triple");
        t.group=find(palettes.begin(),palettes.end(),colors)-palettes.begin();
        if(t.group==palettes.size())palettes.push_back(colors);
        check(t.group<4,"too many centre maps");
    }
    if(f.peek()!=EOF){
        check(palettes.size()==1,"lifted mode needs one body");
        palettes[0]=moves[16];
        variants.resize(8);
        for(auto& batch:variants){
            batch.resize(m);
            for(U i=0;i<m;i++){
                auto& v=batch[i];
                read(f,v.id);read(f,v.value);read(f,v.pose);v.group=0;
                check(v.id==targets[i].id && equal(v.value.begin()+24,v.value.end(),batch.front().value.begin()+24),"lift mismatch");
                array<B,C> seen{};
                for(S k:v.pose){check(k<C&&!seen[k],"bad lifted pose");seen[k]=1;}
            }
        }
    }
    check(f.peek()==EOF,"model trailing bytes");
    buildMoves();buildGraph();
#ifdef WHOLE_BODY
    initCollect();
#endif
    vector<Layer> history;history.reserve(d+1);
    Layer root(N),empty(N);root[edgeOf(control[0])].push_back(pack(control[0]));
    history.push_back(std::move(root));
    constexpr L counts[]={1,1,6,56,726,9341,120275,1545862,19851275,254942326};
    for(int i=0;i<d;i++){
        Layer next(N);
        auto r=advance(history.back(),i?history[i-1]:empty,&next);
        check(r.states==counts[i+1]&&r.probes==16*counts[i],"shell sizes");
        history.push_back(std::move(next));
        cout<<"shell "<<i+1<<" rows "<<r.states<<" elapsed_s "<<seconds()<<endl;
    }
    vector<L> weight(N);
    for(U e=0;e<N;e++)weight[e]=history.back()[e].size();
    vector<L> two;
    for(int depth=1;depth<=3;depth++){
        vector<L> w(N);
        for(U e=0;e<N;e++)for(auto a:incoming[e])w[e]+=weight[a.from];
        weight.swap(w);if(depth==2)two=weight;
    }
    vector<Task> tasks;
    for(U e=0;e<N;e++){
        if(!two[e]||orderH[e]!=1)continue;
        Edge a;for(int j=0;j<12;j++)a[j]=targets[0].value[edges[e][j]];
        auto [canon,g]=canonical(a);
        U dest=edgeId.at(edgeCode(canon));
        if(orderH[dest]!=1||!weight[dest])continue;
        tasks.push_back({e,dest,g,two[e],weight[dest]});
    }
    // Favor large left buckets, producing more candidate matches per probe.
    auto score=[&](const Task& t)->double {
        if(!balanced)return t.builds;
        // Scheduling proxy only. Higher cost for insertion and more centre maps.
        return double(t.builds)*t.probes/(3*palettes.size()*t.builds+t.probes);
    };
    sort(tasks.begin(),tasks.end(),[&](const Task& a,const Task& b){
        auto x=score(a),y=score(b);return x==y?a.e<b.e:x>y;
    });
    check(start<=tasks.size(),"range");
    limit=min<U>(limit,tasks.size()-start);
    cout<<"positive sample only, available "<<tasks.size()<<" start "<<start<<" take "<<limit<<endl;
    L peak=8;
    for(U i=start;i<start+limit;i++)
        while(peak<2*tasks[i].builds*palettes.size())peak*=2;
    cout<<"peak table capacity per worker bytes "<<peak*sizeof(L)<<endl;
    ofstream out("matches");
    vector<Stats> stats(limit);atomic<U> done{0},cursor{0};
    L all=(L(1)<<m)-1;
    parallel(threads*64,[&](U id){
        if(id%64)return;
        while(found.load()!=all){
            U i=cursor.fetch_add(1);if(i>=limit)break;
            probe(history,tasks[start+i],out,stats[i],all);
            U n=done.fetch_add(1)+1;
            if(!(n%128)){lock_guard<mutex> guard(protect);cout<<"completed "<<n<<" elapsed_s "<<seconds()<<endl;}
        }
    });
#ifdef WHOLE_BODY
    cout<<"distinct corner orbits "<<collected.load()<<endl;
#endif
    Stats total;
    for(auto a:stats){total.build+=a.build;total.probes+=a.probes;total.qualify+=a.qualify;total.exact+=a.exact;}
    cout<<"sample jobs "<<done.load()<<" builds "<<total.build<<" probes "<<total.probes
        <<" qualified "<<total.qualify<<" exact center hits "<<total.exact<<" elapsed_s "<<seconds()<<endl;
}
}
int main(int argc,char** argv){
    check(argc==6,"arguments");int d=stoi(argv[1]);threads=stoi(argv[2]);
    check(d>=5&&d<=9&&threads>=1&&threads<=6,"resources");
    sample23::run(d,stoul(argv[3]),stoul(argv[4]),stoi(argv[5])!=0);
}
