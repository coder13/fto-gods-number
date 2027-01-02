// Positive-only tests for all starting corners and 24 x 24 center palettes.
// No certificates or evidence are written outside the temporary directory.
#ifdef __clang__
#pragma clang diagnostic ignored "-Wreturn-type"
#endif
#define main lifted_reference
#include "six_lifted_shell.cpp"
#undef main
#include "six_incidence_counts.hpp"
#include <map>
#include <set>
using LongPath=array<Link,4>;
using Family=array<State,48>;
array<S,48> orient;
Family body[2];
State base[2],ic[G],ip[G];
struct Inc{U e;S g;B v;};
vector<Inc> dest[N];
vector<L> build,probeN,loadLeft;
constexpr L odd=MASK/3;
constexpr L blue=odd&((1ULL<<12)-1|(((1ULL<<12)-1)<<18));
inline void order(L& a,L& b){L x=min(a,b);b=max(a,b);a=x;}
inline L palette(L mask,L x,L y){
    L a=mask&~x&~y,b=mask&x&~y,c=mask&~x&y,d=mask&x&y;
    order(a,b);order(c,d);order(a,c);order(b,d);order(b,c);
    return b|d|((c|d)<<1);
}
inline L quotient(L row){
    L x=row&odd,y=(row>>1)&odd;
    return palette(blue,x,y)|palette(odd^blue,x,y);
}
State inv(State x){
    State u{};for(U i=0;i<60;i++)u[x[i]]=i;
    check(mul(x,u)==moves[16],"permutation");return u;
}
void graph(){
    for(U i=0;i<G;i++){ic[i]=inv(col[i]);ip[i]=inv(pos[i]);}
    for(U i=0;i<24;i++)check(bool(blue&(1ULL<<(2*i)))==part(59-i),"palette mask");
    for(U e=0;e<N;e++)for(B v=0;v<48;v++){
        Edge raw;
        for(int j=0;j<12;j++)raw[j]=body[0][v][edges[e][j]];
        auto [canon,g]=canonical(raw);
        U f=edgeId.at(edgeCode(canon));dest[f].push_back({e,g,v});
    }
    map<U,U> degree,src;
    for(U f=0;f<N;f++){
        set<U> from;
        U mass=0;
        for(auto j:dest[f]){mass+=48/orderH[j.e];from.insert(j.e);}
        check(mass*orderH[f]==48*48,"mass");
        degree[dest[f].size()]++;src[from.size()]++;
    }
    cout<<"incidences";for(auto [x,n]:degree)cout<<" "<<x<<"="<<n;
    cout<<"\nsources";for(auto [x,n]:src)cout<<" "<<x<<"="<<n;
    cout<<endl;
}
void census(const Front& shell){
    build.resize(N);probeN.resize(N);loadLeft.resize(N);
    for(U i=0;i<N;i++)build[i]=shell[i].size();
    prunedCounts(build,probeN);
    L repeated=0;
    for(U f=0;f<N;f++){
        for(auto j:dest[f])loadLeft[f]+=build[j.e];
        repeated+=dest[f].size()*probeN[f];
    }
    auto describe=[](vector<L> a){
        sort(a.begin(),a.end());
        cout<<"total "<<accumulate(a.begin(),a.end(),L(0))<<" p50 "<<a[N/2]<<" p99 "<<a[N*99/100]<<" max "<<a.back()<<endl;
    };
    cout<<"left ";describe(loadLeft);
    cout<<"right ";describe(probeN);
    cout<<"repeated right "<<repeated<<endl;
}
struct RightPlan{LongPath path;};
struct Entry{L raw;U row,route;};
struct Right{
    vector<RightPlan> plans;
    vector<Entry> table;
    size_t mask;
    L n=0;
    size_t slot(L h)const{return ((h*0x9e3779b97f4a7c15ULL)>>32)&mask;}
    void buildIndex(const Front& shell,U f){
        check(orderH[f]==1&&probeN[f]<=2097152,"ordinary right budget");
        size_t m=8;while(m<2*probeN[f])m*=2;
        mask=m-1;table.assign(m,{~L(0),0,0});
        for(auto a:incoming[f])for(auto b:incoming[a.from])
        for(auto c:incoming[b.from])for(auto d:incoming[c.from]){
            LongPath path={d,c,b,a};
            if(!ordered(path))continue;
            auto& rows=shell[d.from];if(rows.empty())continue;
            State p=moves[16],cm=moves[16];
            for(auto l:path){
                p=mul(p,mul(moves[l.m],pos[l.g]));
                for(int j=36;j<44;j++)cm[j]=col[l.g][cm[j]];
            }
            twist_fast::Mapping map;map.build(moves[16],p,cm);
            twist_fast::Shuffle plan;plan.build(map);
            U index=plans.size();plans.push_back({path});
            for(U i=0;i<rows.size();i++){
                L raw=plan(rows[i].row),key=quotient(raw);
                auto ix=slot(key);
                while(table[ix].raw!=~L(0))ix=(ix+1)&mask;
                table[ix]={raw,i,index};n++;
            }
        }
        check(n==probeN[f],"right count");
    }
};
struct Match{U v,g;L left,right;};
struct Results{
    map<State,Match> hits;
    set<array<B,24>> groups;
    L matchesSeen=0,scanned=0,original=0;
    void record(U family,const Inc& a,L l,L r,bool same){
        State right=mul(solved,permutation(r,12));
        State left=permutation(l,11);
        State x=mul(ic[a.g],mul(right,ip[a.g]));
        State t=mul(x,inv(left));
        S v=orient[a.v];
        State input=mul(ic[v],mul(t,ip[v]));
        check(equal(input.begin()+24,input.begin()+36,base[family].begin()+24),"wrong edge");
        check(quotient(pack(input))==quotient(pack(base[family])),"wrong partition");
        check(same==equal(input.begin()+36,input.end(),base[family].begin()+36),"assignment error");
        check(mul(col[a.g],mul(t,mul(left,pos[a.g])))==right,"replay");
        if(!hits.emplace(input,Match{a.v,a.g,l,r}).second)return;
        array<B,24> centers;copy_n(input.begin()+36,24,centers.begin());groups.insert(centers);
        original+=same;
    }
    void save(U family){
        ofstream out("hits"+to_string(family));
        for(auto& [x,h]:hits)out<<h.v<<" "<<h.g<<" "<<h.left<<" "<<h.right<<"\n";
        check(out.good(),"write");
    }
};
void search(const Front& shell,U f,const Right& right,Results *res,U count){
    double start=seconds();
    for(auto j:dest[f]){
        iterate(shell,j.e,[&](const Path& path,const vector<Lift>& rows){
            if(!ordered(path))return;
            Plan plan[2];
            for(U t=0;t<count;t++){
                plan[t].build(path,body[t][j.v],j.g);
                res[t].scanned+=rows.size();
            }
            for(auto& x:rows)for(U t=0;t<count;t++){
                L raw=plan[t].fast(x.site),key=quotient(raw);
                for(auto i=right.slot(key);right.table[i].raw!=~L(0);i=(i+1)&right.mask){
                    auto& q=right.table[i];
                    if(quotient(q.raw)!=key)continue;
                    res[t].matchesSeen++;
                    auto& p=right.plans[q.route].path;
                    auto& y=shell[p[0].from][q.row];
                    res[t].record(t,j,pathword(x,8,path),pathword(y,8,p),raw==q.raw);
                }
            }
        });
    }
    cout<<"left seconds "<<seconds()-start<<endl;
}
int main(int argc,char** argv){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);read(f,base);read(f,orient);
    check(f.peek()==EOF,"trailing input");
    buildMoves();buildGraph();setup();
    for(U i=0;i<2;i++)for(U v=0;v<48;v++){
        S g=orient[v];
        body[i][v]=mul(col[g],mul(base[i],pos[g]));
        check(equal(body[i][v].begin()+24,body[i][v].begin()+36,body[0][v].begin()+24),"alignment");
    }
    graph();
    Front shell(N);
    labeled::expand(8,[&](U e,const vector<Lift>& v){shell[e]=v;});
    census(shell);
    U take=argc>1?stoul(argv[1]):1;
    U count=2;
    Results res[2];
    L left=0;
    for(U i=0;i<take;i++){
        U job=0,skip=i;
        for(;job<N;job++){
            if(orderH[job]!=1||probeN[job]<1300000||probeN[job]>1600000||loadLeft[job]<5000000||loadLeft[job]>6600000)continue;
            if(!skip--)break;
        }
        check(job<N,"no such job");
        double stamp=seconds();
        Right right;right.buildIndex(shell,job);
        cout<<"edge "<<job<<" built "<<right.n<<" in "<<seconds()-stamp<<endl;
        left+=loadLeft[job];
        search(shell,job,right,res,count);
        for(U t=0;t<count;t++){
            auto& s=res[t];check(s.scanned==left,"left count");
            cout<<"family "<<t<<" scanned "<<s.scanned<<" matches "<<s.matchesSeen<<" unique "<<s.hits.size()
                <<" assignments "<<s.groups.size()<<" original "<<s.original<<endl;
        }
    }
    for(U t=0;t<count;t++)res[t].save(t);
    rusage usage{};check(!getrusage(RUSAGE_SELF,&usage),"memory");
    cout<<"worker "<<seconds()<<" rss "<<usage.ru_maxrss<<endl;
}
