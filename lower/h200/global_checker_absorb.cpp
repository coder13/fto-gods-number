// Check coloured H orbit size and disjointness of H, H a, H a^-1.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_set>
#include <vector>
using P=std::array<uint8_t,60>;
struct Hash {size_t operator()(const P& p) const {uint64_t h=1469598103934665603ULL;for(auto x:p){h^=x;h*=1099511628211ULL;}return h;}};
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
int main(){
 std::array<P,16> moves;P solved;
 for(auto& p:moves)for(auto& x:p){int v;if(!(std::cin>>v)||v<0||v>=60)return 1;x=v;}
 for(auto& x:solved){int v;if(!(std::cin>>v)||v<0||v>=60)return 1;x=v;}
 const int sides[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int side=0;side<2;side++){
  P id;for(int i=0;i<60;i++)id[i]=i;
  std::vector<P> q{id};std::vector<int>d{0};
  std::unordered_set<P,Hash> seen;seen.reserve(1000000);seen.insert(id);
  for(size_t i=0;i<q.size();i++)for(int f:sides[side])for(int sign:{0,8}){
   P v=mul(q[i],moves[f+sign]);if(seen.insert(v).second){q.push_back(v);d.push_back(d[i]+1);}
  }
  if(q.size()!=933120)return 2;
  seen.clear();for(const P& h:q)seen.insert(mul(solved,h));
  if(seen.size()!=q.size())return 3;
  std::array<unsigned,32> hist{};for(int n:d){if(n>=32)return 4;hist[n]++;}
  std::cout<<"hist "<<side;for(auto n:hist)std::cout<<" "<<n;std::cout<<"\n";
  for(int f:sides[1-side])for(int sign:{0,8}){
   uint64_t hits=0;for(const P& h:q)hits+=seen.count(mul(mul(solved,h),moves[f+sign]));
   std::cout<<"check "<<side<<" "<<f+sign<<" "<<hits<<"\n";if(hits)return 5;
  }
 }
}
