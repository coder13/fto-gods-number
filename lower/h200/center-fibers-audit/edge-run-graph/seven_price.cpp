#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using P=std::array<uint8_t,12>;
using U=unsigned __int128;
P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P&a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t pack(const P&a){uint64_t x=0;for(int i=0;i<12;i++)x|=(uint64_t)a[i]<<(4*i);return x;}
void print128(U n){if(n>=10)print128(n/10);std::cout<<char('0'+n%10);}
using Poly=std::array<uint64_t,24>;
Poly conv(const Poly&a,const Poly&b){
 Poly c={};
 for(int i=0;i<24;i++)if(a[i])for(int j=0;j<24-i;j++)if(b[j])c[i+j]+=a[i]*b[j];
 return c;
}
int main(){
 P moves[16];for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 Poly hist[2][81];for(auto &board:hist)for(auto &p:board)for(auto &v:p)std::cin>>v;
 int n;std::cin>>n;if(!std::cin||n<1||n>5)return 1;
 std::vector<P> targets(n);for(auto &p:targets)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 2;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 P h[2][81],ih[2][81];Poly cum[2][81];
 for(int s=0;s<2;s++)for(int j=0;j<81;j++){
  P p=id();int n=j;
  for(int f:faces[s]){int t=n%3;n/=3;while(t--)p=mul(p,moves[f]);}
  h[s][j]=p;ih[s][j]=inv(p);
  uint64_t sum=0;for(int d=0;d<24;d++){sum+=hist[s][j][d];cum[s][j][d]=sum;}
 }
 constexpr int N=81*81*81;
 std::vector<Poly> triple[2];
 std::unordered_map<uint64_t,std::vector<uint32_t>> pref[2];
 for(int s=0;s<2;s++){
  triple[s].resize(N);pref[s].reserve(600000);
  for(int a=0;a<81;a++)for(int b=0;b<81;b++)for(int c=0;c<81;c++){
   int code=(a*81+b)*81+c;
   P p=mul(h[s][a],mul(h[1-s][b],h[s][c]));
   pref[s][pack(p)].push_back(code);
   triple[s][code]=conv(conv(hist[s][a],hist[1-s][b]),hist[s][c]);
  }
 }
 for(int t=0;t<n;t++){
  U totals[2]={};uint64_t paths=0;
  for(int s=0;s<2;s++){
   for(int e=0;e<81;e++)for(int f=0;f<81;f++)for(int g=0;g<81;g++){
    int sc=(e*81+f)*81+g;
    P suffix_back=mul(ih[s][g],mul(ih[1-s][f],ih[s][e]));

    for(int d=0;d<81;d++){
     // delta = prefix * h_middle * suffix
     P key=mul(targets[t],mul(suffix_back,ih[1-s][d]));
     auto it=pref[s].find(pack(key));if(it==pref[s].end())continue;
     for(uint32_t pc:it->second){
      if(++paths>1000000000ULL)return 3;
      int pc0=pc%81,pc1=(pc/81)%81,pc2=pc/(81*81);
      P check=mul(mul(h[s][pc2],mul(h[1-s][pc1],h[s][pc0])),
                  mul(h[1-s][d],inv(suffix_back)));
      if(check!=targets[t])return 4;
      const Poly &a=triple[s][pc],&b=triple[s][sc],&c=cum[1-s][d];
      for(int i=0;i<24;i++)if(a[i])for(int j=0;j<24-i;j++)if(b[j]){
       U z=U(a[i])*b[j];
       totals[0]+=z*c[23-i-j];
       if(i+j<=21)totals[1]+=z*c[21-i-j];
      }
     }
    }
   }
  }
  std::cout<<"{\"paths\":"<<paths<<",\"at23\":\"";print128(totals[0]);
  std::cout<<"\",\"at21\":\"";print128(totals[1]);std::cout<<"\"}"<<std::endl;
 }
}
