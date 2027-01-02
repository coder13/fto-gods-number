// Adapted from Pi target149 weighted_ratio.cpp. See JOINT-PALETTE-REAL.md.
#include <array>
#include <vector>
#include <unordered_map>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <string>
#include <cstring>
#include <deque>
using U=uint32_t;using S=uint16_t;
constexpr int C=11520,G=288,N=369600,M=16;
template<class T>std::vector<T> read(std::string p,int n){std::vector<T>a(n);std::ifstream f(p,std::ios::binary);f.read((char*)a.data(),sizeof(T)*n);assert(f);return a;}
int main(int argc,char**argv){
 assert(argc==3);std::string b=argv[1],dir=argv[2];
 auto cs=read<S>(b+"/corner-sym-u16le.bin",C*G),cm=read<S>(dir+"/corner-moves",C*M);
 auto pm=read<uint8_t>(dir+"/palette-moves",M*12),sp=read<uint8_t>(b+"/palette-site-u8.bin",G*12),sc=read<uint8_t>(b+"/palette-colour-u8.bin",G*4),dist=read<uint8_t>(b+"/distance-u8.bin",51*N);
 auto goals=read<uint8_t>(dir+"/goals",12*14);
 std::unordered_map<std::string,int> transforms;
 auto trkey=[&](int g){std::string k((char*)&sp[g*12],12);k.append((char*)&sc[g*4],4);return k;};
 for(int g=0;g<G;g++){
  std::array<int,12>p{};std::array<int,4>c{};
  for(int j=0;j<12;j++){assert(sp[12*g+j]<12);p[sp[12*g+j]]++;}
  for(int j=0;j<4;j++){assert(sc[4*g+j]<4);c[sc[4*g+j]]++;}
  for(int x:p)assert(x==1);for(int x:c)assert(x==1);
  assert(transforms.emplace(trkey(g),g).second);
  std::vector<int>seen(C);for(int i=0;i<C;i++){assert(cs[i*G+g]<C);seen[cs[i*G+g]]++;}
  for(int x:seen)assert(x==1);
 }
 uint64_t closure=0,eq=0;
 const int A[16]={1,1,1,0,0,1,0,0,1,1,1,0,0,1,0,0};
 for(int g=0;g<G;g++)for(int h=0;h<G;h++){
  std::string k;for(int j=0;j<12;j++)k+=char(sp[12*g+sp[12*h+j]]);
  for(int j=0;j<4;j++)k+=char(sc[4*h+sc[4*g+j]]);
  auto it=transforms.find(k);assert(it!=transforms.end());int z=it->second;
  for(int c=0;c<C;c++)assert(cs[cs[c*G+g]*G+h]==cs[c*G+z]);
  closure++;
 }
 for(int g=0;g<G;g++)for(int m=0;m<M;m++){
  int found=0;
  for(int n=0;n<M;n++){
   bool ok=true;for(int j=0;j<12;j++)if(pm[m*12+sp[g*12+j]]!=sp[g*12+pm[n*12+j]]){ok=false;break;}
   if(!ok)continue;
   for(int c=0;c<C;c++)if(cs[cm[c*M+m]*G+g]!=cm[cs[c*G+g]*M+n]){ok=false;break;}
   if(ok){assert((A[m]!=0)==(A[n]!=0));found++;}
  }
  assert(found==1);eq++;
 }
 std::vector<int>mins(C),rid(C,-1),reps;
 std::vector<std::vector<int>>ties(C);
 for(int c=0;c<C;c++){
  mins[c]=*std::min_element(cs.begin()+c*G,cs.begin()+(c+1)*G);
  for(int g=0;g<G;g++)if(cs[c*G+g]==mins[c])ties[c].push_back(g);
  if(mins[c]==c){rid[c]=reps.size();reps.push_back(c);}
 }
 assert(reps.size()==51);for(int c=0;c<C;c++)assert(rid[mins[c]]>=0);
 // Lexicographic balanced-colour ranks, encoded with two bits per site.
 std::vector<int32_t>rank(1<<24,-1);std::vector<U>codes;std::array<int,12>a={0,0,0,1,1,1,2,2,2,3,3,3};
 do{U code=0;for(int j=0;j<12;j++)code|=U(a[j])<<(2*j);rank[code]=codes.size();codes.push_back(code);}while(std::next_permutation(a.begin(),a.end()));
 assert(codes.size()==N);
 // Three 4-site chunks implement each palette transform, including colour relabel.
 U tr[G][3][256]={},mt[M][3][256]={};
 for(int g=0;g<G;g++)for(int chunk=0;chunk<3;chunk++)for(int v=0;v<256;v++){
  U z=0;for(int j=0;j<12;j++)if(sp[g*12+j]/4==chunk)z|=U(sc[g*4+((v>>(2*(sp[g*12+j]%4)))&3)])<<(2*j);
  // Colour relabelling is not bitwise additive across chunks. Use positional contributions only.
  z=0;for(int j=0;j<12;j++)if(sp[g*12+j]/4==chunk)z|=U(sc[g*4+((v>>(2*(sp[g*12+j]%4)))&3)])<<(2*j);
  tr[g][chunk][v]=z;
 }
 for(int m=0;m<M;m++)for(int chunk=0;chunk<3;chunk++)for(int v=0;v<256;v++){
  U z=0;for(int j=0;j<12;j++)if(pm[m*12+j]/4==chunk)z|=U((v>>(2*(pm[m*12+j]%4)))&3)<<(2*j);
  mt[m][chunk][v]=z;
 }
 auto trans=[](U t[3][256],U x){return t[0][x&255]|t[1][(x>>8)&255]|t[2][(x>>16)&255];};
 auto canon=[&](int c,U code){
  int low=N;for(int g:ties[c]){int r=rank[trans(tr[g],code)];assert(r>=0);low=std::min(low,r);}return low;
 };

 auto id=[&](int c,U code){return rid[mins[c]]*N+canon(c,code);};
 int total=51*N;std::vector<uint8_t>d(total,255),done(total,0);

 std::vector<std::vector<int>> buckets(255);
 for(int f=0;f<12;f++){
  int c=goals[14*f]|(goals[14*f+1]<<8);U code=0;
  for(int j=0;j<12;j++)code|=U(goals[14*f+2+j])<<(2*j);
  int z=id(c,code);if(d[z]!=0){d[z]=0;buckets[0].push_back(z);}
 }
 uint64_t pops=0,relax=0,peak=0,queued=buckets[0].size();int settled=0,maxd=0;
 for(int level=0;level<255;level++)while(!buckets[level].empty()){
  int z=buckets[level].back();buckets[level].pop_back();queued--;pops++;
  if(done[z]||d[z]!=level)continue;done[z]=1;settled++;
  int c=reps[z/N];U code=codes[z%N];int v=d[z];maxd=std::max(maxd,v);
  for(int m=0;m<M;m++){
   int n=id(cm[c*M+m],trans(mt[m],code));int w=v+1+A[m];
   if(w<d[n]){assert(!done[n]&&w<255);d[n]=w;relax++;buckets[w].push_back(n);queued++;}
  }
  peak=std::max(peak,queued);
 }
 // Independent postcondition: every canonical reachable edge satisfies weighted Bellman.
 uint64_t edges=0,canonical=0;
 for(int c:reps)for(U code:codes){
  int z=id(c,code);if(z!=rid[c]*N+rank[code])continue;
  canonical++;if(d[z]==255)continue;
  for(int m=0;m<M;m++){
   int n=id(cm[c*M+m],trans(mt[m],code));
   assert(d[n]!=255&&int(d[z])<=1+A[m]+int(d[n]));edges++;
  }
 }
 assert(canonical==uint64_t(settled));
 std::ofstream out(dir+"/weighted-2A-B.bin",std::ios::binary);out.write((char*)d.data(),d.size());assert(out);
 std::cout<<"{\"symmetry_products\":"<<closure<<",\"cost_preserving_move_cases\":"<<eq
 <<",\"canonical_states\":"<<canonical<<",\"settled\":"<<settled<<",\"bellman_edges\":"<<edges
 <<",\"max_weighted_height\":"<<maxd<<",\"queue_peak\":"<<peak<<",\"relaxations\":"<<relax<<"}\n";
}
