// Named-center projection for an arbitrary axis-normal head and one board run.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using W=unsigned __int128;
using P=array<int,12>;
struct Sym{P p;array<int,4> c;array<int,5> axis;};
struct Block{int axis,d,board;P p;};
struct Act{P p;array<uint32_t,12> h;};
string dec(W x){if(!x)return "0";string s;while(x){s=char('0'+x%10)+s;x/=10;}return s;}
uint32_t apply(uint32_t x,const P &p,const array<int,4> &c){
 uint32_t y=0;for(int i=0;i<12;i++)y|=uint32_t(c[(x>>(2*p[i]))&3])<<(2*i);return y;
}
uint32_t act(uint32_t x,const P &p){
 uint32_t y=0;for(int i=0;i<12;i++)y|=((x>>(2*p[i]))&3)<<(2*i);return y;
}
uint64_t key(uint32_t x,int a){return (uint64_t(x)<<3)|a;}
int main(){
 int n;cin>>n;if(n!=15400)return 1;vector<uint32_t> parts(n);for(auto &x:parts)cin>>x;
 int ng;cin>>ng;if(ng!=288)return 2;vector<Sym> sy(ng);
 for(auto &s:sy){for(auto &i:s.p)cin>>i;for(auto &i:s.c)cin>>i;for(auto &i:s.axis)cin>>i;}
 int nf;cin>>nf;vector<uint32_t> starts(nf);for(auto &x:starts)cin>>x;
 int nt;cin>>nt;vector<uint32_t> targets(nt);for(auto &x:targets)cin>>x;
 int headcap,b0,b1;cin>>headcap>>b0>>b1;
 int nb;cin>>nb;vector<Block> blocks(nb);
 for(auto &b:blocks){cin>>b.axis>>b.d>>b.board;for(auto &i:b.p)cin>>i;}
 vector<Act> acts[2];for(auto &v:acts){int m;cin>>m;v.resize(m);for(auto &a:v){
  for(auto &i:a.p)cin>>i;for(auto &i:a.h)cin>>i;
 }}
 if(!cin||nf!=12||nb!=32||headcap>16||b1>23)return 3;
 unordered_map<uint64_t,int> index;vector<uint32_t> rep;vector<int> last;
 array<int,4> perm={0,1,2,3};P id={0,1,2,3,4,5,6,7,8,9,10,11};
 for(auto base:parts){
  perm={0,1,2,3};
  do{uint32_t x=apply(base,id,perm);
   for(int a=0;a<5;a++){
    if(index.count(key(x,a)))continue;
    int j=rep.size();rep.push_back(x);last.push_back(a);
    for(auto &s:sy){auto z=index.emplace(key(apply(x,s.p,s.c),s.axis[a]),j);
     if(!z.second&&z.first->second!=j)return 4;}
   }
  }while(next_permutation(perm.begin(),perm.end()));
 }
 if(index.size()!=369600*5)return 5;
 int b=rep.size();vector<int> ti(nt),sz(b),target_of(b,-1);
 for(auto &v:index)sz[v.second]++;
 for(int j=0;j<nt;j++){
  ti[j]=index.at(key(targets[j],4));
  if(target_of[ti[j]]<0)target_of[ti[j]]=j;
 }
 struct Edge{int dest,d,board;};vector<vector<Edge>> edges(b);
 for(int x=0;x<b;x++)for(auto &v:blocks)if(last[x]!=v.axis)
  edges[x].push_back({index.at(key(act(rep[x],v.p),v.axis)),v.d,v.board});
 // For the final run only its named-palette orbit is relevant.
 vector<array<vector<uint64_t>,2>> tails(b);
 for(int x=0;x<b;x++)for(int s=0;s<2;s++){
  tails[x][s].resize(12*nt);
  for(auto &a:acts[s]){
   int j=target_of[index.at(key(act(rep[x],a.p),4))];
   if(j<0)continue;
   for(int d=1;d<12;d++)tails[x][s][12*j+d]+=a.h[d];
  }
 }
 vector<W> dp(b);for(auto x:starts)dp[index.at(key(x,4))]++;
 vector<vector<W>> bycost(17,vector<W>(b));bycost[0]=dp;
 vector<vector<array<W,2>>> ending(17,vector<array<W,2>>(b));
 for(int x=0;x<b;x++)ending[0][x]={dp[x],dp[x]};
 for(int d=0;d<=headcap;d++)for(int x=0;x<b;x++)if(bycost[d][x])
  for(auto e:edges[x])if(d+e.d<=headcap){
   bycost[d+e.d][e.dest]+=bycost[d][x];
   if(e.d==1)ending[d+1][e.dest][e.board]+=bycost[d][x];
  }
 cerr<<"orbits "<<b<<" indexed "<<index.size()<<"\n";
 for(int budget:{b0,b1})for(int j=0;j<nt;j++){
  W total=0;
  for(int d=0;d<=headcap;d++)for(int x=0;x<b;x++)if(bycost[d][x])
   for(int s=0;s<2;s++)for(int t=1;t<12&&d+t<=budget;t++)
    total+=ending[d][x][1-s]*tails[x][s][12*target_of[ti[j]]+t];
  if(total%sz[ti[j]])return 7;
  cout<<budget<<" "<<j<<" "<<dec(total/sz[ti[j]])<<"\n";
 }
}
