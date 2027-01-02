// Exact intersections using full B-block keys, including moved centre colours.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using C=std::array<U,24>;using E=std::array<U,12>;using Y=std::array<U,120>;
template<class T>struct Hash{size_t operator()(const T& x)const{uint64_t h=1469598103934665603ULL;for(U v:x){h^=v;h*=1099511628211ULL;}return h;}};
void ck(bool b){if(!b)throw std::runtime_error("invariant");}
template<class T>std::vector<T> read(std::string p){std::ifstream f(p,std::ios::binary|std::ios::ate);ck(bool(f));auto n=f.tellg();ck(n>=0&&n%sizeof(T)==0);f.seekg(0);std::vector<T> v(n/sizeof(T));ck(bool(f.read((char*)v.data(),n)));return v;}
S act(const S& x,const S& p){S y;for(int j=0;j<60;j++)y[j]=x[p[j]];return y;}
S transform(const S& x,const Y& p){S y;for(int j=0;j<60;j++)y[j]=p[60+x[p[j]]];return y;}
uint64_t hashkey(const S& k){
 uint64_t h=0x9e3779b97f4a7c15ULL;
 for(int i=24;i<56;i+=8){uint64_t x;std::memcpy(&x,k.data()+i,8);h^=x;h*=0xbf58476d1ce4e5b9ULL;h^=h>>29;}
 uint32_t x;std::memcpy(&x,k.data()+56,4);h^=x;h*=0x94d049bb133111ebULL;return h^(h>>31);
}
int main(int argc,char**argv)try{
 ck(argc==3);std::string d=argv[1];
 auto aa=read<S>(d+"/a"),bb=read<S>(d+"/b"),ac=read<S>(d+"/ac"),at=read<S>(d+"/at"),bc=read<S>(d+"/bc"),bt=read<S>(d+"/bt");
 auto sy=read<Y>(d+"/sym");S solved=read<S>(d+"/solved")[0];
 ck(!aa.empty()&&!bb.empty()&&ac.size()==11520&&at.size()==81&&bc.size()==11520&&bt.size()==81&&sy.size()==288);
 std::unordered_map<C,int,Hash<C>> vis,ci;std::vector<S> invc(bc.size());
 for(int i=0;i<11520;i++){C x,y;for(int j=0;j<24;j++){x[j]=bc[i][j];y[j]=solved[x[j]];}ck(ci.emplace(x,i).second&&vis.emplace(y,i).second);for(int j=0;j<60;j++)invc[i][bc[i][j]]=j;}
 std::unordered_map<E,int,Hash<E>> ti,ec;
 for(int i=0;i<81;i++){E e;for(int j=0;j<12;j++)e[j]=bt[i][24+j];ck(ti.emplace(e,i).second);}
 int comb[81][81],invt[81];
 for(int i=0;i<81;i++)for(int j=0;j<81;j++){E e;for(int k=0;k<12;k++)e[k]=bt[i][bt[j][24+k]];comb[i][j]=ti.at(e);if(!comb[i][j])invt[i]=j;}
 auto key=[&](const S& x){
  C c;std::copy_n(x.begin(),24,c.begin());int cx=vis.at(c);E e;std::copy_n(x.begin()+24,12,e.begin());
  auto it=ec.find(e);int t;
  if(it==ec.end()){
   E best;best.fill(255);t=-1;
   for(int i=0;i<81;i++){if(x[bt[i][24]]>best[0])continue;E v;for(int j=0;j<12;j++)v[j]=x[bt[i][24+j]];
    if(v<best){best=v;t=i;}}
   ck(t>=0);ec.emplace(e,t);
  }else t=it->second;
  S k;for(int j=0;j<60;j++)k[j]=x[bt[t][invc[cx][j]]];
  return k;
 };
 struct Rec{uint64_t hash;uint32_t row;uint16_t sym;};
 std::vector<Rec> index;index.reserve(bb.size()*sy.size());
 for(int r=0;r<int(bb.size());r++)for(int s=0;s<int(sy.size());s++)
  index.push_back({hashkey(key(transform(bb[r],sy[s]))),uint32_t(r),uint16_t(s)});
 std::sort(index.begin(),index.end(),[](const Rec&a,const Rec&b){return a.hash<b.hash;});
 // Bloom filter only rejects absent hashes. Every hit is checked on all sites.
 std::vector<uint64_t> bloom(1<<22);
 auto bits=[&](uint64_t h){return std::array<uint64_t,3>{h,h>>23,h*0x9e3779b97f4a7c15ULL>>16};};
 for(const auto&r:index)for(auto h:bits(r.hash)){auto b=h&((1ULL<<28)-1);bloom[b>>6]|=1ULL<<(b&63);}
 auto match=[&](const S& y)->std::array<int,4>{
  S ky=key(y);uint64_t h=hashkey(ky);
  for(auto b:bits(h)){auto k=b&((1ULL<<28)-1);if(!(bloom[k>>6]>>(k&63)&1))return {-1,-1,-1,-1};}
  auto it=std::lower_bound(index.begin(),index.end(),h,[](const Rec&r,uint64_t h){return r.hash<h;});
  for(;it!=index.end()&&it->hash==h;++it){
   S z=transform(bb[it->row],sy[it->sym]);if(key(z)!=ky)continue;
   C zc,yc,rel;std::copy_n(z.begin(),24,zc.begin());std::copy_n(y.begin(),24,yc.begin());
   int cz=vis.at(zc),cy=vis.at(yc);
   for(int j=0;j<24;j++)rel[j]=invc[cz][bc[cy][j]];
   int c=ci.at(rel);
   // Recover the unique edge transporter directly.
   E e;U pos[60];for(int j=24;j<36;j++)pos[z[j]]=j;
   for(int j=0;j<12;j++)e[j]=pos[y[24+j]];
   int t=ti.at(e);
   ck(act(act(z,bc[c]),bt[t])==y);
   return {int(it->row),int(it->sym),c,t};
  }return {-1,-1,-1,-1};
 };
 for(int i=0;i<1000;i++){
  S z=transform(bb[(i*7919)%bb.size()],sy[(i*31)%sy.size()]);
  z=act(act(z,bc[(i*97)%bc.size()]),bt[(i*17)%bt.size()]);
  ck(match(z)[0]>=0);
 }
 std::ofstream out(argv[2]);ck(bool(out));out<<"a_block\ta_core\ta_trit\tb_row\tb_sym\tb_rot\tb_core\tb_trit\n";
 uint64_t total=0;
 for(int a=0;a<int(aa.size());a++){
  uint64_t hits=0;
  for(int ti=0;ti<81;ti++){
   S xt=act(aa[a],at[ti]);
   for(int ci=0;ci<11520;ci++){
    S y=act(xt,ac[ci]);auto m=match(y);
    if(m[0]>=0){hits++;out<<a<<'\t'<<ci<<'\t'<<ti<<'\t'<<m[0]<<'\t'<<m[1]<<'\t'<<0<<'\t'<<m[2]<<'\t'<<m[3]<<'\n';}
   }
  }
  total+=hits;std::cout<<"block "<<a<<" overlap "<<hits<<std::endl;
 }
 std::cout<<"total_overlap "<<total<<" indexed "<<index.size()<<" edge_cache "<<ec.size()<<std::endl;
}catch(const std::exception&e){std::cerr<<e.what()<<std::endl;return 1;}
