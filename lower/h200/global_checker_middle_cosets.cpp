// Count a conservative costed ABA product capacity for one-turn middle runs.
// Each fixed middle b admits |K| equivalent pairs (a,c), K=A intersect b A b^-1.
// Distinct products in a right-K / left-L coset pair number at most |K|.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
using Profile=array<int,12>; // positive distances 1..11; index 0 unused
struct Hash {size_t operator()(const P&p)const {
 uint64_t h=1469598103934665603ULL;
 for(auto x:p){h^=x;h*=1099511628211ULL;}return h;
}};
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P c;for(int i=0;i<60;i++)c[a[i]]=i;return c;}
int main(){
 array<P,16> m;
 for(auto&p:m)for(auto&x:p){int v;if(!(cin>>v)||v<0||v>=60)return 1;x=v;}
 P id;for(int i=0;i<60;i++)id[i]=i;
 vector<P>a{id};vector<int>d{0};
 unordered_map<P,int,Hash> ix;ix.reserve(1000000);ix[id]=0;
 for(size_t i=0;i<a.size();i++)for(int f:{0,1,2,5})for(int s:{0,8}){
   P p=mul(a[i],m[f+s]);
   if(ix.emplace(p,a.size()).second){a.push_back(p);d.push_back(d[i]+1);}
 }
 if(a.size()!=933120||*max_element(d.begin(),d.end())!=11)return 2;
 // A single middle is enough only after checking every one below.
 for(int f:{3,4,6,7})for(int sign:{0,8}){
   P b=m[f+sign],bi=inv(b);
   vector<P> k,l;
   for(auto&p:a){
     P q=mul(mul(bi,p),b);
     if(ix.count(q)){k.push_back(p);l.push_back(inv(q));}
   }
   if(k.empty()||k.size()!=l.size())return 3;
   map<Profile,uint64_t> right,left;
   auto profiles=[&](bool r, map<Profile,uint64_t>&out){
     vector<uint8_t> seen(a.size());
     for(size_t i=0;i<a.size();i++)if(!seen[i]){
       Profile h{};
       for(size_t j=0;j<k.size();j++){
         P q=r?mul(a[i],k[j]):mul(l[j],a[i]);
         auto it=ix.find(q);
         if(it==ix.end()||seen[it->second])return false;
         int n=it->second;seen[n]=1;
         if(d[n]>0)h[d[n]]++;
       }
       out[h]++;
     }
     return true;
   };
   if(!profiles(true,right)||!profiles(false,left))return 4;
   array<uint64_t,23> cap{}; // budget for both nonempty outer factors
   array<array<uint64_t,12>,12> exact{};
   for(auto&[r,n]:right)for(auto&[s,v]:left){
     array<uint64_t,23> pairs{};
     for(int i=1;i<=11;i++)for(int j=1;j<=11;j++)
       pairs[i+j]+=uint64_t(r[i])*s[j];
     uint64_t cum=0;
     for(int t=0;t<=22;t++){
       cum+=pairs[t];
       cap[t]+=n*v*min<uint64_t>(k.size(),cum);
     }
     for(int i=1;i<=11;i++)for(int j=1;j<=11;j++)
       exact[i][j]+=n*v*min<uint64_t>(k.size(),uint64_t(r[i])*s[j]);
   }
   // Directly enumerate all affordable products through six turns.
   // This checks the cumulative bound on a domain independent of cosets.
   unordered_map<P,int,Hash> brute;
   for(size_t i=1;i<a.size()&&d[i]<=4;i++)
     for(size_t j=1;j<a.size()&&d[i]+d[j]<=5;j++){
       P p=mul(mul(a[i],b),a[j]);
       int cost=d[i]+d[j];
       auto [it,fresh]=brute.emplace(p,cost);
       if(!fresh)it->second=min(it->second,cost);
     }
   for(int t=0;t<=5;t++){
     uint64_t exact=0;
     for(auto& [p,c]:brute)exact+=c<=t;
     if(exact>cap[t])return 5;
   }
   for(int t=1;t<=22;t++)if(cap[t]<cap[t-1])return 6;
   cout<<"middle "<<f+sign<<" k "<<k.size()<<" profiles "<<right.size()<<" "<<left.size()<<" cap";
   for(auto n:cap)cout<<" "<<n;
   cout<<"\n";
   cout<<"matrix "<<f+sign;
   for(int i=1;i<=11;i++)for(int j=1;j<=11;j++)cout<<" "<<exact[i][j];
   cout<<"\n";
 }
}
