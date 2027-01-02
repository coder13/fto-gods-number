#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using P=std::array<uint8_t,12>;
P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P&a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t pack(const P&a){uint64_t x=0;for(int i=0;i<12;i++)x|=(uint64_t)a[i]<<(4*i);return x;}
int main(int argc,char**argv){
 if(argc!=2)return 1;
 P moves[16],goals[12],h[2][81];int n;
 for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 for(auto &p:goals)for(auto &v:p){int x;std::cin>>x;v=x;}
 std::cin>>n;if(!std::cin||n!=4)return 2;
 P targets[4];for(auto &p:targets)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 3;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int s=0;s<2;s++)for(int j=0;j<81;j++){
  P p=id();int n=j;for(int f:faces[s]){int t=n%3;n/=3;while(t--)p=mul(p,moves[f]);}h[s][j]=p;
 }
 std::ofstream out(argv[1],std::ios::binary);uint64_t total=0;
 for(int s=0;s<2;s++){
  struct Tail{P back;uint8_t d,e,f;};std::vector<Tail> tails;
  for(int d=0;d<81;d++)for(int e=0;e<81;e++)for(int f=0;f<81;f++)
   tails.push_back({inv(mul(h[1-s][d],mul(h[s][e],h[1-s][f]))),(uint8_t)d,(uint8_t)e,(uint8_t)f});
  for(int g=0;g<12;g++){
   std::unordered_map<uint64_t,std::vector<uint32_t>> pref;pref.reserve(600000);
   for(int a=0;a<81;a++)for(int b=0;b<81;b++)for(int c=0;c<81;c++){
    P p=mul(goals[g],mul(h[s][a],mul(h[1-s][b],h[s][c])));
    pref[pack(p)].push_back((a*81+b)*81+c);
   }
   for(int i=0;i<4;i++)for(auto &t:tails){
    auto it=pref.find(pack(mul(targets[i],t.back)));
    if(it==pref.end())continue;
    for(uint32_t v:it->second){
     int c=v%81;v/=81;int b=v%81,a=v/81;
     uint8_t row[9]={(uint8_t)i,(uint8_t)g,(uint8_t)s,(uint8_t)a,(uint8_t)b,(uint8_t)c,t.d,t.e,t.f};
     out.write((const char*)row,9);
     if(++total>5000000){std::cerr<<"path cap\n";return 4;}
    }
   }
  }
 }
 if(!out)return 5;
 std::cout<<"{\"paths\":"<<total<<"}\n";
}
