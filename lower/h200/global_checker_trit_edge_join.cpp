// Bounded priced trit edge-product join. All paths retain their mixed-radix rank.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using P=uint64_t;
P id(){P p=0;for(int i=0;i<12;i++)p|=P(i)<<(4*i);return p;}
P mul(P p,P q){P r=0;for(int i=0;i<12;i++)r|=((p>>(4*((q>>(4*i))&15)))&15)<<(4*i);return r;}
P inv(P p){P r=0;for(int i=0;i<12;i++)r|=P(i)<<(4*((p>>(4*i))&15));return r;}
struct Row{P key;uint32_t rank;};
int main(){
 int n,cut,limit;P target;cin>>n>>cut>>target>>limit;
 if(!cin||n<2||n>21||cut<1||cut>=n||limit<0||limit>100000)return 1;
 vector<vector<P>> opts(n);
 for(auto &v:opts){int k;cin>>k;if(k<1||k>81)return 2;v.resize(k);
  for(auto &p:v)cin>>p;
 }
 if(!cin)return 3;
 auto size=[&](int a,int b){uint64_t v=1;for(int i=a;i<b;i++){
   v*=opts[i].size();if(v>1000000)return uint64_t(1000001);
  }return v;};
 if(size(0,cut)>1000000||size(cut,n)>1000000)return 4;
 vector<Row> left;left.reserve(size(0,cut));
 auto walk=[&](auto &&self,int i,int end,P p,uint32_t rank,auto &&fn)->void{
  if(i==end){fn(p,rank);return;}
  for(uint32_t j=0;j<opts[i].size();j++)
   self(self,i+1,end,mul(p,opts[i][j]),rank*opts[i].size()+j,fn);
 };
 walk(walk,0,cut,id(),0,[&](P p,uint32_t r){left.push_back({p,r});});
 sort(left.begin(),left.end(),[](Row a,Row b){return a.key<b.key||(a.key==b.key&&a.rank<b.rank);});
 uint64_t total=0;vector<pair<uint32_t,uint32_t>> matches;
 walk(walk,cut,n,id(),0,[&](P p,uint32_t r){
  P want=mul(target,inv(p));
  auto lo=lower_bound(left.begin(),left.end(),want,[](Row a,P k){return a.key<k;});
  auto hi=upper_bound(lo,left.end(),want,[](P k,Row a){return k<a.key;});
  total+=hi-lo;
  for(auto it=lo;it!=hi&&matches.size()<size_t(limit);++it)matches.emplace_back(it->rank,r);
 });
 cout<<total<<" "<<matches.size()<<"\n";
 for(auto [l,r]:matches)cout<<l<<" "<<r<<"\n";
}
