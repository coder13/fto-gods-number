// Join 13-turn roots to one-turn extensions of short entries using 10/9 offsets.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using C=std::array<U,24>;using E=std::array<U,12>;
template<class T>struct Hash{size_t operator()(const T& x)const{uint64_t h=1469598103934665603ULL;for(U v:x){h^=v;h*=1099511628211ULL;}return h;}};
void ck(bool b){if(!b)throw std::runtime_error("invariant");}
template<class T>std::vector<T> read(std::string p){std::ifstream f(p,std::ios::binary|std::ios::ate);ck(bool(f));auto n=f.tellg();ck(n>=0&&n%sizeof(T)==0);f.seekg(0);std::vector<T> v(n/sizeof(T));ck(bool(f.read((char*)v.data(),n)));return v;}
int main(int argc,char**argv)try{
 ck(argc==3);std::string d=argv[1];
 auto roots=read<S>(d+"/roots"),bank=read<S>(d+"/bank"),core=read<S>(d+"/core"),trit=read<S>(d+"/trit"),rot=read<S>(d+"/rot");
 auto sym=read<std::array<U,120>>(d+"/sym");
 auto bs=read<U>(d+"/bs"),bad=read<U>(d+"/bad");auto solved=read<S>(d+"/solved")[0];
 ck(roots.size()==29988&&(bank.size()==479808||bank.size()==959616)&&core.size()==11520&&trit.size()==81&&rot.size()==12&&bs.size()==12&&bad.size()==933120&&sym.size()==288);
 std::unordered_map<E,std::vector<int>,Hash<E>> palette;
 for(int i=0;i<int(bank.size());i++){E k;for(int j=0;j<12;j++)k[j]=bank[i][bs[j]];palette[k].push_back(i);}
 std::unordered_map<C,int,Hash<C>> vis,ci;std::vector<S> inv(core.size());
 for(int i=0;i<int(core.size());i++){C x,y;for(int j=0;j<24;j++){x[j]=core[i][j];y[j]=solved[x[j]];}ck(ci.emplace(x,i).second&&vis.emplace(y,i).second);for(int j=0;j<60;j++)inv[i][core[i][j]]=j;}
 std::unordered_map<E,int,Hash<E>> ti;
 for(int i=0;i<81;i++){E e;for(int j=0;j<12;j++)e[j]=trit[i][24+j];ck(ti.emplace(e,i).second);}
 std::ofstream out(argv[2]);ck(bool(out));out<<"root\tsym\trot\tbank\tcore\ttrit\n";
 uint64_t candidates=0,aligned=0,hits=0,identity=0;
 for(int ri=0;ri<int(roots.size());ri++)for(int si=0;si<288;si++)for(int qi=0;qi<12;qi++){
  E pk;const auto& p=sym[si];const auto& q=rot[qi];
  for(int j=0;j<12;j++)pk[j]=p[60+roots[ri][p[q[bs[j]]]]];
  auto pit=palette.find(pk);if(pit==palette.end())continue;
  S x;for(int j=0;j<60;j++)x[j]=p[60+roots[ri][p[q[j]]]];
  E k;for(int j=0;j<12;j++)k[j]=x[bs[j]];
  auto it=palette.find(k);if(it==palette.end())continue;
  C xc;std::copy_n(x.begin(),24,xc.begin());int cx=vis.at(xc);
  U pos[60];for(int j=24;j<36;j++)pos[x[j]]=j;
  for(int bi:it->second){
   candidates++;const auto& y=bank[bi];E e;for(int j=0;j<12;j++)e[j]=pos[y[24+j]];
   auto te=ti.find(e);if(te==ti.end())continue;int t=te->second;
   C yc,rel;std::copy_n(y.begin(),24,yc.begin());int cy=vis.at(yc);
   for(int j=0;j<24;j++)rel[j]=inv[cx][core[cy][j]];
   auto ce=ci.find(rel);if(ce==ci.end())continue;int c=ce->second;
   bool eq=true;for(int j=0;j<60&&eq;j++)eq=x[core[c][trit[t][j]]]==y[j];
   if(!eq)continue;aligned++;identity+=(c==0&&t==0);if(bad[81*c+t])continue;hits++;
   out<<ri<<'\t'<<si<<'\t'<<qi<<'\t'<<bi<<'\t'<<c<<'\t'<<t<<'\n';
  }
 }
 std::cout<<"palette_candidates "<<candidates<<" aligned "<<aligned<<" identity "<<identity<<" safe "<<hits<<std::endl;
}catch(const std::exception&e){std::cerr<<e.what()<<std::endl;return 1;}
