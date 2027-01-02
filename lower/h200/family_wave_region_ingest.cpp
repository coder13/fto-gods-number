// Match compact certified blocks to a frozen free-edge target region.
// The region is indexed by body. Only actual hits reconstruct a full state.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using E=std::array<U,12>;
using B=std::array<U,36>;using C=std::array<U,24>;using Y=std::array<U,121>;
void ck(bool b){if(!b)throw std::runtime_error("region ingest invariant");}
template<class T>struct Hash{size_t operator()(const T& a)const{
 uint64_t h=1469598103934665603ULL;for(U x:a){h^=x;h*=1099511628211ULL;}return h;}};
template<class T>std::vector<T> read(std::string f){
 std::ifstream s(f,std::ios::binary|std::ios::ate);ck(bool(s));auto n=s.tellg();
 ck(n>0&&n%sizeof(T)==0);s.seekg(0);std::vector<T> v(n/sizeof(T));
 ck(bool(s.read((char*)v.data(),n)));return v;
}
S mul(const S& a,const S& b){S c;for(int j=0;j<60;j++)c[j]=a[b[j]];return c;}
S inv(const S& a){S b;for(int j=0;j<60;j++)b[a[j]]=j;return b;}
S transform(const S& x,const Y& g){S y;for(int j=0;j<60;j++)y[j]=g[60+x[g[j]]];return y;}
B body(const S& x){B b;std::copy_n(x.begin()+24,36,b.begin());return b;}
E edge(const S& x){E b;std::copy_n(x.begin()+24,12,b.begin());return b;}
C corner(const S& x){C b;std::copy_n(x.begin(),24,b.begin());return b;}
S unpack(B b){S s{};std::copy(b.begin(),b.end(),s.begin()+24);return s;}
int main(int argc,char**argv)try{
 ck(argc==4);std::string d=argv[1];bool control=std::string(argv[2])=="controls";
 ck(control||std::string(argv[2])=="bodies"||std::string(argv[2])=="panel-a"||std::string(argv[2])=="panel-b");
 auto roots=read<S>(d+"/roots");auto sy=read<Y>(d+"/syms");
 auto bs=read<B>(d+"/"+argv[2]);auto cs=read<C>(d+"/corners");
 ck(sy.size()==576&&cs.size()==11520);
 std::unordered_map<C,int,Hash<C>> cr;for(int i=0;i<11520;i++)ck(cr.emplace(cs[i],i).second);
 std::unordered_map<B,int,Hash<B>> targets;
 for(int i=0;i<int(bs.size());i++)ck(targets.emplace(bs[i],i).second);
 S core[2][11520],back[2][11520],trit[2][81],tritback[2][81];
 std::vector<U> depth[2];
 struct Slot{int side,t;S state;};
 std::unordered_map<E,std::vector<Slot>,Hash<E>> edges;
 for(int side=0;side<2;side++){
  auto c=read<S>(d+"/core"+std::to_string(side));auto t=read<S>(d+"/trit"+std::to_string(side));
  ck(c.size()==11520&&t.size()==81);
  {std::ifstream f(d+"/depth"+std::to_string(side),std::ios::binary);
   ck(bool(f));depth[side]=std::vector<U>(std::istreambuf_iterator<char>(f),{});
   ck(depth[side].size()==933120); }
  for(int i=0;i<11520;i++){core[side][i]=c[i];back[side][i]=inv(c[i]);}
  for(int i=0;i<81;i++){trit[side][i]=t[i];tritback[side][i]=inv(t[i]);}

 }
 // Distinct target edges may have many centre pairs.
 std::unordered_map<E,bool,Hash<E>> unique;
 for(auto b:bs){
  S x=unpack(b);E e=edge(x);if(!unique.emplace(e,true).second)continue;
  for(int side=0;side<2;side++)for(int t=0;t<81;t++){
   S y=mul(x,trit[side][t]); // retain only edge; centres depend on body
   S tag{};std::copy(e.begin(),e.end(),tag.begin()+24);
   edges[edge(y)].push_back({side,t,tag});
  }
 }
 std::ofstream out(argv[3]);ck(bool(out));uint64_t edgehits=0,coretests=0,hits=0;
 for(int r=0;r<int(roots.size());r++)for(int s=0;s<int(sy.size());s++){
  const Y& g=sy[s];int side=g[120];ck(side<2);
  E e;for(int j=0;j<12;j++)e[j]=g[60+roots[r][g[24+j]]];
  auto it=edges.find(e);if(it==edges.end())continue;
  // Full transformed state is materialized only after an edge hit.
  S x=transform(roots[r],g);
  for(auto slot:it->second)if(slot.side==side){
   edgehits++;
   for(int c=0;c<11520;c++){
    if(depth[side][81*c+slot.t]>11)continue;
    coretests++;
    // Project x * core^-1 * trit^-1 directly onto the 36-site body.
    // No full position is written unless the entire body matches.
    B b;for(int j=0;j<36;j++)b[j]=x[back[side][c][tritback[side][slot.t][24+j]]];
    auto found=targets.find(b);if(found==targets.end())continue;
    S z=mul(mul(x,back[side][c]),tritback[side][slot.t]);
    auto ci=cr.find(corner(z));ck(ci!=cr.end());
    ck(mul(mul(z,core[side][c]),trit[side][slot.t])==x);
    out<<found->second<<" "<<ci->second<<" "<<r<<" "<<s<<" "<<c<<" "<<slot.t<<"\n";hits++;
   }
  }
 }
 ck(bool(out));std::cout<<"roots "<<roots.size()<<" symmetries "<<sy.size()
  <<" bodies "<<bs.size()<<" edge_hits "<<edgehits<<" core_tests "<<coretests
  <<" occurrences "<<hits<<std::endl;
}catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}
