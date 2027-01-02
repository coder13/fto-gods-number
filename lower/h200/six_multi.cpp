// New search paths only; reuse the checked shell and single-partition reference.
#ifdef __clang__
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#endif
#define main six_mixed_reference_main
#include "six_mixed_batch.cpp"
#undef main
#ifdef __clang__
#pragma clang diagnostic pop
#endif
#include <set>
namespace multimix {
constexpr U pinned[5]={9928,255810,303681,306357,356423};
using Batch=vector<Group>;
struct Exact{
    vector<L> cells;
    size_t mask;
    void clear(L n){
        size_t m=8;
        while(m<2*n)m*=2;
        check(m<=(1<<23),"table cap");
        cells.assign(m,Table::empty);mask=m-1;
    }
    size_t slot(L x)const{return (((x&MASK)*0x9e3779b97f4a7c15ULL)>>32)&mask;}
    void insert(L x){
        auto i=slot(x);
        while(cells[i]!=Table::empty&&cells[i]!=x)i=(i+1)&mask;
        cells[i]=x;
    }
};
#ifdef SIX_MULTI_BLOCK
// Place four independent partition marks within one 128-byte cache line.
// Four lanes of 32 bytes allow 64 nibble masks each, or 32 full bytes.
struct Filter{
    struct alignas(128) Block {B mark[128];};
    vector<Block> blocks;
    U low;
    bool small;
    void reset(L n,U width){
        small=width<=4;
        U bits=n>900000?16:n>300000?15:13;
        if(!small)bits++;
        low=(1u<<bits)-1;
        blocks.assign(1u<<bits,Block{});
    }
    template<bool insert,bool nibble> inline U access(L x,U part){
        L h=((x&MASK)*0x9e3779b97f4a7c15ULL)>>12;
        auto &block=blocks[(h>>24)&low];
        U flags=nibble?15:255;
        for(U j=0;j<4;j++){
            U ix=(h>>(6*j))&63;
            U shift=nibble?(ix&32)>>3:0;
            auto &u=block.mark[32*j+(ix&31)];
            if constexpr(insert)u|=1u<<(part+shift);
            else flags&=u>>shift;
        }
        return flags;
    }
    void add(L x,U part){if(small)access<true,true>(x,part);else access<true,false>(x,part);}
    U maybe(L x){return small?access<false,true>(x,0):access<false,false>(x,0);}
};
#else
struct Filter{
    vector<B> a,b;
    U low,bits;
    void reset(L n,U){
        bits=n>900000?24:n>300000?23:21;
        low=(1u<<bits)-1;
        a.assign(1u<<bits,0);b.assign(1u<<bits,0);
    }
    L mix(L x)const{return ((x&MASK)*0x9e3779b97f4a7c15ULL)>>(64-2*bits);}
    void add(L x,U part){
        L h=mix(x);a[h&low]|=1u<<part;b[h>>bits]|=1u<<part;
    }
    U maybe(L x)const{
        L h=mix(x);return a[h&low]&b[h>>bits];
    }
};
#endif
#ifdef SIX_MULTI_DEFER
// Keep sequential left keys. Only construct an exact table for rows whose
// center hash could match at least one of the retained right candidates.
struct Candidate{L raw,z;const Lift *y;array<Link,4> path;};
struct Deferred {
    vector<L> keys;
    vector<Candidate> cand;
    void reset(L n){keys.clear();keys.reserve(n);cand.clear();}
    static U index(L x){return (((x&MASK)*0x8b96bd129735e387ULL)>>45);}
    void finish(Exact& table){
        if(cand.empty())return;
        array<L,8192> bit{};
        for(auto& c:cand){
            U h=index(c.z);
            bit[h>>6]|=L(1)<<(h&63);
        }
        U k=0;
        for(L v:keys){
            U h=index(v);
            if((bit[h>>6]>>(h&63))&1)keys[k++]=v;
        }
        table.clear(k);
        for(U j=0;j<k;j++)table.insert(keys[j]);
    }
};
#endif
struct Scratch {
#ifdef SIX_MULTI_DEFER
    array<Deferred,8> pending;
#endif
    Filter filter;
    array<Exact,8> tables;
};
struct MultiCounts{
    array<Result,8> p{};
    L probes=0,skip=0;
    double left=0,right=0;
};
bool equalCycle(const Cycle& x,const Cycle& y){
    return x.change==y.change&&x.reverse==y.reverse&&x.fixed==y.fixed&&x.offset==y.offset;
}
template<class P> void recoverHit(const Front& front,const Item& item,const Job& task,const Lift& y,
                                   const P& path,L raw,S corner,Hits& hits){
    iterate(front,task.e,[&](const Path& back,const vector<Lift>& source){
        if(hits.count(item.id)||!normalStream(back))return;
        Plan plan;plan.build(back,item.v.t,task.g);
        for(const auto& x:source){
            if(plan.fast(x.site)!=raw||after(x.row>>48,back)!=corner)continue;
            L l=pathword(x,8,back),r=pathword(y,8,path);
            State mid=mul(col[task.g],mul(item.v.t,mul(permutation(l,11),pos[task.g])));
            check(mid==mul(solved,permutation(r,12)),"exact route mismatch");
            hits[item.id]={task.g,l,r};
            return;
        }
    });
    check(hits.count(item.id),"route not found");
}
void joint(const Front& front,const Batch& batch,const Job& task,Scratch& buf,MultiCounts& r){
    const U n=batch.size();
    auto cycle=batch.front().cycle(task.g);
    for(const auto& part:batch){
        check(part.destination(task.e)==make_pair(task.f,task.g),"incompatible edge");
        check(equalCycle(cycle,part.cycle(task.g)),"incompatible C3 order");
    }
    double stamp=seconds();
    L count=0,skipped=0;
    iterate(front,task.e,[&](const Path& p,const vector<Lift>& x){
        (normalStream(p)?count:skipped)+=x.size();
    });
    check(count+skipped==task.n,"left admission count");
    buf.filter.reset(task.n,n);
    for(U i=0;i<n;i++){
        r.p[i].skipBuild+=skipped;
#ifdef SIX_MULTI_DEFER
        buf.pending[i].reset(count);
#else
        buf.tables[i].clear(count);
#endif
    }
    // Apply each path once. The corner and source-site permutation
    // are common. Only the target labels differ across the partitions.
    iterate(front,task.e,[&](const Path& path,const vector<Lift>& rows){
        if(!normalStream(path))return;
        Plan plan[8];
        for(U i=0;i<n;i++){
            plan[i].build(path,batch[i].t[0].v.t,task.g);
            r.p[i].builds+=rows.size();
        }
        for(auto& x:rows){
            L k=L(after(x.row>>48,path))<<48;
            for(U i=0;i<n;i++){
                L z=cycle.key(plan[i].fast(x.site));
                buf.filter.add(z,i);
#ifdef SIX_MULTI_DEFER
                buf.pending[i].keys.push_back(z|k);
#else
                buf.tables[i].insert(z|k);
#endif
            }
        }
    });
    r.left+=seconds()-stamp;
    stamp=seconds();
    auto test=[&](U i,L raw,L z,const Lift& y,const array<Link,4>& path){
        auto& stat=r.p[i];
        auto& table=buf.tables[i];
        for(auto j=table.slot(z);table.cells[j]!=Table::empty;j=(j+1)&table.mask){
            L v=table.cells[j];
            if((v&MASK)!=(z&MASK))continue;
            ++stat.exact;
            S corner=(v>>48)&16383,k=after(y.row>>48,path);
            U body=Cycle::exponent(v,z);
            for(const auto& item:batch[i].t){
                if(item.power!=body||symCorner[task.g][item.v.pose[corner]]!=k)continue;
                ++stat.matched;
                if(!stat.hits.count(item.id))
                    recoverHit(front,item,task,y,path,raw,corner,stat.hits);
            }
        }
    };
    L visit=0,drop=0;
    rightRows<true>(front,task.f,[&](const auto& path,const vector<Lift>& rows){
        if(!normalStream(path)){drop+=rows.size();return;}
        auto plan=rightPlan(path);
        visit+=rows.size();
        for(auto& y:rows){
            L raw=plan(y.row),z=cycle.key(raw);
            U flags=buf.filter.maybe(z);
            while(flags){
                U i=__builtin_ctz(flags);flags&=flags-1;
                auto& stat=r.p[i];++stat.qual;
#ifdef SIX_MULTI_DEFER
                check(buf.pending[i].cand.size()<131072,"candidate cap");
                buf.pending[i].cand.push_back({raw,z,&y,path});
#else
                test(i,raw,z,y,path);
#endif
            }
        }
    });
    check(visit+drop==task.m,"right admission count");
#ifdef SIX_MULTI_DEFER
    for(U i=0;i<n;i++){
        buf.pending[i].finish(buf.tables[i]);
        for(auto& c:buf.pending[i].cand)test(i,c.raw,c.z,*c.y,c.path);
    }
#endif
    r.probes+=visit;r.skip+=drop;
    r.right+=seconds()-stamp;
}
vector<Job> schedule(const Front& front,const Group& group,const vector<L>& left,const vector<L>& right){
    vector<Job> jobs;
    for(U e=0;e<N;e++){
        if(orderH[e]!=1||!left[e]||left[e]>4194304)continue;
        auto a=group.destination(e);
        if(orderH[a.first]==1&&right[a.first])jobs.push_back({e,a.first,a.second,left[e],right[a.first]});
    }
    auto score=[](Job j){return double(j.n)*j.m/(3*j.n+j.m);};
    sort(jobs.begin(),jobs.end(),[&](Job a,Job b){return score(a)==score(b)?a.e<b.e:score(a)>score(b);});
    return jobs;
}
void summarize(const Batch& batch,const MultiCounts& r){
    cout<<"joint width "<<batch.size()<<" builds_each "<<r.p[0].builds<<" probes "<<r.probes
        <<" skipped_each "<<r.p[0].skipBuild<<" dropped "<<r.skip
        <<" build_s "<<r.left<<" probe_s "<<r.right<<" total_s "<<r.left+r.right<<endl;
    for(U i=0;i<batch.size();i++){
        auto& z=r.p[i];cout<<"partition "<<batch[i].t[0].id<<" qualified "<<z.qual
            <<" exact "<<z.exact<<" matches "<<z.matched<<" distinct "<<z.hits.size()<<endl;
    }
}
void controls(const Front& front,const Batch& parts,const vector<Job>& all,Scratch& buf){
    vector<Job> jobs;
    for(auto e:pinned){
        auto it=find_if(all.begin(),all.end(),[&](Job a){return a.e==e;});
        check(it!=all.end(),"missing control task");
        jobs.push_back(*it);
    }
    // Include a disjoint inexpensive opening slice for a timing comparison.
    for(auto a:all){
        if(jobs.size()>=32)break;
        if(find(begin(pinned),end(pinned),a.e)==end(pinned))jobs.push_back(a);
    }
    MultiCounts r;
    for(auto a:jobs)joint(front,parts,a,buf,r);
    summarize(parts,r);
    double cost=0;
    for(U i=0;i<parts.size();i++){
        Result ref;
        run<2,true>(front,8,parts[i],jobs,ref,true);
        const auto& s=r.p[i];
        check(s.builds==ref.builds&&s.skipBuild==ref.skipBuild&&r.probes==ref.probes&&r.skip==ref.skipProbe,
              "incorrect coverage");
        #ifndef SIX_MULTI_BLOCK
        check(s.qual==ref.qual,"different filter admission");
#endif
        check(s.exact==ref.exact&&s.matched==ref.matched&&s.hits==ref.hits,
              "independent reference mismatch");
        cost+=ref.time;
    }
    for(U id:{10614,10661,10663,11344,11345})check(r.p[0].hits.count(id),"missing planted result");
    ofstream checked("controls");
    for(auto [id,h]:r.p[0].hits)checked<<id<<" 11 12 "<<h[0]<<" "<<h[1]<<" "<<h[2]<<endl;
    check(checked.good(),"control save");
    cout<<"controls passed sequential_s "<<cost<<" speedup "<<cost/(r.left+r.right)<<endl;
    memory();
}
void load(Front& front,vector<Batch>& sets){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);
    U n;read(f,n);check(n>1&&n<=32,"batches");sets.resize(n);
    for(auto& b:sets){
        U w;read(f,w);check(w>0&&w<=8,"group width");b.resize(w);
        for(auto& group:b)group.readGroup(f);
    }
    check(f.peek()==EOF,"model tail"); buildMoves();buildGraph();setup();
    front=shell(8);
}
}
int main(int argc,char** argv){
    using namespace multimix;
    check(argc==3,"arguments");threads=1;
    U skip=stoul(argv[1]),limit=stoul(argv[2]);
    Front front;vector<Batch> sets;load(front,sets);
    auto left=weights(front),right=weights(front,4);
    Scratch buf;
    ofstream matches("matches");
    for(U j=0;j<sets.size();j++){
        const auto& b=sets[j];
        auto jobs=schedule(front,b[0],left,right);
        if(!j){controls(front,b,jobs,buf);continue;}
        check(skip<jobs.size(),"bad offset");
        U n=min<U>(limit,jobs.size()-skip);
        cout<<"batch "<<j<<" tasks "<<n<<" offset "<<skip<<" started_s "<<seconds()<<endl;
        MultiCounts r;
        for(U i=0;i<n;i++){
            auto t=jobs[skip+i];joint(front,b,t,buf,r);
            if((i+1)%64==0){cout<<"completed "<<(i+1)<<" elapsed_s "<<seconds()<<endl;memory();}
        }
        summarize(b,r);
        for(U i=0;i<b.size();i++)for(auto [id,h]:r.p[i].hits)
            matches<<id<<" 11 12 "<<h[0]<<" "<<h[1]<<" "<<h[2]<<endl;
        check(matches.good(),"save failed");
        memory();
    }
    cout<<"all checks passed seconds "<<seconds()<<endl;
}
