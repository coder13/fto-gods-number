#pragma once
// Requires six_half_sample.cpp's packed K0 layout. Each route runs from
// a common canonical edge, first shifting by two powers of the chosen
// opposite faces (with optional translation on side 1), then extending
// away from the midpoint. At the end select EVERY shell edge tie.
namespace axisjoin {
using namespace hsample;
constexpr B faces[4]={0,1,2,4};
constexpr B axis(B m){constexpr B a[8]={0,1,2,2,3,3,1,0};return a[m&7];}
inline B turn(S g,B m){return m==16?16:graph.undoMove[g%G][m]^8;}
inline B power(B m,B k){return k==0?16:k==1?m:m^8;}
inline B mapped(S g,B a){return axis(turn(g,faces[a]));}
inline B distance(B a,B b){return (a%3!=b%3)+(a/3!=b/3);}
vector<U> parent,roots;
U root(U x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;}
void join(U i,U j){i=root(i);j=root(j);parent[max(i,j)]=min(i,j);}
void partition(bool useTarget){
    parent.resize(4*spec.expected);
    iota(parent.begin(),parent.end(),0);
    for(U e=0;e<spec.expected;++e)for(B t=0;t<4;t++){
        U i=4*e+t;
        auto add=[&](sixhalf::Arc a){join(i,4*a.to+mapped(a.g,t));};
        for(S g:graph.ties[e])join(i,4*e+mapped(g,t));
        // The two positive generators at arbitrary frames need not
        // point consistently. Include all four for an explicit closure.
        for(B m=0;m<16;m++)if(axis(m)==t)add(graph.out[e][m]);
        if(useTarget)add(graph.translatedOut[e][16]);
    }
    roots.clear();
    for(U i=0;i<parent.size();i++)if(root(i)==i)roots.push_back(i);
}
struct Route {
    array<A,6> links{};
    U src=0; // shell edge
    B n=0,side=0,cell=0,blocked=0;
    void push(B m,bool translated=false){
        auto v=translated?graph.translatedOut[src][m]:graph.out[src][m];
        links[n++]={src,v.g,m};src=v.to;
    }
    B extra()const{return n-3;} // exclude both phase actions and terminal tie
    L forward(L x)const{
        for(U i=0;i<n;i++)x=act(x,links[i]);
        return x;
    }
};
inline Route beginRoute(U id,B side,B cell){
    B a=faces[id%4],b=halfprune::opposite[a];
    Route p;
    p.src=id/4;p.side=side;p.cell=cell;
    p.push(power(a,cell/3),side);
    B w=turn(p.links[0].g,power(b,cell%3));
    p.push(w);
    p.blocked=mapped(p.links[1].g,mapped(p.links[0].g,id%4));
    check(parent[4*p.src+p.blocked]==id,"wrong phase component");
    return p;
}
// Counts independent of path enumeration: normal words decompose into
// axis blocks of one or two moves, with consecutive axes distinct.
struct Count{
    L rows=0,plans=0;
    Count& operator+=(Count a){rows+=a.rows;plans+=a.plans;return *this;}
    Count operator-(Count b)const{return {rows-b.rows,plans-b.plans};}
    bool operator==(Count b)const{return rows==b.rows&&plans==b.plans;}
};
using LayerMass=vector<array<Count,4>>;
struct Job{
    U id;
    array<Count,2> sides{};
    L size()const{return sides[0].rows+sides[1].rows;}
    L small()const{return min(sides[0].rows,sides[1].rows);}
};
vector<Job> schedule(const Layer& shell,int low){
    vector<LayerMass> dp(low+2,LayerMass(spec.expected));
    for(U e=0;e<spec.expected;e++){
        L ties=1+graph.ties[e].size();
        dp[0][e].fill({shell[e].size()*ties,shell[e].empty()?0:ties});
    }
    for(int k=1;k<=low+1;k++)for(U e=0;e<spec.expected;e++){
        array<Count,4> first{};
        for(B m=0;m<16;m++){
            B a=axis(m);
            auto p=graph.out[e][m];
            first[a]+=dp[k-1][p.to][mapped(p.g,a)];
            if(k>=2&&(m&7)==faces[a]){
                for(B z=1;z<=2;z++){
                    B second=turn(p.g,power(halfprune::opposite[m&7],z));
                    auto q=graph.out[p.to][second];
                    first[a]+=dp[k-2][q.to][mapped(q.g,axis(second))];
                }
            }
        }
        Count sum;for(auto v:first)sum+=v;
        for(B j=0;j<4;j++)dp[k][e][j]=sum-first[j];
    }
    vector<Job> jobs;
    L lo=0,hi=0,all=0,plans=0,small=0;
    for(U id:roots){
        Job job{id};
        for(B side=0;side<2;side++)for(B cell=0;cell<9;cell++){
            auto p=beginRoute(id,side,cell);
            auto a=dp[low][p.src][p.blocked],b=dp[low+1][p.src][p.blocked];
            lo+=a.rows;hi+=b.rows;
            job.sides[side]+=a;job.sides[side]+=b;
        }
        all+=job.size();small+=job.small();
        plans+=job.sides[0].plans+job.sides[1].plans;
        jobs.push_back(job);
    }
    sort(jobs.begin(),jobs.end(),[](Job a,Job b){
        return a.size()==b.size()?a.id<b.id:a.size()<b.size();
    });
    cout<<"extensions "<<low<<".."<<low+1<<" tasks "<<jobs.size()<<" visits "<<all
        <<" shorter "<<lo<<" longer "<<hi<<" smaller_side "<<small<<" plans "<<plans<<endl;
    cout<<"visit quantiles";
    for(int pct:{0,10,25,50,75,90,99,100})cout<<" "<<pct<<"%="<<jobs[(jobs.size()-1)*pct/100].size();
    cout<<endl;
    return jobs;
}
template<class F> void extend(const Layer& shell,Route p,int remaining,bool priorPair,F& emit){
    if(!remaining){
        if(shell[p.src].empty())return;
        auto tie=[&](S g){
            p.links[p.n++]={p.src,g,16};emit(p);--p.n;
        };
        tie(0);for(S g:graph.ties[p.src])tie(g);
        return;
    }
    for(B m=0;m<16;m++){
        bool paired=false;
        if(p.n==2){
            if(axis(m)==p.blocked)continue;
        }else{
            auto status=halfprune::boundary(graph,p.links[p.n-1],{p.src,0,m});
            if(status==halfprune::reject||(priorPair&&status==halfprune::pair))continue;
            paired=status==halfprune::pair;
        }
        Route q=p;q.push(m);
        extend(shell,q,remaining-1,paired,emit);
    }
}
vector<Route> routes(const Layer& shell,Job j,B side,int low){
    vector<Route> result;
    result.reserve(j.sides[side].plans);
    L count=0;
    auto add=[&](const Route& p){count+=shell[p.src].size();result.push_back(p);};
    for(B cell=0;cell<9;cell++)for(int k=low;k<=low+1;k++)
        extend(shell,beginRoute(j.id,side,cell),k,false,add);
    check(j.sides[side]==Count{count,result.size()},"DP disagreement");
    return result;
}
}
