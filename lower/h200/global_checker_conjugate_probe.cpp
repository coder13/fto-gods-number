// Bounded native probe of H_A intersect b H_A b^-1, on labelled sites.
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <random>
#include <unordered_map>
#include <vector>
using P=std::array<uint8_t,60>;
struct Hash { size_t operator()(const P& p) const {
  uint64_t h=1469598103934665603ULL;
  for(auto x:p){h^=x;h*=1099511628211ULL;} return h;
}};
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P c;for(int i=0;i<60;i++)c[a[i]]=i;return c;}
int main(){
 std::array<P,16> m;
 for(auto&p:m)for(auto&x:p){int v;if(!(std::cin>>v)||v<0||v>=60)return 1;x=v;}
 P id;for(int i=0;i<60;i++)id[i]=i;
 auto enumerate=[&](std::array<int,4> faces){
   std::vector<P> g{id};std::vector<int>d{0};
   std::unordered_map<P,int,Hash> index;index.reserve(1000000);index.emplace(id,0);
   for(size_t i=0;i<g.size();i++){
     P p=g[i];int depth=d[i];
     for(int f:faces)for(int s:{0,8}){
       P q=mul(p,m[f+s]);auto [it,fresh]=index.emplace(q,g.size());
       if(fresh){g.push_back(q);d.push_back(depth+1);}
     }
   }
   return std::make_tuple(std::move(g),std::move(d),std::move(index));
 };
 auto [a,ad,ai]=enumerate({0,1,2,5});
 auto [b,bd,bi]=enumerate({3,4,6,7});
 if(a.size()!=933120||b.size()!=933120)return 2;
 std::map<int,std::vector<int>> layers;
 for(size_t i=0;i<b.size();i++)layers[bd[i]].push_back(i);
 std::mt19937 rng(20261231);
 for(auto&[depth,indices]:layers){
   if(depth>5)continue;
   // All depths 0..2, then a fixed seeded sample without replacement.
   if(depth>2 && indices.size()>24){
     for(size_t i=0;i<24;i++){
       std::uniform_int_distribution<size_t> pick(i,indices.size()-1);
       std::swap(indices[i],indices[pick(rng)]);
     }
     indices.resize(24);
   }
   std::map<int,int> hist;
   for(int j:indices){
     P back=inv(b[j]);int n=0;
     for(const P& x:a)if(ai.find(mul(mul(back,x),b[j]))!=ai.end())n++;
     if(n==0||933120%n)return 3;
     hist[n]++;
   }
   std::cout<<"depth "<<depth<<" samples "<<indices.size()<<" histogram";
   for(auto [n,k]:hist)std::cout<<" "<<n<<":"<<k;
   std::cout<<"\n"<<std::flush;
 }
}
