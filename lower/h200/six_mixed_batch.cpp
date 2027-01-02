// Batched vs sequential complete search kernels. All searches positive only.
#define SIX_MIXED_LIBRARY
#include "six_mixed_probe.cpp"
#include <map>
#include <sys/resource.h>
using Cycle=six_mixed::Cycle;
struct Item{U id,power;Target v;};
struct Job{U e,f;S g;L n,m;};
struct Group{
    vector<Item> t;
    vector<U> base;
    void readGroup(ifstream& f){
        U n;read(f,n);check(n>1&&n<=18,"target count");
        t.resize(n);
        for(U i=0;i<n;i++){
            auto& x=t[i];
            read(f,x.id);read(f,x.power);read(f,x.v.t);read(f,x.v.pose);
            check(x.power<=base.size()&&x.power<3,"palette order");
            if(x.power==base.size())base.push_back(i);
            check(equal(x.v.t.begin()+24,x.v.t.end(),t[base[x.power]].v.t.begin()+24),"wrong body");
            check(equal(x.v.t.begin()+24,x.v.t.begin()+36,t[0].v.t.begin()+24),"wrong edge");
        }
        check(base.size()>=2,"need multiple maps");
    }
    Cycle cycle(S g)const{
        Cycle::Perm p[2]{};
        for(int j=36;j<60;j++){
            auto x=col[g][t[0].v.t[j]],y=col[g][t[base[1]].v.t[j]];
            p[x==39||x==40||x==42||x==43][digit[x-36]]=digit[y-36];
        }
        Cycle z(p[0],p[1]);
        for(U i=0;i<base.size();i++)for(int j=36;j<60;j++){
            int k=0;while(pos[g][36+k]!=j)++k;
            int shift=2*(23-k);
            L v=L(digit[col[g][t[0].v.t[j]]-36])<<shift;
            for(U u=0;u<i;u++)v=z.apply(v);
            check(((v>>shift)&3)==digit[col[g][t[base[i]].v.t[j]]-36],"palette transport");
        }
        return z;
    }
    pair<U,S> destination(U e)const{
        Edge x;
        for(int j=0;j<12;j++)x[j]=t[0].v.t[edges[e][j]];
        auto a=canonical(x);
        return {edgeId.at(edgeCode(a.first)),a.second};
    }
};
struct Table{
    static constexpr L empty=~L(0);
    vector<L> data,a,b;
    size_t mask;
    U bits,low;
    void clear(L n){
        size_t m=8;while(m<2*n)m*=2;
        data.assign(m,empty);mask=m-1;
        bits=n>900000?24:n>300000?23:21;low=(1u<<bits)-1;
        a.assign(1<<(bits-6),0);b.assign(1<<(bits-6),0);
    }
    L mix(L x)const{return ((x&MASK)*0x9e3779b97f4a7c15ULL)>>(64-2*bits);}
    size_t slot(L x)const{return ((((x&MASK)*0x9e3779b97f4a7c15ULL)>>32)&mask);}
    void add(L x){
        L h=mix(x);U i=h&low,j=h>>bits;
        a[i>>6]|=L(1)<<(i&63);b[j>>6]|=L(1)<<(j&63);
        size_t ix=slot(x);
        while(data[ix]!=empty&&data[ix]!=x)ix=(ix+1)&mask;
        data[ix]=x;
    }
    bool maybe(L x)const{
        L h=mix(x);U i=h&low,j=h>>bits;
        return (a[i>>6]>>(i&63))&(b[j>>6]>>(j&63))&1;
    }
};
template<size_t n> twist_fast::Shuffle rightPlan(const array<Link,n>& path){
    State p=moves[16],c=moves[16];
    for(auto a:path){
        auto before=p;
        for(int j=36;j<60;j++)p[j]=before[moves[a.m][pos[a.g][j]]];
        for(int j=36;j<44;j++)c[j]=col[a.g][c[j]];
    }
    twist_fast::Mapping m;m.build(moves[16],p,c);
    twist_fast::Shuffle s;s.build(m);return s;
}
template<size_t n> S after(S k,const array<Link,n>& path){
    for(auto l:path)k=symCorner[l.g][moveCorner[l.m][k]];
    return k;
}
using Hits=map<U,array<L,3>>;
// Forward links use the ordinary group, unlike the half-graph sampler.
// Compare both faces in the intermediate frame, but choose the low
// opposite first in the pair's original frame.
template<size_t n> bool normalStream(const array<Link,n>& path){
    constexpr B opp[8]={7,6,3,2,5,4,1,0};
    bool paired=false;
    for(size_t j=1;j<n;j++){
        auto a=path[j-1];
        B old=renameMove[a.g][a.m]&7,next=path[j].m&7,first=a.m&7;
        if(old==next)return false;
        bool opposite=opp[old]==next;
        if(opposite && (paired||first>opp[first]))return false;
        paired=opposite;
    }
    return true;
}
struct Result{L builds=0,probes=0,skipBuild=0,skipProbe=0,qual=0,exact=0,matched=0;double build=0,time=0;Hits hits;};
template<bool Long,class F> void rightRows(const Front& front,U e,F fn){
    if constexpr(!Long)iterate(front,e,fn);
    else for(auto a:incoming[e])for(auto b:incoming[a.from])for(auto c:incoming[b.from])
        for(auto d:incoming[c.from]){
            const auto& rows=front[d.from];
            if(!rows.empty())fn(array<Link,4>{d,c,b,a},rows);
        }
}
template<int Mode,bool Long=false> void run(const Front& front,int d,const Group& group,const vector<Job>& jobs,Result& r,bool prune=false){
    double start=seconds();
    Table t;
    U bodies=group.base.size();
    for(Job task:jobs){
        Cycle cycle=group.cycle(task.g);
        for(U round=0;round<(Mode==0?bodies:1);round++){
            double stamp=seconds();
            t.clear(task.n*(Mode==1?bodies:1));
            for(U bi=0;bi<(Mode==1?bodies:1);bi++){
                U body=Mode==0?round:bi;
                const auto& target=group.t[group.base[body]].v.t;
                iterate(front,task.e,[&](const Path& path,const vector<Lift>& rows){
                    if(prune && !normalStream(path)){r.skipBuild+=rows.size();return;}
                    Plan p;p.build(path,target,task.g);
                    r.builds+=rows.size();
                    for(const auto& x:rows){
                        L ctr=p.fast(x.site);
                        L packed=Mode==2?cycle.key(ctr):(ctr|(L(body)<<62));
                        t.add(packed|(L(after(x.row>>48,path))<<48));
                    }
                });
            }
            r.build+=seconds()-stamp;
            rightRows<Long>(front,task.f,[&](const auto& path,const vector<Lift>& rows){
                if(prune && !normalStream(path)){r.skipProbe+=rows.size();return;}
                auto p=rightPlan(path);
                r.probes+=rows.size();
                for(const auto& y:rows){
                    L raw=p(y.row),z=Mode==2?cycle.key(raw):raw;
                    if(!t.maybe(z))continue;
                    ++r.qual;
                    for(size_t j=t.slot(z);t.data[j]!=Table::empty;j=(j+1)&t.mask){
                        L v=t.data[j];
                        if((v&MASK)!=(z&MASK))continue;
                        ++r.exact;
                        S k=after(y.row>>48,path);
                        U body=Mode==2?Cycle::exponent(v,z):U(v>>62);
                        S corner=(v>>48)&16383;
                        for(const auto& item:group.t){
                            if(item.power!=body||symCorner[task.g][item.v.pose[corner]]!=k)continue;
                            ++r.matched;
                            if(r.hits.count(item.id))continue;
                            // Recovery uses the actual target and full physical lifts.
                            iterate(front,task.e,[&](const Path& path2,const vector<Lift>& rows2){
                                if(r.hits.count(item.id)||(prune && !normalStream(path2)))return;
                                Plan p2;p2.build(path2,item.v.t,task.g);
                                for(const auto& x:rows2){
                                    if(p2.fast(x.site)!=raw||after(x.row>>48,path2)!=corner)continue;
                                    auto w=pathword(x,d,path2),u=pathword(y,d,path);
                                    auto mid=mul(col[task.g],mul(item.v.t,mul(permutation(w,d+3),pos[task.g])));
                                    check(mid==mul(solved,permutation(u,d+3+Long)),"bad exact route");
                                    r.hits[item.id]={task.g,w,u};break;
                                }
                            });
                            check(r.hits.count(item.id),"unrecoverable hit");
                        }
                    }
                }
            });
        }
    }
    r.time=seconds()-start;
    cout<<"mode "<<Mode<<" builds "<<r.builds<<" probes "<<r.probes<<" qualified "<<r.qual
        <<" exact "<<r.exact<<" matches "<<r.matched<<" build_s "<<r.build<<" total_s "<<r.time<<endl;
}
vector<L> weights(const Front& front,int steps=3){
    vector<L> v(N);for(U e=0;e<N;e++)v[e]=front[e].size();
    for(int i=0;i<steps;i++){
        vector<L> t(N);
        for(U e=0;e<N;e++)for(auto a:incoming[e])t[e]+=v[a.from];
        v.swap(t);
    }
    return v;
}
void trial(int depth,const Front& front,const Group& group,U pinned,U limit,ofstream& out){
    auto v=weights(front);
    vector<Job> jobs;
    for(U e=0;e<N;e++){
        if((pinned<N&&e!=pinned)||orderH[e]!=1||!v[e])continue;
        auto a=group.destination(e);
        if(orderH[a.first]==1&&v[a.first])jobs.push_back({e,a.first,a.second,v[e],v[a.first]});
    }
    auto score=[](Job a){return double(a.n)*a.m/(3*a.n+a.m);};
    sort(jobs.begin(),jobs.end(),[&](Job a,Job b){return score(a)>score(b);});
    check(!jobs.empty(),"empty trial");
    jobs.resize(min<size_t>(jobs.size(),limit));
    cout<<"trial depth "<<depth<<" buckets "<<jobs.size()<<" first "<<jobs.front().e<<" targets "<<group.t.size()<<endl;
    Result a,b,c,z;
    run<0>(front,depth,group,jobs,a);
    run<1>(front,depth,group,jobs,b);
    run<2>(front,depth,group,jobs,c);
    check(a.hits==b.hits&&a.hits==c.hits&&a.matched==b.matched&&a.matched==c.matched,"kernel disagreement");
    if(pinned<N)check(a.hits.count(6287),"missing mixed control");
    else {
        run<2>(front,depth,group,jobs,z);
        check(z.hits==a.hits,"repeated batch");
        run<1>(front,depth,group,jobs,z={});
        run<0>(front,depth,group,jobs,z={});
        check(z.hits==a.hits,"repeated sequential");
    }
    for(auto [id,r]:a.hits)out<<id<<" "<<depth+3<<" "<<depth+3<<" "<<r[0]<<" "<<r[1]<<" "<<r[2]<<endl;
}
void memory(){
    rusage info{};
    check(getrusage(RUSAGE_SELF,&info)==0,"getrusage");
    L bytes=info.ru_maxrss;
#ifndef __APPLE__
    bytes*=1024;
#endif
    cout<<"peak worker bytes "<<bytes<<endl;
    check(bytes<=2500000000ULL,"worker memory");
}
void sample(const Front& front,int depth,const Group& group,U pinned,U limit,ofstream& out,U skip=0,bool prune=false){
    auto left=weights(front),right=weights(front,4);
    vector<Job> jobs;
    for(U e=0;e<N;e++){
        if((pinned<N&&pinned!=e)||orderH[e]!=1||!left[e]||left[e]>4194304)continue;
        auto a=group.destination(e);
        if(orderH[a.first]==1&&right[a.first])
            jobs.push_back({e,a.first,a.second,left[e],right[a.first]});
    }
    auto score=[](Job j){return double(j.n)*j.m/(3*j.n+j.m);};
    sort(jobs.begin(),jobs.end(),[&](Job a,Job b){
        return score(a)==score(b)?a.e<b.e:score(a)>score(b);
    });
    check(skip<jobs.size(),"no eligible buckets");
    cout<<"available "<<jobs.size()<<" offset "<<skip<<" first "<<jobs[skip].e<<" started_s "<<seconds()<<endl;
    jobs.erase(jobs.begin(),jobs.begin()+skip);
    jobs.resize(min<size_t>(jobs.size(),limit));
    L builds=0,probes=0;
    for(auto j:jobs){builds+=j.n;probes+=j.m;}
    Result r;
    run<2,true>(front,depth,group,jobs,r,prune);
    if(prune)cout<<"pruned builds "<<r.skipBuild<<" probes "<<r.skipProbe<<endl;
    check(r.builds+r.skipBuild==builds&&r.probes+r.skipProbe==probes,"incomplete asymmetric job");
    if(pinned<N)check(r.hits.count(6287),"missing asymmetric control");
    for(auto [id,h]:r.hits)out<<id<<" "<<depth+3<<" "<<depth+4<<" "<<h[0]<<" "<<h[1]<<" "<<h[2]<<endl;
    memory();
    cout<<"sample buckets "<<jobs.size()<<" finished_s "<<seconds()<<endl;
}
int main(int argc,char** argv){
    check(argc==3||argc==4||(argc==5&&string(argv[4])=="--prune"),"args");
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);
    U e;read(f,e);
    Group first,second;first.readGroup(f);second.readGroup(f);
    check(f.peek()==EOF&&e<N,"bad model");
    buildMoves();buildGraph();setup();
    ofstream out("mixed-hits");
    int d=stoi(argv[1]);
    if(d==8){
        sample(shell(5),5,first,e,1,out);
        sample(shell(8),8,second,N,stoul(argv[2]),out,argc>=4?stoul(argv[3]):0,argc==5);
    }else{
        check(d==6||d==7,"small depth");
        trial(5,shell(5),first,e,1,out);
        trial(d,shell(d),second,N,stoul(argv[2]),out);
    }
    check(out.good(),"write matches");
}
