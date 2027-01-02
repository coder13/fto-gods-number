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
 int np;cin>>np;
 using V=array<int,4>;
 vector<V> profiles(np);
 for(auto &v:profiles){int cost=0;for(int j=0;j<4;j++){cin>>v[j];cost+=(j+1)*v[j];}
  if(cost<1||cost>b1)return 7;
 }
 if(!cin)return 8;
 auto code=[](V v){return v[0]+16*v[1]+256*v[2]+4096*v[3];};
 auto sum=[](V v){return v[0]+v[1]+v[2]+v[3];};
 vector<V> states;
 unordered_map<int,int> ids;
 for(auto p:profiles)
  for(int a=0;a<=p[0];a++)for(int b=0;b<=p[1];b++)
   for(int c=0;c<=p[2];c++)for(int d=0;d<=p[3];d++){
    V v={a,b,c,d};if(ids.emplace(code(v),0).second)states.push_back(v);
   }
 sort(states.begin(),states.end(),[&](V a,V b){return sum(a)<sum(b);});
 for(int i=0;i<(int)states.size();i++)ids[code(states[i])]=i;
 cerr<<"profile_downset "<<states.size()<<" orbits "<<b<<"\n";
 for(int first=0;first<2;first++){
  vector<vector<W>> dp(states.size(),vector<W>(b));
  for(auto x:starts)dp[ids.at(0)][index.at(x)]++;
  for(int i=0;i<(int)states.size();i++){
   V v=states[i];int side=(first+sum(v))%2;
   for(int d=1;d<=4;d++){
    V u=v;u[d-1]++;
    if(u[d-1]>=16)continue;
    auto it=ids.find(code(u));if(it==ids.end())continue;
    int j=it->second;
    for(int x=0;x<b;x++)if(dp[i][x])for(auto arc:arcs[side][x])if(arc.d==d)
     dp[j][arc.y]+=dp[i][x]*arc.n;
   }
  }
  for(int k=0;k<np;k++)for(int j=0;j<nt;j++){
   int y=ti[j];W w=dp[ids.at(code(profiles[k]))][y];
   if(w%sizes[y])return 9;
   cout<<first<<" "<<k<<" "<<j<<" "<<dec(w/sizes[y])<<"\n";
  }
 }
}
