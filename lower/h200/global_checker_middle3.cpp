// Bound products a b c for each fixed three-turn B middle by cyclic fibres.
// A witnessed k in H_A intersect b H_A b^-1 acts freely on outer pairs.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <map>
#include <limits>
using P=std::array<uint8_t,60>;
struct Hash {size_t operator()(const P&p)const {
 uint64_t h=1469598103934665603ULL;for(auto x:p){h^=x;h*=1099511628211ULL;}return h;
}};
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P c;for(int i=0;i<60;i++)c[a[i]]=i;return c;}
int main(){
 std::array<P,16> m;
 for(auto&p:m)for(auto&v:p){int x;if(!(std::cin>>x)||x<0||x>=60)return 1;v=x;}
 P id;for(int i=0;i<60;i++)id[i]=i;
 std::vector<P> a{id};std::vector<int> dep{0};std::unordered_map<P,int,Hash> index;
 index.reserve(1000000);index[id]=0;
 for(size_t i=0;i<a.size();i++){
   P p=a[i];int d=dep[i];for(int f:{0,1,2,5})for(int s:{0,8}){
     P q=mul(p,m[f+s]);if(index.emplace(q,a.size()).second){a.push_back(q);dep.push_back(d+1);}
   }
 }
 if(a.size()!=933120)return 2;
 std::vector<P>b{id};std::vector<int> bd{0};std::unordered_map<P,int,Hash> seen;seen[id]=0;
 for(size_t i=0;i<b.size();i++)if(bd[i]<3){
   P p=b[i];int d=bd[i];for(int f:{3,4,6,7})for(int s:{0,8}){
     P q=mul(p,m[f+s]);if(seen.emplace(q,b.size()).second){b.push_back(q);bd.push_back(d+1);}
   }
 }
 std::array<uint64_t,24> hist{};std::map<int,int> orders;
 for(size_t bi=0;bi<b.size();bi++)if(bd[bi]==3){
   P ib=inv(b[bi]),k=id,l=id;int order=1;
   // One nonidentity intersection element is enough for a valid bound.
   for(size_t i=1;i<a.size();i++){
     P q=mul(mul(ib,a[i]),b[bi]);auto it=index.find(q);
     if(it!=index.end()){k=a[i];l=q;break;}
   }
   if(k==id){
     orders[1]++;
     std::array<uint64_t,24> h{};
     for(size_t i=1;i<a.size();i++)if(dep[i]<24)h[dep[i]]++;
     for(int i=1;i<21;i++)for(int j=1;i+j+3<=23;j++)
       hist[i+j+3]+=h[i]*h[j];
     continue;
   }
   for(P p=k;p!=id;p=mul(p,k)){if(++order>12)return 3;}
   orders[order]++;
   P il=inv(l);
   std::vector<std::array<int,12>> right,left;
   auto profiles=[&](bool r,auto&out){
     std::vector<uint8_t> used(a.size(),0);
     for(size_t i=0;i<a.size();i++)if(!used[i]){
       std::array<int,12> v{};P p=a[i];
       for(int j=0;j<order;j++){
         auto it=index.find(p);if(it==index.end()||used[it->second])return false;
         int n=it->second;used[n]=1;v[j]=n==0?99:dep[n];
         p=r?mul(p,k):mul(il,p);
       }
       if(p!=a[i])return false;out.push_back(v);
     }return true;
   };
   if(!profiles(true,right)||!profiles(false,left))return 4;
   // Distinct right/left coset pairs split into 'order' diagonal orbits.
   // Compress equal distance profiles before taking their product.
   std::map<std::array<int,12>,uint64_t> rp,lp;
   for(auto&x:right)rp[x]++;for(auto&x:left)lp[x]++;
   for(auto&[r,n]:rp)for(auto&[s,v]:lp)for(int shift=0;shift<order;shift++){
     int cost=99;
     for(int j=0;j<order;j++)cost=std::min(cost,r[j]+s[(j+shift)%order]+3);
     if(cost<=23)hist[cost]+=n*v;
   }
 }
 std::cout<<"orders";for(auto&[k,n]:orders)std::cout<<" "<<k<<":"<<n;
 std::cout<<"\nhist";for(auto x:hist)std::cout<<" "<<x;std::cout<<"\n";
}
