// Join four-turn extensions of short entries to the frozen A-block roots.
// Emit all alignments, including those that need another entry to close.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using U=uint8_t; using S=std::array<U,60>;
using C=std::array<U,24>; using E=std::array<U,12>;
template<class T> struct Hash {
  size_t operator()(const T& x) const {
    uint64_t h=1469598103934665603ULL;
    for(U v:x){h^=v;h*=1099511628211ULL;} return h;
  }
};
void ck(bool b){if(!b)throw std::runtime_error("invariant");}
template<class T> std::vector<T> read(std::string p){
  std::ifstream f(p,std::ios::binary|std::ios::ate);ck(bool(f));
  auto n=f.tellg();ck(n>=0&&n%sizeof(T)==0);f.seekg(0);
  std::vector<T> v(n/sizeof(T));ck(bool(f.read((char*)v.data(),n)));return v;
}
S act(const S& x,const S& p){S y;for(int j=0;j<60;j++)y[j]=x[p[j]];return y;}
int main(int argc,char**argv)try{
  ck(argc==4); std::string d=argv[1],p=argv[2];
  auto roots=read<S>(d+"/roots"),core=read<S>(d+"/core"),
       trit=read<S>(d+"/trit"),rot=read<S>(d+"/rot");
  auto pref=read<U>(p+"/prefix"),allow=read<U>(p+"/allow");
  auto mv=read<S>(p+"/moves"); auto bs=read<U>(d+"/bs");
  auto solved=read<S>(d+"/solved")[0];
  ck(roots.size()==29988&&core.size()==11520&&trit.size()==81&&rot.size()==12
     &&pref.size()%61==0&&mv.size()==16&&allow.size()==256&&bs.size()==12);
  std::unordered_map<C,int,Hash<C>> vis,ci; std::vector<S> inv(core.size());
  for(int i=0;i<11520;i++){
    C x,y;for(int j=0;j<24;j++){x[j]=core[i][j];y[j]=solved[x[j]];}
    ck(ci.emplace(x,i).second&&vis.emplace(y,i).second);
    for(int j=0;j<60;j++)inv[i][core[i][j]]=j;
  }
  std::unordered_map<E,int,Hash<E>> ti;
  for(int i=0;i<81;i++){E e;for(int j=0;j<12;j++)e[j]=trit[i][24+j];ck(ti.emplace(e,i).second);}
  struct Root{int row,rot;S x;int corner;};
  std::unordered_map<E,std::vector<Root>,Hash<E>> index;
  for(int i=0;i<29988;i++)for(int q=0;q<12;q++){
    S x=act(roots[i],rot[q]);E e;C c;
    for(int j=0;j<12;j++)e[j]=x[bs[j]];
    std::copy_n(x.begin(),24,c.begin());index[e].push_back({i,q,x,vis.at(c)});
  }
  std::ofstream out(argv[3]);ck(bool(out));
  out<<"root\trot\tprefix\ta\tb\tc\td\tcore\ttrit\n";
  uint64_t n=0,aligned=0;
  for(size_t pi=0;pi<pref.size()/61;pi++){
    int last=pref[61*pi];S x;std::copy_n(pref.begin()+61*pi+1,60,x.begin());
    for(int a=0;a<16;a++)if(allow[16*last+a]){
      S xa=act(x,mv[a]);
      for(int b=0;b<16;b++)if(allow[16*a+b]){
        S xb=act(xa,mv[b]);
        for(int c=0;c<16;c++)if(allow[16*b+c]){
          S xc=act(xb,mv[c]);
          for(int d=0;d<16;d++)if(allow[16*c+d]){
            n++;S y=act(xc,mv[d]);E e;for(int j=0;j<12;j++)e[j]=y[bs[j]];
        auto it=index.find(e);if(it==index.end())continue;
        C yc;std::copy_n(y.begin(),24,yc.begin());int cy=vis.at(yc);
        for(const auto& r:it->second){
          U pos[60];for(int j=24;j<36;j++)pos[r.x[j]]=j;
          E edge;for(int j=0;j<12;j++)edge[j]=pos[y[24+j]];
          auto te=ti.find(edge);if(te==ti.end())continue;int t=te->second;
          C rel;for(int j=0;j<24;j++)rel[j]=inv[r.corner][core[cy][j]];
          auto ce=ci.find(rel);if(ce==ci.end())continue;int h=ce->second;
          bool eq=true;for(int j=0;j<60&&eq;j++)eq=r.x[core[h][trit[t][j]]]==y[j];
          if(!eq)continue;aligned++;
          out<<r.row<<'\t'<<r.rot<<'\t'<<pi<<'\t'<<a<<'\t'<<b<<'\t'<<c<<'\t'<<d<<'\t'<<h<<'\t'<<t<<'\n';
          }
        }
        }
      }
    }
  }
  std::cout<<"extensions "<<n<<" aligned "<<aligned<<std::endl;
}catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}
