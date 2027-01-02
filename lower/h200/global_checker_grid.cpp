// Assign each covered state to its cheapest feasible B arrival, breaking ties by index.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<unsigned char,60>;
using C=array<unsigned char,24>;
C corners(const P& p){C a;copy_n(p.begin(),24,a.begin());return a;}
C inv(const C& p){C q;for(int i=0;i<24;i++)q[p[i]]=i;return q;}
C mul(const C& a,const C& b){C c;for(int i=0;i<24;i++)c[i]=a[b[i]];return c;}
#include "global_checker_conjugators.hpp"
template<class T>void readin(T& x){cin.read((char*)&x,sizeof x);assert(cin);}
using Pal=array<unsigned char,12>;
using U=unsigned char;
struct Label {int id;vector<int> via;};
using Bank=unordered_map<uint64_t,Label>;
uint64_t code(const P& x,const P& p,const Pal& sites){
    uint64_t k=0;for(int j:sites)k=8*k+(x[p[j]]-36);return k;
}
// Starting from any unseen palette, label its entire orbit and record
// all inverse transports to that chosen base.
const Label& label(Bank& dict,const P& x,const vector<P>& core,const Pal& a,const vector<int>& inverse){
    auto k=code(x,core[0],a);
    if(!dict.count(k)){
        int id=dict.size();
        for(int i=0;i<11520;i++){
            auto &v=dict[code(x,core[i],a)];
            v.id=id;v.via.push_back(inverse[i]);
        }
    }
    return dict.at(k);
}
#include "global_checker_grid_join.hpp"
int main(int argc,char** argv){
    bool single=argc>1 && string(argv[1])=="single",reverse=argc>1 && string(argv[1])=="reverse";
    auto start=chrono::steady_clock::now();
    P solved;Pal a,b;readin(solved);readin(a);readin(b);
    vector<P> B(11520),A(11520),tr(81),src(423),route(423);
    for(auto v:{&B,&A,&tr,&src,&route})for(auto &x:*v)readin(x);
    vector<array<U,81>> dist(11520);for(auto &x:dist)readin(x);
    vector<array<U,81>> keep(81);for(auto &x:keep)readin(x);
    int ref;readin(ref);
    Conjugators g;g.build(B);
    unordered_map<C,int,CornerHash> visible;
    vector<int> inverse(11520);
    for(int i=0;i<11520;i++){
        assert(corners(A[i])==corners(B[i]));
        visible.emplace(mul(corners(solved),corners(B[i])),i);
        inverse[i]=g.id.at(inv(corners(B[i])));
    }
    assert(visible.size()==11520);
    // A-core indexing differs from B after side conjugation.
    vector<int> aindex(11520);
    for(auto &i:aindex){readin(i);assert(i>=0&&i<11520);}

    using Mask=__uint128_t;
    using Pattern=vector<pair<int,int>>;
    map<int,Pattern> conflicts;
    map<Pattern,array<int,81>> frequencies;
    long long rows[81][81]={};
    vector<vector<pair<int,Mask>>> ball(11);
    for(int i=0;i<11520;i++)for(int bgt=0;bgt<=10;bgt++){
        Mask bits=0;
        for(int f=0;f<81;f++)if(dist[aindex[i]][f]<=bgt)bits|=Mask(1)<<f;
        if(bits)ball[bgt].push_back({i,bits});
    }
    Bank ad,bd;
    vector<const Label*> L(423),R(423);
    vector<C> S(423);
    vector<array<int,81>> t0(423),t1(423);
    map<C,vector<int>> perm;
    vector<vector<int>*> back(423);
    int sizes[81][11]={};
    for(auto &x:dist)for(int t=0;t<81;t++)for(int d=x[t];d<=10;d++)sizes[t][d]++;
    for(int i=0;i<423;i++){
        S[i]=corners(B[visible.at(corners(src[i]))]);
        L[i]=&label(ad,src[i],B,a,inverse);
        auto &m=perm[inv(corners(route[i]))];back[i]=&m;
        if(m.empty())for(auto &p:B)m.push_back(g.id.at(mul(inv(corners(route[i])),corners(p))));
        for(int t=0;t<81;t++){
            int u=-1,v=-1;
            for(int j=0;j<81;j++){
                bool l=true,r=true;
                for(int h=24;h<36;h++){
                    l&=src[i][tr[j][h]]==src[0][tr[t][h]];
                    r&=src[i][route[i][tr[j][h]]]==src[0][tr[t][h]];
                }
                if(l)u=j;if(r)v=j;
            }
            assert(u>=0&&v>=0);t0[i][t]=u;t1[i][t]=v;
        }
    }
    while(cin.peek()!=EOF){
        int t,f,u,v;P h,color;
        readin(t);readin(f);readin(u);readin(v);readin(h);readin(color);
        vector<array<int,2>> cols;
        if(f<0){
            assert(f>=-81);cols.resize(-f);
            for(auto &col:cols){readin(col);for(int j:col)assert(0<=j&&j<81);}
        }
        intersection(src,A,B,tr,t0,t1,back,aindex,dist,a,b,t,f,u,v,h,color,single,cols,visible);
    }
    if(argc>1&&string(argv[1])=="join")return 0;
    // Price histograms reused by route and required trit.
    map<array<int,3>,vector<U>> prices;
    map<array<int,3>,array<int,12>> hist;
    vector<const vector<U>*> cost(423);
    vector<P> x(423);
    vector<U> dropped(423*11520);
    vector<int> touched;
    long long referenceSum=0;
    long long total=0,allRaw=0,pairs=0,control=0;
    for(int t=0;t<81;t++){
        long long before=pairs;
        map<pair<int,int>,vector<int>> bins;
        int count[12]={},removed[12]={};
        for(int i=0;i<423;i++){
            int u=t0[i][t],v=t1[i][t];
            for(int h=0;h<60;h++)x[i][h]=src[i][tr[u][h]];
            R[i]=&label(bd,x[i],A,b,inverse);
            bins[{L[i]->id,R[i]->id}].push_back(i);
            array<int,3> key={g.id.at(corners(route[i])),u,v};
            auto &list=prices[key];auto &freq=hist[key];
            if(list.empty())for(int j=0;j<11520;j++){
                U d=single?dist[j][u]:min(dist[j][u],dist[(*back[i])[j]][v]);list.push_back(d);freq[d]++;
            }
            cost[i]=&list;
            for(int d=0;d<12;d++)count[d]+=freq[d];
        }
        for(auto &bin:bins)for(int i:bin.second)for(int j:bin.second)if(i<=j){
            int sj=L[j]->via[0],tj=R[j]->via[0];
            C Xj=mul(S[j],corners(B[sj]));
            for(int si:L[i]->via){
                C Xi=mul(S[i],corners(B[si]));
                int d=g.id.at(mul(inv(Xi),Xj));
                for(int ti:R[i]->via){
                    C h=mul(corners(A[ti]),corners(A[inverse[tj]]));
                    int r=g.id.at(h);
                    if(g.cls[d]!=g.cls[r] || (r==0&&i==j))continue;
                    C u=mul(corners(B[si]),g.to[d]),v=mul(corners(B[sj]),g.to[d]);
                    for(auto &z:g.center[g.cls[r]]){
                        C y=mul(z,g.back[r]);
                        int c=g.id.at(mul(u,y)),e=g.id.at(mul(v,y));
                        if(i==j&&c>=e)continue;
                        if(t==ref||pairs%997==0){
                            for(int m=0;m<60;m++)assert(x[i][B[c][A[r][m]]]==x[j][B[e][m]]);
                            control++;
                        }
                        pairs++;
                        auto l=make_pair((*cost[i])[c],11520*i+c),q=make_pair((*cost[j])[e],11520*j+e);
                        // If both tails meet then h is their quotient.
                        if(l.first+q.first+dist[aindex[r]][0]>20)continue;
                        auto loser=(reverse && l.first==q.first)?min(l,q):max(l,q);
                        if(loser.first>10)continue;
                        // x h = y. A tail p on y is h p on x.
                        auto &pattern=conflicts[loser.second];
                        if(pattern.empty())pattern.emplace_back(-1,loser.first);
                        pattern.emplace_back(loser==q?r:inverse[r],min(l,q).first);
                        if(!dropped[loser.second]){
                            dropped[loser.second]=1;touched.push_back(loser.second);removed[loser.first]++;
                        }
                    }
                }
            }
        }
        for(auto &kv:conflicts){
            auto &pattern=kv.second;
            sort(pattern.begin(),pattern.end());
            auto &freq=frequencies[pattern];
            freq[t]++;

        }
        conflicts.clear();
        long long raw=0,sum=0;
        for(int f=0;f<81;f++)for(int d=0;d<=10;d++){
            rows[t][f]+=1LL*(count[d]-removed[d])*sizes[f][10-d];
            if(keep[t][f]!=2)continue;
            raw+=1LL*count[d]*sizes[f][10-d];sum+=1LL*(count[d]-removed[d])*sizes[f][10-d];
        }
        if(t==ref){
            assert(pairs-before==75596);
            referenceSum=sum;
            cout<<"reference "<<raw<<" "<<sum<<" "<<touched.size()<<"\n";
        }
        allRaw+=raw;total+=sum;
        for(int a:touched)dropped[a]=0;
        touched.clear();
    }
    long long reference=0,recovered=0,visits=0;
    for(auto &kv:frequencies){
        int gain[81]={};
        auto &list=kv.first;
        for(auto [i,bits]:ball[10-list[0].second]){
            visits++;
            for(size_t j=1;j<list.size()&&bits;j++){
                auto [h,d]=list[j];
                int z=g.id.at(mul(corners(A[h]),corners(A[i])));
                for(int f=0;f<81;f++)if(dist[aindex[z]][f]<=10-d)bits&=~(Mask(1)<<f);
            }
            while(bits){
                auto low=uint64_t(bits);
                int f=low?__builtin_ctzll(low):64+__builtin_ctzll(uint64_t(bits>>64));
                gain[f]++;bits&=bits-1;
            }
        }
        for(int t=0;t<81;t++)if(kv.second[t])for(int f=0;f<81;f++){
            long long delta=1LL*kv.second[t]*gain[f];
            rows[t][f]+=delta;
            if(keep[t][f]==2)recovered+=delta;
            if(t==ref)reference+=delta;
        }
    }
    cerr<<"patterns "<<frequencies.size()<<" visits "<<visits<<" recovered "<<recovered<<endl;
    assert(reference+referenceSum==(single?2995761411LL:4569015267LL));
    total+=recovered;
    long long check=0;
    for(int t=0;t<81;t++)for(int f=0;f<81;f++)if(keep[t][f]==2)check+=rows[t][f];
    assert(check==total);
    cout<<"raw "<<allRaw<<" selected "<<total<<" pairs "<<pairs<<" physical "<<control<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
    for(auto &row:rows){for(auto v:row)cout<<v<<" ";cout<<"\n";}
}
