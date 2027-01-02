// Count all nonidentity alternating runs of bounded price, with safe slides.
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using N=unsigned __int128;
struct P {int d,r,c;uint64_t n;};
string dec(N n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
uint32_t key(int d,int r,int e,int rr,int c,int t){
 return d|(r<<4)|(e<<8)|(rr<<12)|(c<<16)|(t<<20);
}
int main(){
 vector<P> p[2];int cap;
 cin>>cap;
 for(auto &v:p){int n;cin>>n;while(n--){P a;cin>>a.d>>a.r>>a.c>>a.n;v.push_back(a);}}
 if(!cin || cap<1 || cap>11)return 1;
 for(int budget:{21,23}){
  N totals[2][24]={};
  for(int first=0;first<2;first++){
   for(auto a:p[first])if(a.d<=cap && a.d<=budget)totals[first][1]+=a.n;
   unordered_map<uint32_t,N> dp;
   for(auto a:p[first])for(auto b:p[1-first])
    if(a.d<=cap && b.d<=cap && a.d+b.d<=budget)
     dp[key(a.d,a.r,b.d,b.r,b.c,a.d+b.d)]+=N(a.n)*b.n;
   for(auto &v:dp)totals[first][2]+=v.second;
   for(int k=3;k<=budget;k++){
    int side=(first+k-1)%2;
    unordered_map<uint32_t,N> nxt;
    for(auto &it:dp){
     uint32_t v=it.first;
     int d=v&15,r=(v>>4)&15,e=(v>>8)&15,rr=(v>>12)&15,c=(v>>16)&15,t=v>>20;
     for(auto a:p[side]){
      if(a.d>cap || t+a.d>budget)continue;
      bool slide=(d>=2 || k==3) && a.d<cap && (r&c);
      N ways=it.second*a.n;
      // An interior one-turn destination could cancel and merge its
      // neighbors. A different-face descent guarantees it survives.
      if(!(slide && (a.d>1 || (r&c&~a.r))))
       nxt[key(e,rr,a.d,a.r,a.c,t+a.d)]+=ways;
      // The final destination has no successor. The reverse slide
      // similarly needs a surviving source if it has a predecessor.
      bool back=a.d==1 && d<cap && (a.r&c) &&
                (d>=2 || k==3 || (a.r&~r));
      if(!slide && !back)totals[first][k]+=ways;
     }
    }
    dp.swap(nxt);

   }
  }
  for(int k=1;k<=budget;k++)cout<<budget<<" "<<k<<" "<<dec(totals[0][k])<<" "<<dec(totals[1][k])<<"\n";
 }
}
