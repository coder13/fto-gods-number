// Exact unlabelled center-partition tuple counts, for priced tails and arbitrary run counts.
// Input uses the same projected subgroup tables as segment_supply.cpp.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using W=unsigned __int128;
string dec(W n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
struct Perm{array<int,12> p;array<int,12> h;};
struct Arc{int dest,price;uint32_t count;};
int main(){
 int n,b,initial;cin>>n>>b>>initial;if(!cin||n!=15400||b>1000)return 1;
 vector<int> base(n),rep(b,-1);vector<uint32_t> code(n);unordered_map<uint32_t,int> id;
 for(int x=0;x<n;x++){
  cin>>code[x]>>base[x];if(base[x]<0||base[x]>=b)return 2;
  id[code[x]]=x;if(rep[base[x]]<0)rep[base[x]]=x;
  int discard;for(int j=0;j<16;j++)cin>>discard;
 }
 int discard;for(int j=0;j<b+256+16;j++)cin>>discard;
 vector<Perm> h[2];
 for(auto &v:h){int m;cin>>m;v.resize(m);for(auto &p:v){for(int &i:p.p)cin>>i;for(int &i:p.h)cin>>i;}}
 int nt;cin>>nt;vector<int> targets(nt);for(int &x:targets)cin>>x;
 int minhead,b0,b1,maxhead;cin>>minhead>>b0>>b1>>maxhead;if(!cin||b1>23||maxhead>22)return 3;
 auto dest=[&](int x,const array<int,12>&p){
  int labels[4]={-1,-1,-1,-1},next=0;uint32_t v=0;
  for(int i=0;i<12;i++){int c=(code[x]>>(2*p[i]))&3;if(labels[c]<0)labels[c]=next++;
   v|=uint32_t(labels[c])<<(2*i);}
  return base[id.at(v)];
 };
 vector<vector<Arc>> arcs[2];
 vector<vector<array<uint32_t,5>>> tail[2];
 for(int s=0;s<2;s++){
  arcs[s].resize(b);tail[s].resize(b,vector<array<uint32_t,5>>(nt));
  vector<int> ti(b,-1);for(int j=0;j<nt;j++)ti[targets[j]]=j;
  for(int x=0;x<b;x++){
   vector<array<uint32_t,12>> row(b);
   for(auto &p:h[s]){int y=dest(rep[x],p.p);for(int d=1;d<12;d++)row[y][d]+=p.h[d];}
   for(int y=0;y<b;y++)for(int d=1;d<12;d++)if(row[y][d]){
    arcs[s][x].push_back({y,d,row[y][d]});
    if(ti[y]>=0&&d<=4)tail[s][x][ti[y]][d]+=row[y][d];
   }
  }
 }
 for(int first=0;first<2;first++){
  vector<vector<W>> dp(24,vector<W>(b));dp[0][base[initial]]=1;
  for(int headruns=1;headruns<=maxhead;headruns++){
   vector<vector<W>> next(24,vector<W>(b));int side=(first+headruns-1)%2;
   for(int x=0;x<b;x++)for(auto a:arcs[side][x])
    for(int t=0;t+a.price<=22;t++)if(dp[t][x])next[t+a.price][a.dest]+=dp[t][x]*a.count;
   dp.swap(next);int final=(first+headruns)%2;
   for(int j=0;j<nt;j++)for(int budget:{b0,b1})for(int e:{1,2,3,4}){
    if(headruns<=6 && e<=2)continue;
    W total=0;
    for(int t=minhead;t+e<=budget;t++)
     for(int x=0;x<b;x++)total+=dp[t][x]*tail[final][x][j][e];
    cout<<first<<" "<<headruns+1<<" "<<j<<" "<<budget<<" "<<e<<" "<<dec(total)<<"\n";
   }
  }
 }
}
