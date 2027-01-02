// Count projected prefix / short-triple tuples without enumerating full states.
#include <array>
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using Perm=std::array<unsigned char,60>;
using Pal=std::array<unsigned char,12>;
struct Hash {
 size_t operator()(const Pal& p) const {
  uint64_t h=1469598103934665603ULL;
  for(auto x:p){h^=x;h*=1099511628211ULL;} return h;
 }
};
struct Item { Perm p; unsigned char d; };
void print128(unsigned __int128 x) {
 if(x>=10)print128(x/10);
 std::cout<<char('0'+x%10);
}
int main(int argc,char**argv) {
 if(argc!=2)return 2;
 std::ifstream in(argv[1],std::ios::binary);
 Perm frame,moves[16];in.read((char*)frame.data(),60);
 uint32_t origin_count;in.read((char*)&origin_count,4);
 if(origin_count<1||origin_count>12)return 10;
 std::vector<Perm> origins(origin_count);
 for(auto& p:origins)in.read((char*)p.data(),60);
 for(auto& p:moves)in.read((char*)p.data(),60);
 std::vector<Item> balls[2];
 for(auto& b:balls) {
  uint32_t n;in.read((char*)&n,4);
  for(uint32_t j=0;j<n;j++){
   unsigned char d;in.read((char*)&d,1);in.ignore(d);
   Item a; a.d=d;in.read((char*)a.p.data(),60);b.push_back(a);
  }
 }
 if(!in)return 3;
 constexpr int sites[12]={45,46,47,48,49,50,54,55,56,57,58,59};
 int pos[60];std::fill(pos,pos+60,-1);
 Pal f;
 for(int i=0;i<12;i++){pos[sites[i]]=i;f[i]=frame[sites[i]];}
 // Every balanced palette, including those never reached by a prefix.
 Pal p=f;std::sort(p.begin(),p.end());
 std::vector<Pal> pals;
 std::unordered_map<Pal,int,Hash> ids;
 do {ids[p]=pals.size();pals.push_back(p);}
 while(std::next_permutation(p.begin(),p.end()));
 if(pals.size()!=369600)return 4;
 const int n=pals.size();
 std::vector<std::array<int,16>> next(n);
 for(int m=0;m<16;m++) {
  for(int j:sites)if(pos[moves[m][j]]<0)return 5;
  for(int i=0;i<n;i++){
   Pal q;
   for(int j=0;j<12;j++)q[j]=pals[i][pos[moves[m][sites[j]]]];
   auto it=ids.find(q);if(it==ids.end())return 6;
   next[i][m]=it->second;
  }
 }
 // The input uses shortest nonempty representatives. In particular,
 // the identity has cost two, preserving a nonempty displayed run.
 std::vector<std::array<uint32_t,8>> g(n);
 std::vector<Item> layer[2][6];
 for(int s=0;s<2;s++)for(auto a:balls[s])layer[s][a.d].push_back(a);
 for(int s=0;s<2;s++)for(int da=0;da<=5;da++)
  for(int db=0;db<=2;db++)for(int dc=0;dc+da<=5;dc++)
   for(const auto&a:layer[s][da])for(const auto&b:layer[1-s][db])
    for(const auto&c:layer[s][dc]) {
    Pal q;
    for(int j:sites) {
     int k=pos[a.p[b.p[c.p[j]]]];
     if(k<0)return 7;
     q[k]=frame[j];
    }
    auto it=ids.find(q);if(it==ids.end())return 8;
    g[it->second][a.d+b.d+c.d]++;
   }
 // Fto.Lower.Normal.normalize gives a normal representative no longer
 // than the unrestricted head. Its adjacent faces differ and do not
 // descend across an opposite-face pair. Track the last face.
 constexpr int descending_predecessor[8]={7,6,3,-1,5,-1,-1,-1};
 std::vector<std::array<uint64_t,8>> dp(n),tmp(n);
 int zero_count=0;
 for(auto& origin:origins){
  Pal q;for(int i=0;i<12;i++)q[i]=origin[sites[i]];
  auto it=ids.find(q);if(it==ids.end())return 11;
  if(q==f)zero_count++;
  for(int m=0;m<16;m++)dp[next[it->second][m]][m%8]++;
 }
 for(int h=0;h<=15;h++) {
  unsigned __int128 sums[8]={};
  for(int i=0;i<n;i++){
   uint64_t count=(h==0 && i==ids.at(f) ? zero_count : 0);
   if(h>0)for(auto v:dp[i])count+=v;
   for(int t=0;t<=7;t++)sums[t]+=(unsigned __int128)count*g[i][t];
  }
  for(int t=0;t<=7;t++){
   std::cout<<h<<" "<<t<<" ";print128(sums[t]);std::cout<<"\n";
  }
  if(h==15)break;
  if(h>0){
   std::fill(tmp.begin(),tmp.end(),std::array<uint64_t,8>{});
   for(int i=0;i<n;i++){
    uint64_t count=0;for(auto v:dp[i])count+=v;
    if(!count)continue;
    for(int m=0;m<16;m++){
     int f=m%8, pred=descending_predecessor[f];
     uint64_t allowed=count-dp[i][f]-(pred<0?0:dp[i][pred]);
     tmp[next[i][m]][f]+=allowed;
    }
   }
   dp.swap(tmp);
  }
 }
}
