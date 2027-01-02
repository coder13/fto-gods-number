// Exact union of shifted price balls in the diagonal B-core quotient.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int N=11520,W=N/64;
using P=array<uint8_t,24>;
using Mask=array<uint64_t,W>;
template<class T>T get(FILE*f){T x;assert(fread(&x,sizeof(x),1,f)==1);return x;}
struct Hash {
 size_t operator()(const P &p)const {
  uint64_t a,b,c;memcpy(&a,p.data(),8);memcpy(&b,p.data()+8,8);memcpy(&c,p.data()+16,8);
  return (a*0x9e3779b185ebca87ULL)^(b*0xc2b2ae3d27d4eb4fULL)^(c*0x165667b19e3779f9ULL);
 }
};
P mul(const P&a,const P&b){P c;for(int i=0;i<24;i++)c[i]=a[b[i]];return c;}
struct Recipe {uint16_t p;uint8_t n,cost;};
struct Test {uint16_t g;uint8_t cost,pad;};
int main(int argc,char**argv){
 assert(argc==3);
 FILE *f=fopen(argv[1],"rb"),*out=fopen(argv[2],"w");assert(f&&out);
 array<P,N> core;unordered_map<P,int,Hash> rank;
 for(int i=0;i<N;i++){core[i]=get<P>(f);assert(rank.emplace(core[i],i).second);}
 vector<uint8_t> depth(N*81);assert(fread(depth.data(),depth.size(),1,f)==1);
 int minc[81];for(int n=0;n<81;n++){
  minc[n]=255;for(int c=0;c<N;c++)if(depth[81*c+n]<minc[n])minc[n]=depth[81*c+n];
 }
 int nq=get<int>(f);long long shifts=0,checks=0;
 array<uint64_t,18> low_hist{};
 unordered_map<uint32_t,Mask> cache;
 auto shifted=[&](int p,int n,int lim)->const Mask&{
  uint32_t id=(p*81+n)*12+lim;
  auto [it,new_]=cache.try_emplace(id);
  if(new_){
   auto &mask=it->second;mask.fill(0);
   for(int b=0;b<N;b++)if(depth[81*b+n]<=lim){
    int g=rank.at(mul(core[p],core[b]));mask[g>>6]|=1ULL<<(g&63);shifts++;
   }
  }
  return it->second;
 };
 for(int row=0;row<nq;row++){
  uint32_t q=get<uint32_t>(f);
  int nr=get<int>(f),nt=get<int>(f);
  vector<Recipe> rs(nr);vector<Test> ts(nt);
  if(nr)assert(fread(rs.data(),sizeof(Recipe),nr,f)==(size_t)nr);
  if(nt)assert(fread(ts.data(),sizeof(Test),nt,f)==(size_t)nt);
  // Exact minimum prices through 17, used for the variable-budget gate.
  bool low=false;
  for(auto r:rs)if(r.cost+minc[r.n]<=17){low=true;break;}
  if(low){
   array<uint8_t,N> price;price.fill(255);
   for(auto r:rs)if(r.cost+minc[r.n]<=17){
    for(int c=0;c<N;c++){
     int d=r.cost+depth[81*c+r.n];
     if(d>17)continue;
     int g=rank.at(mul(core[r.p],core[c]));
     if(d<price[g])price[g]=d;
    }
   }
   for(auto d:price)if(d<=17)low_hist[d]++;
  }
  Mask m21{},m23{};
  for(auto r:rs){
   assert(r.p<N && r.n<81);
   for(int d:{17,23}){
    if(r.cost+minc[r.n]>d)continue;
    int lim=min(11,d-r.cost);
    const auto &m=shifted(r.p,r.n,lim);
    auto &acc=d==17?m21:m23;
    for(int j=0;j<W;j++)acc[j]|=m[j];
   }
  }
  int c21=0,c23=0;
  for(int j=0;j<W;j++){
   assert((m21[j]&~m23[j])==0);
   c21+=__builtin_popcountll(m21[j]);c23+=__builtin_popcountll(m23[j]);
  }
  for(auto t:ts){
   assert(t.g<N && t.cost<=23);
   assert((m23[t.g>>6]>>(t.g&63))&1);
   if(t.cost<=17)assert((m21[t.g>>6]>>(t.g&63))&1);
   checks++;
  }
  fprintf(out,"%u\t%d\t%d\n",q,c21,c23);
 }
 assert(fgetc(f)==EOF);fclose(f);fclose(out);
 fprintf(stderr,"shift_masks=%zu translations=%lld source_checks=%lld\n",cache.size(),shifts,checks);
 fprintf(stderr,"low_hist=");
 for(int d=0;d<=17;d++)fprintf(stderr,"%s%llu",d?",":"",(unsigned long long)low_hist[d]);
 fprintf(stderr,"\n");
}
