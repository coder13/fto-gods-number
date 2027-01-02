// Independent direct 0..3-run enumeration using a full A12 rank bitset.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using P=std::array<uint8_t,12>;
P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
int rank_even(const P&p){
 int r=0,used=0;
 for(int i=0;i<12;i++){
  int smaller=p[i]-__builtin_popcount((unsigned)(used&((1<<p[i])-1)));
  r=r*(12-i)+smaller;used|=1<<p[i];
 }
 // Lexicographic ranks 2k and 2k+1 differ by swapping the last pair.
 return r/2;
}
int main(){
 P moves[16],goals[12],h[2][81];
 for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 for(auto &p:goals)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 1;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int s=0;s<2;s++)for(int j=0;j<81;j++){
  P p=id();int n=j;
  for(int f:faces[s]){int t=n%3;n/=3;while(t--)p=mul(p,moves[f]);}
  h[s][j]=p;
 }
 std::vector<uint64_t> seen((239500800+63)/64);
 uint64_t total=0;
 auto mark=[&](const P&p){
  int r=rank_even(p);
  if(r<0||r>=239500800)std::abort();
  uint64_t bit=uint64_t(1)<<(r%64);
  if(!(seen[r/64]&bit)){seen[r/64]|=bit;total++;}
 };
 for(auto &g:goals)mark(g);
 std::cout<<"{\"cumulative\":["<<total;
 for(int depth=1;depth<=3;depth++){
  for(auto &g:goals)for(int s=0;s<2;s++){
   if(depth==1)for(auto &a:h[s])mark(mul(g,a));
   if(depth==2)for(auto &a:h[s])for(auto &b:h[1-s])mark(mul(g,mul(a,b)));
   if(depth==3)for(auto &a:h[s])for(auto &b:h[1-s])for(auto &c:h[s])
     mark(mul(g,mul(a,mul(b,c))));
  }
  std::cout<<","<<total;
 }
 std::cout<<"]}\n";
}
