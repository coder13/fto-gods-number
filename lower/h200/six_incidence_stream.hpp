// Single-bucket test. Both sides start with the lifted shell for simplicity.
// On the right, repeated projections and some prior colored layers are
// deliberately allowed. This does not discard any depth-eight color row.
#include "six_incidence_counts.hpp"
template<class F> void leftRows(const Front& shell,U f,const Incidence& r,bool prune,F fn){
    auto& t=variants[r.v];
    iterate(shell,r.e,[&](const Path& path,const vector<Lift>& rows){
        if(prune&&!ordered(path))return;
        Plan plan;plan.build(path,t.t,r.g);
        for(auto& x:rows){
            S k=x.row>>48;
            for(auto m:path)k=symCorner[m.g][moveCorner[m.m][k]];
            L row=(L(symCorner[r.g][t.pose[k]])<<48)|plan.fast(x.site);
            fn(normalize(f,row));
        }
    });
}
template<class F>void rightRows(const Front& shell,U f,bool prune,F fn){
    for(auto a:incoming[f])for(auto b:incoming[a.from])
    for(auto c:incoming[b.from])for(auto d:incoming[c.from]){
        auto& rows=shell[d.from];
        if(rows.empty())continue;
        array<Link,4> path={d,c,b,a};
        if(prune&&!ordered(path))continue;
        State p=moves[16],colmap=moves[16];
        for(auto l:path){
            p=mul(p,mul(moves[l.m],pos[l.g]));
            for(int j=36;j<44;j++)colmap[j]=col[l.g][colmap[j]];
        }
        twist_fast::Mapping map;map.build(moves[16],p,colmap);
        twist_fast::Shuffle plan;plan.build(map);
        for(auto& x:rows){
            S k=x.row>>48;
            for(auto l:path)k=symCorner[l.g][moveCorner[l.m][k]];
            fn(normalize(f,(L(k)<<48)|plan(x.row)));
        }
    }
}
vector<L> propagate(vector<L> before){
    vector<L> after(N);
    for(U i=0;i<N;i++)for(auto j:incoming[i])after[i]+=before[j.from];
    return after;
}
void testStream(L token){
    auto [f,expected]=ordinary(mul(solved,permutation(token,12)));
    Front shell(N);
    vector<L> n(N);
    labeled::expand(8,[&](U e,const vector<Lift>& v){shell[e]=v;n[e]=v.size();});
    const auto initial=n;
    for(bool prune:{false,true}){
    n=initial;
    vector<L> probes(N);
    if(prune)prunedCounts(n,probes);
    else{
        for(int j=0;j<3;j++)n=propagate(std::move(n));
        probes=propagate(n);
    }
    vector<L> builds(N);
    L repeated=0;
    for(U i=0;i<N;i++){
        for(auto j:reverseEdges[i])builds[i]+=n[j.e];
        repeated+=reverseEdges[i].size()*probes[i];
    }
    L size=builds[f];
    cout<<"f "<<f<<" incoming "<<reverseEdges[f].size()<<" builds "<<size<<" probes "<<probes[f]<<endl;
    sort(builds.begin(),builds.end());
    cout<<"pruned "<<prune<<" total left "<<accumulate(builds.begin(),builds.end(),L(0))
        <<" p99 "<<builds[N*99/100]<<" max "<<builds.back()<<" right "<<accumulate(probes.begin(),probes.end(),L(0))
        <<" repeated "<<repeated<<" above 8M "<<(builds.end()-upper_bound(builds.begin(),builds.end(),8388608))<<endl;
    check(size<16000000,"example memory");
    set<L> baseline;
    for(bool joint:{false,true}){
        double start=seconds();
        L l=0,r=0;
        set<L> found;
        auto& jobs=reverseEdges[f];
        for(U i=0;i<(joint?1:jobs.size());i++){
            Keys table;
            table.clear(joint?size:n[jobs[i].e]);
            for(U j=i;j<(joint?jobs.size():i+1);j++){
                leftRows(shell,f,jobs[j],prune,[&](L row){table.insert(row);l++;});
            }
            rightRows(shell,f,prune,[&](L row){if(table.has(row))found.insert(row);r++;});
        }
        check(l==size&&r==probes[f]*(joint?1:jobs.size()),"coverage");
        check(found.count(expected),"planted meeting missing");
        if(!joint)baseline=found;
        else check(found==baseline,"transposed difference");
        cout<<"joint "<<joint<<" left "<<l<<" right "<<r<<" meetings "<<found.size()<<" seconds "<<seconds()-start<<endl;
    }
    }
    rusage usage{};
    check(getrusage(RUSAGE_SELF,&usage)==0,"usage");
    cout<<"peak rss "<<usage.ru_maxrss<<endl;
}
