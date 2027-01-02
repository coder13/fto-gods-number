// Meet in the middle on labelled edge trits for one priced eight-run profile.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<int,12>;
P mul(P a,P b){P c;for(int i=0;i<12;i++)c[i]=a[b[i]];return c;}
P inv(P a){P c;for(int i=0;i<12;i++)c[a[i]]=i;return c;}
uint64_t key(P a){uint64_t x=0;for(int i=0;i<12;i++)x|=uint64_t(a[i])<<(4*i);return x;}
struct T{int id;P p;};
vector<T> opts[8]; P unit={0,1,2,3,4,5,6,7,8,9,10,11};
unordered_map<uint64_t,vector<uint32_t>> lefts;
void left(int d,P p,uint32_t code){
 if(d==4){lefts[key(p)].push_back(code);return;}
 for(auto &t:opts[d])left(d+1,mul(p,t.p),code|(uint32_t(t.id)<<(7*d)));
}
vector<P> targets; vector<uint64_t> counts;vector<int> shown;
void right(int d,P p,uint32_t code){
 if(d==8){
  P back=inv(p);
  for(size_t j=0;j<targets.size();j++){
   auto it=lefts.find(key(mul(targets[j],back)));
   if(it==lefts.end())continue;
   counts[j]+=it->second.size();
   for(auto l:it->second)if(shown[j]<10000){
    uint64_t c=uint64_t(l)|(uint64_t(code)<<28);
    cout<<"hit "<<j<<" "<<c<<"\n";shown[j]++;
   }
  }
  return;
 }
 for(auto &t:opts[d])right(d+1,mul(p,t.p),code|(uint32_t(t.id)<<(7*(d-4))));
}
int main(){
 for(auto &v:opts){int n;cin>>n;v.resize(n);
  for(auto &t:v){cin>>t.id;for(auto &i:t.p)cin>>i;}}
 int n;cin>>n;targets.resize(n);counts.resize(n);shown.resize(n);
 for(auto &p:targets)for(auto &i:p)cin>>i;
 if(!cin)return 1;
 left(0,unit,0);right(4,unit,0);
 for(int j=0;j<n;j++)cout<<"count "<<j<<" "<<counts[j]<<"\n";
}
