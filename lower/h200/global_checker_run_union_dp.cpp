// Count routes with bounded total excess above the short-run price L.
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using N=unsigned __int128;
struct P{int d,r,c;uint64_t n;};
string dec(N n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
uint32_t key(int d,int r,int e,int rr,int c,int t,int l){
 return d|(r<<4)|(e<<8)|(rr<<12)|(c<<16)|(t<<20)|(l<<25);
}
int main(){
 vector<P> p[2];int L,M,K;cin>>L>>M>>K;
 for(auto &v:p){int n;cin>>n;while(n--){P a;cin>>a.d>>a.r>>a.c>>a.n;v.push_back(a);}}
 if(!cin||L<1||M>23||K>12)return 1;
 auto ex=[&](int d){return d>L?d-L:0;};
 for(int budget:{21,23}){
  N total[2][13][24]={};
  for(int first=0;first<2;first++){
   for(auto a:p[first])if(a.d<=budget && ex(a.d)<=M)total[first][1][ex(a.d)]+=a.n;
   unordered_map<uint32_t,N> dp;
   for(auto a:p[first])for(auto b:p[1-first]){
    int l=ex(a.d)+ex(b.d);
    if(a.d+b.d<=budget && l<=M)
     dp[key(a.d,a.r,b.d,b.r,b.c,a.d+b.d,l)]+=N(a.n)*b.n;
   }
   for(auto &v:dp)total[first][2][v.first>>25]+=v.second;
   for(int k=3;k<=K;k++){
    int side=(first+k-1)%2;
    unordered_map<uint32_t,N> nxt;
    for(auto &it:dp){
     uint32_t v=it.first;
     int d=v&15,r=(v>>4)&15,e=(v>>8)&15,rr=(v>>12)&15,
         c=(v>>16)&15,t=(v>>20)&31,l=v>>25;
     for(auto a:p[side]){
      if(t+a.d>budget)continue;
      int nl=l+ex(a.d);if(nl>M)continue;
      bool slide=(d>=2 || k==3) && (r&c) &&
       nl-ex(d)-ex(a.d)+ex(d-1)+ex(a.d+1)<=M;
      N ways=it.second*a.n;
      if(!(slide && (a.d>1 || (r&c&~a.r))))
       nxt[key(e,rr,a.d,a.r,a.c,t+a.d,nl)]+=ways;
      bool back=a.d==1 && (a.r&c) && (d>=2 || k==3 || (a.r&~r)) &&
       nl-ex(d)-ex(a.d)+ex(d+1)<=M;
      if(!slide && !back)total[first][k][nl]+=ways;
     }
    }
    dp.swap(nxt);
   }
  }
  for(int k=1;k<=K;k++)for(int e=0;e<=M;e++)cout<<budget<<" "<<k<<" "<<e<<" "<<dec(total[0][k][e])<<" "<<dec(total[1][k][e])<<"\n";
 }
}
