// Bounded reverse palette DP for the 24-slice atlas capacity gate.
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int N=369600,M=16,K=15;
template<class T>T readone(FILE*f){T x;assert(fread(&x,sizeof x,1,f)==1);return x;}
uint32_t pack(const array<uint8_t,12>&a){
 uint32_t v=0;for(int i=0;i<12;i++)v|=uint32_t(a[i])<<(2*i);return v;
}
int main(int argc,char**argv){
 assert(argc==3);FILE*f=fopen(argv[1],"rb"),*out=fopen(argv[2],"w");assert(f&&out);
 uint8_t allow[256];assert(fread(allow,256,1,f)==1);
 vector<uint32_t> keys;keys.reserve(N);unordered_map<uint32_t,int> rank;rank.reserve(N*2);
 array<uint8_t,12> a={0,0,0,1,1,1,2,2,2,3,3,3};
 do{auto p=pack(a);rank.emplace(p,keys.size());keys.push_back(p);}while(next_permutation(a.begin(),a.end()));
 assert((int)keys.size()==N);
 vector<int> pred(N*M);
 vector<uint64_t> cur(N*M),next(N*M);
 for(int side=0;side<2;side++){
  uint8_t perm[M][12];assert(fread(perm,sizeof perm,1,f)==1);
  uint32_t source=readone<uint32_t>(f);
  int nt=readone<int>(f);assert(nt==288);
  vector<int> targets;
  for(int j=0;j<nt;j++)targets.push_back(rank.at(readone<uint32_t>(f)));
  for(int x=0;x<N;x++)for(int m=0;m<M;m++){
   uint32_t y=0;
   for(int i=0;i<12;i++)y|=((keys[x]>>(2*perm[m][i]))&3u)<<(2*i);
   pred[x*M+m]=rank.at(y);
  }
  fill(cur.begin(),cur.end(),0);
  uint64_t zero=side==0?uint64_t(find(targets.begin(),targets.end(),rank.at(source))!=targets.end()):1;
  fprintf(out,"%d %d %llu %llu\n",side,0,(unsigned long long)zero,1ULL);
  for(int x:targets)for(int m=0;m<M;m++)cur[pred[x*M+m]*M+m]=1;
  for(int k=1;k<=K;k++){
   uint64_t val=0,mx=0;
   if(side==0){int x=rank.at(source);for(int i=0;i<M;i++)val+=cur[x*M+i];}
   for(int x=0;x<N;x++){
    uint64_t v=0;for(int i=0;i<M;i++)v+=cur[x*M+i];if(v>mx)mx=v;
   }
   fprintf(out,"%d %d %llu %llu\n",side,k,(unsigned long long)val,(unsigned long long)mx);
   if(k==K)break;
   fill(next.begin(),next.end(),0);
   for(int x=0;x<N;x++){
    const uint64_t *r=&cur[x*M];uint64_t total=0;
    for(int i=0;i<M;i++)total+=r[i];
    if(!total)continue;
    for(int m=0;m<M;m++){
     uint64_t v=total;
     for(int i=0;i<M;i++)if(!allow[16*m+i])v-=r[i];
     next[pred[x*M+m]*M+m]=v;
    }
   }
   cur.swap(next);
  }
 }
 assert(fgetc(f)==EOF);fclose(f);fclose(out);
}
