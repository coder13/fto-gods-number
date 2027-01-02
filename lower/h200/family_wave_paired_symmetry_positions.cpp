// Exact position intersections with the side-preserving symmetry closure of B.
// Input exported by family_wave_paired_symmetry_inputs.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint8_t;
using S=std::array<U,60>;
using C=std::array<U,24>;
using E=std::array<U,12>;
using K=std::array<U,24>; // A-centre colours and canonical edge colours
template<class T> struct Hash {
 size_t operator()(const T& x) const {uint64_t h=1469598103934665603ULL;
 for(auto v:x) {h^=v;h*=1099511628211ULL;}return h;}
};
void ck(bool b){if(!b)throw std::runtime_error("invariant");}
template<class T> std::vector<T> read(const std::string& p) {
 std::ifstream f(p,std::ios::binary|std::ios::ate);ck(bool(f)); auto n=f.tellg();
 ck(n>=0 && n%sizeof(T)==0);f.seekg(0);std::vector<T> v(n/sizeof(T));
 ck(bool(f.read((char*)v.data(),n)));return v;
}
struct Rec {int row,sym,rot,trit; S state;};
struct Hit {int row,sym,rot,core,trit;};
int main(int argc,char** argv) try {
 ck(argc==3);std::string d=argv[1];
 auto aa=read<S>(d+"/a"),bb=read<S>(d+"/b"),ac=read<S>(d+"/ac"),
 at=read<S>(d+"/at"),bc=read<S>(d+"/bc"),bt=read<S>(d+"/bt"),rot=read<S>(d+"/rot");
 auto sy=read<std::array<U,120>>(d+"/sym");
 auto as=read<U>(d+"/as");auto solved=read<S>(d+"/solved")[0];
 ck(!aa.empty() && !bb.empty() && ac.size()==11520 && at.size()==81 &&
 bc.size()==11520 && bt.size()==81 && rot.size()==12 && sy.size()==288 && as.size()==12);
 std::unordered_set<E,Hash<E>> palettes;
 for(const auto& x:aa)for(const auto& t:at) { E e;for(int j=0;j<12;j++)e[j]=x[t[as[j]]];palettes.insert(e); }
 for(const auto& c:ac)for(U j:as)ck(c[j]==j);
 std::unordered_map<C,int,Hash<C>> vis,core;
 std::vector<S> invc(11520);
 for(int i=0;i<11520;i++) {
  C v,p;for(int j=0;j<24;j++){p[j]=bc[i][j];v[j]=solved[p[j]];}
  ck(vis.emplace(v,i).second && core.emplace(p,i).second);
  for(int j=0;j<60;j++)invc[i][bc[i][j]]=j;
 }
 std::unordered_map<E,int,Hash<E>> trits;
 for(int i=0;i<81;i++){E e;for(int j=0;j<12;j++)e[j]=bt[i][24+j];ck(trits.emplace(e,i).second);}
 int combine[81][81],invt[81];
 for(int i=0;i<81;i++)for(int j=0;j<81;j++){
  E e;for(int k=0;k<12;k++)e[k]=bt[i][bt[j][24+k]];combine[i][j]=trits.at(e);
  if(combine[i][j]==0)invt[i]=j;
 }
 auto canon=[&](const S& x) {
  E best;best.fill(255);int ti=-1;
  for(int i=0;i<81;i++) {E e;for(int j=0;j<12;j++)e[j]=x[bt[i][24+j]];
   if(e<best){best=e;ti=i;}
  }return std::make_pair(best,ti);
 };
 std::unordered_map<K,std::vector<Rec>,Hash<K>> index;
 uint64_t filtered=0;
 for(int i=0;i<int(bb.size());i++)for(int s=0;s<int(sy.size());s++){
  const auto& p=sy[s];const auto& c=sy[s]; // second permutation begins at offset 60
  for(int r=0;r<12;r++){
   E pal;for(int j=0;j<12;j++)pal[j]=p[60+bb[i][p[rot[r][as[j]]]]];
   if(!palettes.count(pal))continue;
   S z;for(int j=0;j<60;j++)z[j]=c[60+bb[i][p[rot[r][j]]]];
   auto [edge,ti]=canon(z);K key;
   std::copy(pal.begin(),pal.end(),key.begin());std::copy(edge.begin(),edge.end(),key.begin()+12);
   index[key].push_back({i,s,r,ti,z});filtered++;
  }
 }
 std::ofstream out(argv[2]);ck(bool(out));out<<"a_block\ta_core\ta_trit\tb_row\tb_sym\tb_rot\tb_core\tb_trit\n";
 uint64_t allhits=0;
 for(int a=0;a<int(aa.size());a++){
  uint64_t hits=0;
  for(int ti=0;ti<81;ti++){
   S xt;for(int j=0;j<60;j++)xt[j]=aa[a][at[ti][j]];
   auto [edge,qt]=canon(xt);K key;
   for(int j=0;j<12;j++){key[j]=xt[as[j]];key[12+j]=edge[j];}
   auto it=index.find(key);if(it==index.end())continue;
   for(int ci=0;ci<11520;ci++){
    S y;for(int j=0;j<60;j++)y[j]=xt[ac[ci][j]];
    C yc;std::copy_n(y.begin(),24,yc.begin());int cy=vis.at(yc);
    bool found=false;
    for(const auto& rec:it->second) {
     C zc;std::copy_n(rec.state.begin(),24,zc.begin());int cz=vis.at(zc);
     C rel;for(int j=0;j<24;j++)rel[j]=invc[cz][bc[cy][j]];
     auto cp=core.find(rel);if(cp==core.end())continue;
     int ti2=combine[rec.trit][invt[qt]],ci2=cp->second;
     bool eq=true;for(int j=0;j<60&&eq;j++)eq=rec.state[bc[ci2][bt[ti2][j]]]==y[j];
     if(eq){
      out<<a<<'\t'<<ci<<'\t'<<ti<<'\t'<<rec.row<<'\t'<<rec.sym<<'\t'<<rec.rot<<'\t'<<ci2<<'\t'<<ti2<<'\n';
      hits++;found=true;break;
     }
    }
   }
  }
  allhits+=hits;std::cout<<"block "<<a<<" overlap "<<hits<<std::endl;
 }
 std::cout<<"filtered "<<filtered<<" total_overlap "<<allhits<<std::endl;
} catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}
