// Exact named-palette tuple projection under the side-preserving paired group.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using W=unsigned __int128;
using P=array<int,12>;
struct Sym{P p;array<int,4> c;};
struct Act{P p;array<uint32_t,12> h;};
struct Arc{int y,d;uint32_t n;};
string dec(W x){if(!x)return "0";string s;while(x){s=char('0'+x%10)+s;x/=10;}return s;}
uint32_t apply(uint32_t x,const P &p,const array<int,4> &c){
 uint32_t y=0;for(int i=0;i<12;i++)y|=uint32_t(c[(x>>(2*p[i]))&3])<<(2*i);return y;
}
uint32_t act(uint32_t x,const P &p){
 uint32_t y=0;for(int i=0;i<12;i++)y|=((x>>(2*p[i]))&3)<<(2*i);return y;
}
int main(){
 int n;cin>>n;if(n!=15400)return 1;vector<uint32_t> parts(n);for(auto &x:parts)cin>>x;
 int g;cin>>g;if(g!=288)return 2;vector<Sym> sy(g);
 for(auto &s:sy){for(auto &i:s.p)cin>>i;for(auto &i:s.c)cin>>i;}
 int nf;cin>>nf;vector<uint32_t> starts(nf);for(auto &x:starts)cin>>x;
 int nt;cin>>nt;vector<uint32_t> targets(nt);for(auto &x:targets)cin>>x;
 int minhead,b0,b1,maxruns,headmax,maxexcept;cin>>minhead>>b0>>b1>>maxruns>>headmax>>maxexcept;
 vector<Act> acts[2];for(auto &v:acts){int m;cin>>m;v.resize(m);for(auto &a:v){
  for(auto &i:a.p)cin>>i;for(auto &i:a.h)cin>>i;
 }}
 if(!cin||b1>23||maxruns>23||nf!=12||maxexcept>2)return 3;
 unordered_map<uint32_t,int> index;vector<uint32_t> reps;vector<int> sizes;
 array<int,4> perm={0,1,2,3};
 for(uint32_t base:parts){
  perm={0,1,2,3};
  do{
   uint32_t x=apply(base,P{0,1,2,3,4,5,6,7,8,9,10,11},perm);
   if(index.count(x))continue;
   int j=reps.size();reps.push_back(x);
   for(auto &s:sy){uint32_t y=apply(x,s.p,s.c);
    auto z=index.emplace(y,j);if(!z.second&&z.first->second!=j)return 4;
   }
   sizes.push_back(0);
  }while(next_permutation(perm.begin(),perm.end()));
 }
 if(index.size()!=369600)return 5;
 for(auto &v:index)sizes[v.second]++;
 int b=reps.size();vector<vector<Arc>> arcs[2];
 for(int s=0;s<2;s++){
  arcs[s].resize(b);
  for(int x=0;x<b;x++){
   vector<array<uint32_t,12>> row(b);
   for(auto &a:acts[s]){
    int y=index.at(act(reps[x],a.p));
    for(int d=1;d<12;d++)row[y][d]+=a.h[d];
   }
   for(int y=0;y<b;y++)for(int d=1;d<12;d++)if(row[y][d])
    arcs[s][x].push_back({y,d,row[y][d]});
  }
 }
 vector<int> ti;for(auto x:targets)ti.push_back(index.at(x));
 cerr<<"orbits "<<b<<" named "<<index.size()<<"\n";
 for(int first=0;first<2;first++){
  vector<vector<vector<W>>> dp(maxexcept+1,vector<vector<W>>(24,vector<W>(b)));
  for(auto x:starts)dp[0][0][index.at(x)]++;
  for(int heads=1;heads<maxruns;heads++){
   int side=(first+heads-1)%2;
   vector<vector<vector<W>>> next(maxexcept+1,vector<vector<W>>(24,vector<W>(b)));
   for(int e=0;e<=maxexcept;e++)for(int x=0;x<b;x++)for(auto a:arcs[side][x]){
    int ee=e+(a.d>headmax);if(ee>maxexcept)continue;
    for(int t=0;t+a.d<=b1;t++)if(dp[e][t][x])
     next[ee][t+a.d][a.y]+=dp[e][t][x]*a.n;
   }
   dp.swap(next);
   int final=1-side;
   for(int budget:{b0,b1}){
    vector<W> hits(b);
    for(int x=0;x<b;x++)for(auto a:arcs[final][x])if(a.d<=4)
     for(int e=0;e<=maxexcept;e++)for(int t=minhead;t+a.d<=budget;t++)
      hits[a.y]+=dp[e][t][x]*a.n;
    for(int j=0;j<nt;j++){
     int y=ti[j];if(hits[y]%sizes[y])return 6;
     cout<<first<<" "<<heads+1<<" "<<j<<" "<<budget<<" "<<dec(hits[y]/sizes[y])<<"\n";
    }
   }
  }
 }
}
