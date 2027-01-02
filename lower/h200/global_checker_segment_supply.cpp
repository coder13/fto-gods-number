// Project two priced checkerboard factors and a variable seam onto a
// symmetry-quotiented centre partition. All counts retain multiplicity.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
using W=unsigned __int128;
string dec(W n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
#ifndef SEGMENT_SEAM_MAX
#define SEGMENT_SEAM_MAX 6
#endif
#ifndef SEGMENT_PREFIX_MAX
#define SEGMENT_PREFIX_MAX 8
#endif
constexpr int D=12, T=23, M=SEGMENT_SEAM_MAX;
static_assert(M<=9 && SEGMENT_PREFIX_MAX<=9, "recheck integer bounds before increasing caps");
struct Perm {array<int,12> p; array<int,D> h;};
int main(){
 int n,b,initial;cin>>n>>b>>initial;
 if(!cin||n!=15400||b<1)return 1;
 vector<int> base(n),rep(b,-1),chosen(b);
 vector<array<int,16>> mv(n);
 vector<uint32_t> code(n);
 unordered_map<uint32_t,int> id;
 for(int x=0;x<n;x++){
  cin>>code[x]>>base[x];
  if(base[x]<0||base[x]>=b)return 2;
  if(!id.emplace(code[x],x).second)return 3;
  if(rep[base[x]]<0)rep[base[x]]=x;
  for(auto &v:mv[x])cin>>v;
 }
 for(auto &v:chosen)cin>>v;
 int allow[16][16];for(auto &row:allow)for(int &v:row)cin>>v;
 int board[16];for(int &v:board)cin>>v;
 int nh[2];vector<Perm> h[2];U mass[2]={};
 for(int s=0;s<2;s++){
  cin>>nh[s];h[s].resize(nh[s]);
  for(auto &a:h[s]){for(auto &v:a.p)cin>>v;for(auto &v:a.h){cin>>v;mass[s]+=v;}}
 }
 if(!cin)return 4;
 auto dest=[&](int x,const array<int,12>&p){
  int map[4]={-1,-1,-1,-1},next=0;uint32_t out=0;
  for(int i=0;i<12;i++){
   int c=(code[x]>>(2*p[i]))&3;
   if(map[c]<0)map[c]=next++;
   out|=uint32_t(map[c])<<(2*i);
  }
  auto it=id.find(out);if(it==id.end())throw 1;
  return base[it->second];
 };
 // H[s][source orbit][destination orbit][exact price].
 vector<uint32_t> H[2];
 for(int s=0;s<2;s++){
  H[s].resize(size_t(b)*b*D);
  for(int x=0;x<b;x++)for(auto &p:h[s]){
   int y=dest(rep[x],p.p);
   for(int d=0;d<D;d++)H[s][(size_t(x)*b+y)*D+d]+=p.h[d];
  }
  for(int x=0;x<b;x++){
   U sum=0;for(size_t j=size_t(x)*b*D;j<size_t(x+1)*b*D;j++)sum+=H[s][j];
   if(sum!=mass[s])return 5;
  }
 }
 // Trace-normal prefix words, evaluated on actual partitions before quotient.
 constexpr int P=SEGMENT_PREFIX_MAX;
 vector<vector<U>> prefix(P+1,vector<U>(b));
 prefix[0][base[initial]]=1;
 vector<array<U,16>> cur(n),nxt(n);
 for(int m=0;m<16;m++)cur[mv[initial][m]][m]++;
 for(int p=1;p<=P;p++){
  for(int x=0;x<n;x++)for(U v:cur[x])prefix[p][base[x]]+=v;
  if(p==P)break;
  fill(nxt.begin(),nxt.end(),array<U,16>{});
  for(int x=0;x<n;x++)for(int last=0;last<16;last++)if(cur[x][last])
   for(int m=0;m<16;m++)if(allow[16*last+m])
    nxt[mv[x][m]][m]+=cur[x][last];
  cur.swap(nxt);
 }
 for(int first=0;first<2;first++){
  int second=1-first;
  // f(x,d): second factor ends in the selected centre-partition set.
  vector<array<U,D>> f(n);
  for(int x=0;x<n;x++)for(int y=0;y<b;y++)if(chosen[y])
   for(int d=0;d<D;d++)f[x][d]+=H[second][(size_t(base[x])*b+y)*D+d];
  // g[u,orbit,d] counts a seam of length u followed by the second factor.
  // A nonempty seam starts on second's board and ends on first's board.
  vector<array<U,D>> g((M+1)*b);
  for(int x=0;x<b;x++)g[x]=f[rep[x]];
  vector<array<U,D>> v(size_t(n)*8),w(size_t(n)*8);
  for(int x=0;x<n;x++)for(int last=0;last<8;last++)
   for(int m=0;m<16;m++)if(board[m]==first && m%8!=last)
    for(int d=0;d<D;d++)v[size_t(x)*8+last][d]+=f[mv[x][m]][d];
  for(int u=2;u<=M;u++){
   for(int x=0;x<b;x++)for(int m=0;m<16;m++)if(board[m]==second)
    for(int d=0;d<D;d++)g[size_t(u)*b+x][d]+=v[size_t(mv[rep[x]][m])*8+m%8][d];
   if(u==M)break;
   for(int x=0;x<n;x++)for(int d=0;d<D;d++){
    U all=0;
    for(int m=0;m<16;m++)all+=v[size_t(mv[x][m])*8+m%8][d];
    for(int last=0;last<8;last++)
     w[size_t(x)*8+last][d]=all-v[size_t(mv[x][last])*8+last][d]
                              -v[size_t(mv[x][last+8])*8+last][d];
   }
   v.swap(w);
  }
  // At M <= 9, the seam/second-factor counts fit 64 bits. Contracting
  // both factors requires 128 bits when the seam cap exceeds six.
  for(int u=0;u<=M;u++){
   if(u==1)continue;
   vector<array<W,24>> comb(b);
   for(int x=0;x<b;x++)for(int y=0;y<b;y++)
    for(int d=0;d<D;d++){
     U a=H[first][(size_t(x)*b+y)*D+d];if(!a)continue;
     for(int e=0;e<D;e++)comb[x][d+e]+=W(a)*g[size_t(u)*b+y][e];
    }
   for(int p=0;p<=P;p++)for(int budget:{21,23}){
    W total=0;
    for(int x=0;x<b;x++)for(int d=0;d<24;d++)
     if(p+u+d<=budget)total+=W(prefix[p][x])*comb[x][d];
    cout<<first<<" "<<p<<" "<<u<<" "<<budget<<" "<<dec(total)<<"\n";
   }
  }
 }
}
