// Upper bound alternating head runs followed by a cheap final run.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using N=unsigned __int128;
struct P {int d,r,c; uint64_t n;};
string dec(N n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
using Table=array<array<array<N,16>,16>,24>;
int main(){
 int K;cin>>K;if(K<2||K>9)return 1;
 vector<P> p[2];
 for(auto &v:p){int n;cin>>n;while(n--){P x;cin>>x.d>>x.r>>x.c>>x.n;v.push_back(x);}}
 if(!cin)return 2;
 for(int first=0;first<2;first++){
  Table dp{};
  for(auto x:p[first])if(x.d<=23)dp[x.d][x.d>=2?x.r:0][0]+=x.n;
  for(int h=1;h<K;h++){
   // dp[t][r][z] records h head runs. r is the last eligible
   // right-descent mask and z the preceding eligible mask intersected
   // with the last run's commutation mask. The final tail is unfiltered.
   int side=(first+h)%2;
   N totals[2][5]={},longhead[2][5]={};
   for(int t=1;t<=23;t++)for(int r=0;r<16;r++)for(int z=0;z<16;z++){
    N n=dp[t][r][z];if(!n)continue;
    for(auto x:p[side])if(x.d<=4){
     for(int c=x.d;c<=4;c++){
      // Slide into the tail only when it remains nonidentity and
      // its increased price still fits the cap. For a one-turn tail,
      // a different face guarantees noncancellation.
      bool slide=z && x.d<c && (x.d>=2 || (z&~x.r));
      if(slide)continue;
      if(t+x.d<=21)totals[0][c]+=n*x.n;
      if(t+x.d<=23)totals[1][c]+=n*x.n;
      if(t>=17 && t+x.d<=21)longhead[0][c]+=n*x.n;
      if(t>=17 && t+x.d<=23)longhead[1][c]+=n*x.n;
     }
    }
   }
   for(int b=0;b<2;b++)for(int c=1;c<=4;c++)
    cout<<first<<" "<<h+1<<" "<<(b?23:21)<<" "<<c<<" "<<dec(totals[b][c])
        <<" "<<dec(longhead[b][c])<<"\n";
   if(h+1==K)break;
   Table next{};
   for(int t=1;t<=23;t++)for(int r=0;r<16;r++)for(int z=0;z<16;z++){
    N n=dp[t][r][z];if(!n)continue;
    for(auto x:p[side]){
     if(t+x.d>23 || (x.d>=2 && z))continue;
     next[t+x.d][x.d>=2?x.r:0][r&x.c]+=n*x.n;
    }
   }
   dp=next;
  }
 }
}
