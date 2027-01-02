// Independent BFS on full 60-site permutations for each checkerboard.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using P=std::array<uint8_t,60>;
P id(){P p;for(int i=0;i<60;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<60;i++)p[i]=a[b[i]];return p;}
struct Hash{
 size_t operator()(const P&p)const{
  uint64_t h=1469598103934665603ull;
  for(auto x:p){h^=x;h*=1099511628211ull;}
  return h;
 }
};
uint64_t edge(const P&p){
 uint64_t n=0;for(int i=24;i<36;i++)n|=(uint64_t)(p[i]-24)<<(4*(i-24));return n;
}
int main(){
 P moves[16];for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 1;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 std::cout<<"[";
 for(int s=0;s<2;s++){
  std::unordered_map<uint64_t,int> trits;
  for(int h=0;h<81;h++){
   P p=id();int n=h;
   for(int f:faces[s]){int t=n%3;n/=3;while(t--)p=mul(p,moves[f]);}
   if(!trits.emplace(edge(p),h).second)return 2;
  }
  std::unordered_set<P,Hash> seen;seen.reserve(1000000);
  std::vector<P> q;q.reserve(933120);q.push_back(id());seen.insert(q[0]);
  uint64_t hist[81][24]={};size_t next=1;int depth=0;
  for(size_t i=0;i<q.size();i++){
   if(i==next){next=q.size();depth++;}
   if(depth>=24)return 3;
   P p=q[i];auto it=trits.find(edge(p));if(it==trits.end())return 4;
   hist[it->second][depth]++;
   for(int f:faces[s])for(int m:{f,f+8}){
    P v=mul(p,moves[m]);
    if(seen.insert(v).second)q.push_back(v);
   }
  }
  if(q.size()!=933120||depth!=11)return 5;
  if(s)std::cout<<",";
  std::cout<<"[";
  for(int h=0;h<81;h++){
   if(h)std::cout<<",";
   std::cout<<"[";for(int d=0;d<24;d++){if(d)std::cout<<",";std::cout<<hist[h][d];}
   std::cout<<"]";
  }
  std::cout<<"]";
 }
 std::cout<<"]\n";
}
