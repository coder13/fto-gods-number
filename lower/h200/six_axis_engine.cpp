// Small-footprint exact axis task executor. Sampling is not an exclusion.
// Use the same ordinary half-graph shell builder as six_half_sample.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main retained_half_main
#include "six_half_sample.cpp"
#undef main
#pragma clang diagnostic pop
#include "six_axis_join.hpp"
#include "six_axis_joint.hpp"
#include "six_axis_inward.hpp"
#include <random>
#include <sys/resource.h>
namespace axisjoin {
S invG[G][C],invH[2][8][C];
void inverseTables(){
    for(U g=0;g<G;g++)for(S c=0;c<C;c++)invG[g][symCorner[g][c]]=c;
    for(B group=0;group<=joint;group++)
        for(U h=0;h<8;h++)for(S c=0;c<C;c++)invH[group][h][config(group).corner[h][c]]=c;
    for(U g=0;g<G;g++)for(S c=0;c<C;c++)
        check(invG[g][symCorner[g][c]]==c&&flipCorner[symCorner[g][c]]==symCorner[g][flipCorner[c]],"ordinary pose");
    for(B group=0;group<=joint;group++)for(U h=0;h<8;h++)for(S c=0;c<C;c++){
        auto& v=config(group).corner[h];
        check(invH[group][h][v[c]]==c&&flipCorner[v[c]]==v[flipCorner[c]],"lifted pose");
    }
}
S backward(const Route& r,S x,B group=0){
    for(int i=r.n-1;i>=0;i--){
        auto a=r.links[i];
        x=invH[group][a.g/G][invG[a.g%G][x]];
        if(a.m<16)x=moveCorner[a.m^8][x];
    }
    return x;
}
struct Inverse{
    twist_fast::Shuffle shuffle;
    void build(const Route& r){
        State p=moves[16],c=moves[16];
        for(U j=0;j<r.n;j++){
            auto a=r.links[j];
            if(!a.g&&a.m==16)continue;
            auto before=p;
            U g=a.g%G,h=a.g/G;
            for(int k=36;k<60;k++)p[k]=before[moves[a.m][pos[g][k]]];
            for(int k=36;k<44;k++)c[k]=col[g][maps[h][c[k]]];
        }
        State ip{},ic{};
        for(int j=36;j<60;j++)ip[p[j]]=j;
        for(int j=36;j<44;j++)ic[c[j]]=j;
        twist_fast::Mapping map;map.build(moves[16],ip,ic);
        shuffle.build(map);
    }
    L apply(const Route& r,L x)const{return (L(backward(r,x>>48))<<48)|shuffle(x);}
    void verify(const Route& r,L x)const{
        check(r.forward(apply(r,x))==x,"row inverse");
    }
};
bool compatible(const Route& a,const Route& b,int low){
    return a.extra()+b.extra()+distance(a.cell,b.cell)<=2*low+3;
}
struct Metrics {
    L tasks=0,pre=0,retained=0,build=0,probe=0,skippedBuild=0,skippedProbe=0,passes=0,centers=0,phase=0,chunks=0,found[4]={};
    void add(const Metrics& b){
        tasks+=b.tasks;pre+=b.pre;retained+=b.retained;build+=b.build;probe+=b.probe;passes+=b.passes;centers+=b.centers;
        phase+=b.phase;chunks+=b.chunks;skippedBuild+=b.skippedBuild;skippedProbe+=b.skippedProbe;for(B i=0;i<4;i++)found[i]+=b.found[i];
    }
};
struct Matched {
    U id;
    B flip;
    array<Route,2> route;
    array<L,2> aligned;
};
atomic<U> recovered{0};
bool sparse=false;
ofstream hits;
void trace(const Route& r,L x,B group){
    for(int i=0;i<r.n;i++){
        auto a=r.links[i];
        x=payload(group,x,a);
        if(i>=1 && i<r.n-2){
            U e=r.links[i+1].from;
            record(hits,e,minimum(group,e,x));
        }
    }
    check(minimum(group,r.src,x)==x,"end not canonical");
    pathBack(hits,group,r.src,x,8);
}
void saveMatch(const Matched& m){
    U flag=1u<<m.flip;
    if(recovered.load()&flag)return;
    lock_guard<mutex> guard(protect);
    if(recovered.load()&flag)return;
    hits<<int(m.flip)<<" "<<m.id%4<<" "<<int(m.route[0].cell)<<" "<<int(m.route[1].cell)<<" ";
    record(hits,m.id/4,m.aligned[0]);hits<<endl;
    for(int s:{0,1})trace(m.route[s],m.aligned[s],m.flip/2);
    check(hits.good(),"route write");
    recovered.fetch_or(flag);
    cout<<"candidate "<<int(m.flip)<<" task "<<m.id<<" elapsed_s "<<seconds()<<endl;
}
struct CenterTable {
    Filter filter;
    vector<L> rows;
    size_t mask;
    static constexpr L empty=~L(0);
    void reserve(L n){
        check(n<=8000000,"build over cap");
        size_t m=8;while(m<2*n)m*=2;
        rows.assign(m,empty);mask=m-1;
        filter.reset(n);
    }
    inline size_t slot(L x)const{return ((x*0x9e3779b97f4a7c15ULL)>>32)&mask;}
    inline void insert(L x,U i){
        filter.add(x);
        L key=x|(L(i)<<48);
        size_t j=slot(x);
        while(rows[j]!=empty && rows[j]!=key)j=(j+1)&mask;
        rows[j]=key;
    }
};
// Store only the center and the route number. On an exact center
// collision, revisit that route's entire bucket for all corner choices.
template<class F> Metrics execute(const Layer& shell,U id,const vector<Route>& lhs,const vector<Route>& rhs,
                                 int low,F callback){
    Metrics stats;stats.tasks=1;
    if(lhs.empty()||rhs.empty())return stats;
    thread_local CenterTable table;
    thread_local Filter preview;
    thread_local Bucket selected;
    if(sparse){
        L population=0;
        for(auto& r:rhs)population+=shell[r.src].size();
        preview.reset(population);
        for(auto& r:rhs){
            auto& rows=shell[r.src];
            auto [lo,hi]=inwardcut::excluded(shell,r);
            Inverse p;p.build(r);p.verify(r,rows[0]);
            for(U k=0;k<lo;k++)preview.add(p.shuffle(rows[k]));
            for(U k=hi;k<rows.size();k++)preview.add(p.shuffle(rows[k]));
            stats.pre+=rows.size()-(hi-lo);
        }
    }
    for(size_t start=0;start<lhs.size();){
        L n=0;
        size_t end=start;
        for(;end<lhs.size() && end-start<65535;end++){
            auto& r=lhs[end];
            auto [lo,hi]=inwardcut::excluded(shell,r);
            L k=shell[r.src].size()-(hi-lo);
            if(!sparse&&n+k>8000000)break;
            n+=k;
        }
        check(end>start,"single source bucket over cap");
        if(sparse)selected.clear();else table.reserve(n);
        stats.chunks++;
        vector<Inverse> plans(end-start);
        for(size_t j=start;j<end;j++){
            auto& r=lhs[j];auto& rows=shell[r.src];
            auto [lo,hi]=inwardcut::excluded(shell,r);
            // Split only when even the remaining capacity cannot hold
            // all potentially retained centers from this route.
            if(sparse&&selected.size()+rows.size()-(hi-lo)>8000000){
                check(j>start,"sparse route over cap");
                end=j;break;
            }
            auto& p=plans[j-start];p.build(r);p.verify(r,rows[0]);
            auto insert=[&](L v){
                if(!sparse)table.insert(v,j-start);
                else if(preview.maybe(v))selected.push_back(v|(L(j-start)<<48));
            };
            for(U k=0;k<lo;k++)insert(p.shuffle(rows[k]));
            for(U k=hi;k<rows.size();k++)insert(p.shuffle(rows[k]));
            stats.build+=rows.size()-(hi-lo);stats.skippedBuild+=hi-lo;
        }
        if(sparse){
            table.reserve(selected.size());
            stats.retained+=selected.size();
            for(L entry:selected)table.insert(entry&MASK,entry>>48);
        }else stats.retained+=n;
        for(auto& b:rhs){
            auto& rows=shell[b.src];
            Inverse pb;pb.build(b);pb.verify(b,rows[0]);
            auto [lo,hi]=inwardcut::excluded(shell,b);
            stats.probe+=rows.size()-(hi-lo);stats.skippedProbe+=hi-lo;
            for(U k=0;k<rows.size();k++){
                if(k==lo){k=hi;if(k==rows.size())break;}
                L y=rows[k];
                L v=pb.shuffle(y);
                if(!table.filter.maybe(v))continue;
                ++stats.passes;
                for(size_t i=table.slot(v);table.rows[i]!=CenterTable::empty;i=(i+1)&table.mask){
                    L entry=table.rows[i];
                    if((entry&MASK)!=v)continue;
                    ++stats.centers;
                    U j=entry>>48;
                    auto& a=lhs[j+start];
                    if(!compatible(a,b,low))continue;
                    ++stats.phase;
                    auto& pa=plans[j];
                    auto compare=[&](B group,L x,L right){
                        S t=backward(b,right>>48,group),s=backward(a,x>>48,group);
                        if(s!=t&&flipCorner[s]!=t)return;
                        Matched m;
                        m.id=id;m.flip=2*group+(s!=t);
                        m.route[a.side]=a;m.route[b.side]=b;
                        m.aligned[a.side]=(L(s)<<48)|v;m.aligned[b.side]=(L(t)<<48)|v;
                        auto forward=[&](const Route& r,L val){
                            for(U k=0;k<r.n;k++)val=payload(group,val,r.links[k]);
                            return val;
                        };
                        check(a.side!=b.side&&forward(a,m.aligned[a.side])==x&&forward(b,m.aligned[b.side])==right,"bad match");
                        ++stats.found[m.flip];callback(m);
                    };
                    if(&shell==&united){
                        for(B group:{0,1}){
                            const auto& real=history(group)[8];
                            for(L x:real[a.src])if(pa.shuffle(x)==v)
                                for(L right:real[b.src])if(pb.shuffle(right)==v)compare(group,x,right);
                        }
                    }else for(L x:shell[a.src])if(pa.shuffle(x)==v)compare(0,x,y);
                }
            }
        }
        start=end;
    }
    return stats;
}
Metrics process(const Layer& shell,Job job,int low){
    B a=job.sides[1].rows<job.sides[0].rows;
    if(sparse)a=1-a;
    auto left=routes(shell,job,a,low),right=routes(shell,job,1-a,low);
    auto stats=execute(shell,job.id,left,right,low,saveMatch);
    check(stats.build+stats.skippedBuild==job.sides[a].rows&&stats.probe+stats.skippedProbe==job.sides[1-a].rows*stats.chunks,"work count");
    return stats;
}
}
namespace axisjoin {
void test(const Layer& shell,const vector<Job>& jobs,int low){
    // Plant one actual physical payload on each side of the same
    // canonical edge. Shift by arbitrary phases, then compare only
    // those two specified routes. Try every arrangement including
    // excluded 3+2+3 cases and a differing center.
    U checked=0;
    Layer planted(spec.expected);
    for(auto j:{jobs[0],jobs[jobs.size()/2],jobs.back()}){
        auto a=routes(shell,j,0,low),b=routes(shell,j,1,low);
        array<const Route*,18> left{},right{};
        for(auto& r:a)left[2*r.cell+r.extra()-low]=&r;
        for(auto& r:b)right[2*r.cell+r.extra()-low]=&r;
        for(auto l:left)for(auto r:right)if(l&&r&&l->src!=r->src){
            for(U v=0;v<3;v++){
                L x=pack(control[1]),y=v==0?x:v==1?((L(flipCorner[x>>48])<<48)|(x&MASK)):pack(control[2]);
                check(v<2||((x^y)&MASK),"identical negative");
                planted[l->src].push_back(l->forward(x));
                planted[r->src].push_back(r->forward(y));
                U cost=l->extra()+r->extra();
                for(B k:{1,3})cost+=(l->cell/k)%3!=(r->cell/k)%3;
                bool ok=cost<=2*low+3&&v<2;
                auto got=execute(planted,j.id,{*l},{*r},low,[&](const Matched& m){
                    check(m.flip==v&&m.aligned[0]==x&&m.aligned[1]==y,"planted wrong match");
                });
                check(got.found[0]+got.found[1]==ok,"planted mismatch");
                planted[l->src].clear();planted[r->src].clear();checked++;
            }
        }
    }
    check(checked>1000,"too few controls");
    cout<<"planted comparisons "<<checked<<endl;
}
void report(const Metrics& r,double time){
    cout<<"jobs "<<r.tasks<<" chunks "<<r.chunks<<" builds "<<r.build
        <<" skipped_build "<<r.skippedBuild<<" skipped_probe "<<r.skippedProbe<<" preview "<<r.pre<<" table_inputs "<<r.retained<<" probes "<<r.probe<<" filter "<<r.passes<<" exact_center "<<r.centers
        <<" phase "<<r.phase<<" base "<<r.found[0]<<" flip "<<r.found[1]
        <<" other "<<r.found[2]<<" other_flip "<<r.found[3]<<" kernel_s "<<time<<" elapsed_s "<<seconds()<<endl;
}
void run(int argc,char** argv){
    check(argc==11,"threads low count seed offset inward ranked wanted sparse compare");
    bool compare=stoi(argv[10]);
    sparse=stoi(argv[9]);
    threads=stoi(argv[1]);int low=stoi(argv[2]);
    U count=stoul(argv[3]),seed=stoul(argv[4]),offset=stoul(argv[5]);
    check(threads>0&&threads<=2&&(low>=0&&low<=2),"limits");
    bool inward=stoi(argv[6]),ranked=stoi(argv[7]);U wanted=stoul(argv[8]);
    setup();prepare();inverseTables();checkShort();
    if(inward)inwardcut::prepare();
    partition(false);
    U axisCount=roots.size();
    partition(true);
    cout<<"axis components "<<axisCount<<" fixed "<<2*roots.size()-axisCount<<" paired "<<roots.size()<<endl;
    ifstream controls("tasks");
    U expected,fixed;
    controls>>expected>>fixed;
    check(controls.good()&&expected==axisCount&&fixed==2*roots.size()-axisCount,"axis Burnside discrepancy");
    checkCells();
    const Layer& shell=joint?united:hist[8];
    auto jobs=schedule(shell,low);
    vector<Job> selected;
    U m;
    while(controls>>m){
        Edge x;for(B& c:x){U k;controls>>k;c=k;}
        check(bool(controls)&&m<16,"control parse");
        auto [rep,g]=graph.canonical(x);
        U id=4*graph.index.at(edgeCode(rep))+axis(turn(g,m));
        auto i=find_if(jobs.begin(),jobs.end(),[&](Job j){return j.id==parent[id];});
        check(i!=jobs.end(),"control port");
        cout<<"control task "<<i->id<<" rank "<<i-jobs.begin()<<" size "<<i->size()<<endl;
        if(none_of(selected.begin(),selected.end(),[&](Job j){return j.id==i->id;}))selected.push_back(*i);
    }
    check(!compare||!wanted,"comparison requires a fixed sample");
    test(shell,jobs,low);
    hits.open("matches");check(hits.good(),"results");
    if(!selected.empty()){
        Metrics controls;double start=seconds();
        for(auto job:selected)controls.add(process(shell,job,low));
        report(controls,seconds()-start);
    }
    if(ranked){
        check(!seed,"ranked with seed");
        auto score=[](const Job& j){
            double a=j.small(),b=j.size()-a;
            return a*b/(4*a+b*((L(a)+7999999)/8000000));
        };
        sort(jobs.begin(),jobs.end(),[&](const Job& a,const Job& b){
            return score(a)==score(b)?a.id<b.id:score(a)>score(b);
        });
    }
    if(seed){
        check(count<=jobs.size()&&!offset,"strata");
        mt19937 rng(seed);
        for(U j=0;j<count;j++){
            U lo=j*jobs.size()/count,hi=(j+1)*jobs.size()/count;
            jobs[j]=jobs[lo+rng()%(hi-lo)];
        }
    }else{
        check(offset+L(count)<=jobs.size(),"interval");
        jobs.erase(jobs.begin(),jobs.begin()+offset);
    }
    jobs.resize(count);
    ofstream times("times.tsv");
    vector<Metrics> prior;
    for(int iteration=0;iteration<=(compare?1:0);iteration++){
    cout<<"mode "<<(sparse?"sparse":"dense")<<" inward "<<inward<<" ranked "<<ranked<<" offset "<<offset<<" count "<<count<<" seed "<<seed<<" threads "<<threads<<endl;
    if(!iteration)times<<"mode\tindex\tid\tbuild\tprobe\tchunks\tcenter\tphase\tbase\tflip\tother\tother_flip\tworker_s\n";
    double start=seconds();
    atomic<U> cursor{0},done{0};
    vector<Metrics> results(count);
    parallel(threads*64,[&](U tid){
        if(tid%64)return;
        for(;;){
            if(wanted&&(recovered.load()&wanted)==wanted)break;
            U i=cursor.fetch_add(1);
            if(i>=count)break;
            double begin=seconds();
            auto s=process(shell,jobs[i],low);
            results[i]=s;
            lock_guard<mutex> guard(protect);
            times<<sparse<<'\t'<<i<<'\t'<<jobs[i].id<<'\t'<<s.build<<'\t'<<s.probe<<'\t'<<s.chunks<<'\t'<<s.centers<<'\t'<<s.phase<<'\t'<<s.found[0]<<'\t'<<s.found[1]<<'\t'<<s.found[2]<<'\t'<<s.found[3]<<'\t'<<seconds()-begin<<'\n';
            if(!(++done%(ranked?32:256)))cout<<"done "<<done.load()<<" elapsed_s "<<seconds()<<endl;
        }
    });
    Metrics total;
    for(auto& r:results)total.add(r);
    check((total.tasks==count||(wanted&&(recovered.load()&wanted)==wanted))&&times.good()&&hits.good(),"task count or I/O");
    report(total,seconds()-start);
    if(iteration){
        for(U i=0;i<count;i++){
            auto a=prior[i],b=results[i];
            check(equal(begin(a.found),end(a.found),begin(b.found)),"different hit totals");
            if(joint)check(a.centers==b.centers&&a.phase==b.phase,"different center totals");
        }
        cout<<"per-task comparison passed "<<count<<endl;
    }
    if(compare&&!iteration){prior=std::move(results);sparse=!sparse;}
    }
    rusage usage{};
    check(getrusage(RUSAGE_SELF,&usage)==0,"rusage");
    cout<<"maxrss "<<usage.ru_maxrss<<endl;
}
}
int main(int argc,char** argv){axisjoin::run(argc,argv);}
