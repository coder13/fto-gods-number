// Exact labelled products for each fixed two-turn middle, modulo a
// witnessed involution in H_A intersect b H_A b^-1.
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
#include <algorithm>
using P=std::array<uint8_t,60>;
struct Hash {size_t operator()(const P&p)const{
 uint64_t h=1469598103934665603ULL;for(auto x:p){h^=x;h*=1099511628211ULL;}return h;
}};
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P c;for(int i=0;i<60;i++)c[a[i]]=i;return c;}
int main(){
 std::array<P,16> m;
 for(auto&p:m)for(auto&v:p){int x;if(!(std::cin>>x)||x<0||x>=60)return 1;v=x;}
 P id;for(int i=0;i<60;i++)id[i]=i;
 std::vector<P> a{id};std::vector<int>d{0};
 std::unordered_map<P,int,Hash> index;index.reserve(1000000);index[id]=0;
 for(size_t i=0;i<a.size();i++){
   P p=a[i];int dep=d[i];
   for(int f:{0,1,2,5})for(int s:{0,8}){
     P q=mul(p,m[f+s]);auto [it,fresh]=index.emplace(q,a.size());
     if(fresh){a.push_back(q);d.push_back(dep+1);}
   }
 }
 if(a.size()!=933120)return 2;
 std::map<P,int> middle;middle[id]=0;
 for(int f:{3,4,6,7})for(int s:{0,8})middle[m[f+s]]=1;
 std::vector<P> first;
 for(auto&[p,dep]:middle)if(dep==1)first.push_back(p);
 for(auto&p:first)for(int f:{3,4,6,7})for(int s:{0,8})
   middle.emplace(mul(p,m[f+s]),2);
 int tested=0;std::array<uint64_t,24> total{};
 for(auto&[b,dep]:middle)if(dep==2){
   tested++;P ib=inv(b), k=id, l=id;int hits=0;
   for(auto&x:a){
     P y=mul(mul(ib,x),b);
     if(index.find(y)!=index.end()){hits++;if(x!=id){k=x;l=y;}}
   }
   if(hits!=2||k==id||mul(k,k)!=id||mul(l,l)!=id)return 3;
   std::map<std::pair<int,int>,uint64_t> right,left;
   auto profiles=[&](bool r,auto&out){
     std::vector<uint8_t> seen(a.size(),0);
     for(size_t i=0;i<a.size();i++)if(!seen[i]){
       P q=r?mul(a[i],k):mul(l,a[i]);
       auto it=index.find(q);
       if(it==index.end()||it->second==(int)i||seen[it->second])return false;
       int j=it->second;seen[i]=seen[j]=1;
       out[{i==0?99:d[i],j==0?99:d[j]}]++;
     }
     return true;
   };
   if(!profiles(true,right)||!profiles(false,left))return 4;
   uint64_t count=0;
   for(auto&[r,n]:right)for(auto&[s,v]:left){
     int u=std::min(r.first+s.first,r.second+s.second)+2;
     int w=std::min(r.first+s.second,r.second+s.first)+2;
     if(u<=23)total[u]+=n*v;
     if(w<=23)total[w]+=n*v;
   }
 }
 // Independently enumerate all affordable outer pairs for costs <= 6.
 // Here both outer factors have cost <= 3, since each is nonempty.
 std::array<uint64_t,7> brute{};
 for(auto&[b,dep]:middle)if(dep==2){
   std::unordered_map<P,int,Hash> products;
   for(size_t i=1;i<a.size()&&d[i]<=3;i++)
     for(size_t j=1;j<a.size()&&d[j]+d[i]<=4;j++){
       int cost=d[i]+d[j]+2;
       P p=mul(mul(a[i],b),a[j]);
       auto [it,fresh]=products.emplace(p,cost);
       if(!fresh)it->second=std::min(it->second,cost);
     }
   for(auto&[p,cost]:products)brute[cost]++;
 }
 for(int i=0;i<=6;i++)if(brute[i]!=total[i])return 6;
 if(tested!=48)return 5;
 std::cout<<"middles "<<tested<<"\nhist";
 for(auto x:total)std::cout<<" "<<x;
 std::cout<<"\n";
}
