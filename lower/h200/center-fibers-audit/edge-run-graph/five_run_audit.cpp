#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <unordered_set>
#include <vector>
using P=std::array<uint8_t,12>;
P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P&a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t pack(const P&a){uint64_t x=0;for(int i=0;i<12;i++)x|=(uint64_t)a[i]<<(4*i);return x;}
int main(int argc,char**argv){
 if(argc!=2)return 1;
 P moves[16],goals[12],hs[2][81];
 for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 for(auto &p:goals)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 2;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int s=0;s<2;s++)for(int j=0;j<81;j++){
  P p=id();int k=j;
  for(int f:faces[s]){int n=k%3;k/=3;while(n--)p=mul(p,moves[f]);}
  hs[s][j]=p;
 }
 std::ifstream f(argv[1],std::ios::binary);std::vector<P> hard;P x;
 while(f.read((char*)x.data(),12))hard.push_back(x);
 if(hard.size()!=864)return 3;
 uint64_t probes=0,controls=0;
 for(int s=0;s<2;s++){
  std::vector<P> suffix;
  for(auto &d:hs[1-s])for(auto &e:hs[s])suffix.push_back(inv(mul(d,e)));
  for(auto &g:goals){
   std::unordered_set<uint64_t> prefix;prefix.reserve(600000);
   for(auto &a:hs[s])for(auto &b:hs[1-s])for(auto &c:hs[s])
     prefix.insert(pack(mul(g,mul(a,mul(b,c)))));
   // A planted five-run endpoint must match its own 3+2 split.
   P control=mul(g,mul(hs[s][17],mul(hs[1-s][31],mul(hs[s][42],
               mul(hs[1-s][55],hs[s][73])))));
   if(!prefix.count(pack(mul(control,suffix[55*81+73]))))return 4;
   controls++;
   for(auto &t:hard)for(auto &u:suffix){
    probes++;
    if(prefix.count(pack(mul(t,u)))){std::cerr<<"hard target reached in five runs\n";return 5;}
   }
  }
 }
 std::cout<<"{\"hard_targets\":"<<hard.size()<<",\"five_run_probes\":"<<probes
          <<",\"planted_controls\":"<<controls<<",\"five_run_hits\":0}\n";
}
