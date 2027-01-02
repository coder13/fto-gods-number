// Given two entry points in the same B block, which pairs of suffix
// radii can cover the block? Test all relative placements of the entries.
#define main directVolume
#include "six_axis_volume.cpp"
#undef main

namespace pairs {
constexpr U N=933120;
using Path=vector<B>;
struct Table {
    vector<array<U,8>> next;
    vector<B> cost;
    vector<Path> path;
    vector<U> shell[12];

    explicit Table(const Group& h) : next(N),cost(N,255),path(N) {
        cost[0]=0;
        vector<U> q{0};
        for(size_t i=0;i<q.size();i++){
            auto x=q[i];
            shell[cost[x]].push_back(x);
            for(int j=0;j<8;j++){
                int v=array<int,4>{1,3,9,27}[j%4];
                int t=x%81, k=t/v%3;
                U z=h.arcs[x/81][j]*81+t+v*((k+1+j/4)%3-k);
                next[x][j]=z;
                if(cost[z]!=255)continue;
                cost[z]=cost[x]+1;
                ck(cost[z]<=11,"diameter");
                q.push_back(z);path[z]=path[x];path[z].push_back(j);
            }
        }
        ck(q.size()==N,"unreachable");
        for(int i=0;i<12;i++)ck(shell[i].size()==h.total[i],"shell");
        // Check every arc against the actual 60-site permutations,
        // independently of the arithmetic used to advance the two factors.
        for(U x=0;x<N;x++){
            P p=prod(h.core[x/81],h.trits[x%81]);
            for(int j=0;j<8;j++){
                U z=next[x][j];
                ck(next[z][j^4]==x,"inverse");
                ck(prod(p,mv[F[1][j%4]+8*(j/4)])==prod(h.core[z/81],h.trits[z%81]),
                   "physical transition");
            }
        }
    }
    // Every possible second centre is y^-1. A point x is covered
    // from there iff y*x has length at most b. The candidates retained
    // after testing the complete complement are exact.
    void scan(int a,int b,bool direct){
        vector<U> live(N);iota(live.begin(),live.end(),0);
        U tested=0;
        if(!direct && b>=9){
            // Eliminate all y=z*x^{-1} with x and z outside the balls.
            // Even the largest of these products has only 2489^2 pairs.
            vector<B> bad(N);
            for(int d=11;d>a;d--)for(U x:shell[d]){
                ++tested;
                for(int e=11;e>b;e--)for(U z:shell[e]){
                    U y=z;
                    for(auto m=path[x].rbegin();m!=path[x].rend();m++)
                        y=next[y][*m^4];
                    bad[y]=1;
                }
            }
            live.erase(remove_if(live.begin(),live.end(),[&](U y){return bad[y];}),live.end());
        }else for(int d=11;d>a&&!live.empty();d--){
            for(auto x:shell[d]){
                U n=0;
                for(U y:live){
                    U z=y;
                    for(auto m:path[x])z=next[z][m];
                    if(cost[z]<=b)live[n++]=y;
                }
                live.resize(n);
                ++tested;
                if(live.empty())break;
            }
        }
        cout<<"pair "<<a<<" "<<b<<" "<<live.size()<<" "<<tested;
        if(live.size()){
            // Print one possible second centre as native moves.
            auto& v=path[live[0]];
            cout<<" ";
            for(auto it=v.rbegin();it!=v.rend();it++)
                cout<<"0123456789abcdef"[F[1][*it%4]+8*(1-*it/4)];
        }
        cout<<endl;
    }
};
}
#ifndef CHECKER_PAIRS_LIBRARY
int main(int argc,char** argv)try{
    ck(argc==1||(argc==2&&string(argv[1])=="--direct"),"optional --direct");
    setup();
    pairs::Table t(H[1]);
    for(int a=8;a<=10;a++)for(int b=a;b>=6;b--){
        t.scan(a,b,argc==2);
    }
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
