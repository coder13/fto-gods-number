// Exact membership in a frozen symbolic packed inventory, on canonical edges.
// Input and output use fixed-width binary records and text respectively.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint8_t;
using S=std::array<U,60>;
using E=std::array<U,12>;
using C=std::array<U,24>;
using B=std::array<U,36>;
using Y=std::array<U,121>;
template<class T>struct Hash{size_t operator()(const T& x)const{
 uint64_t h=1469598103934665603ULL;for(U b:x){h^=b;h*=1099511628211ULL;}return h;
}};
template<class T>std::vector<T> read(const std::string& path){
 std::ifstream f(path,std::ios::binary|std::ios::ate);assert(f);
 auto n=f.tellg();assert(n>=0 && n%sizeof(T)==0);f.seekg(0);
 std::vector<T> v(size_t(n)/sizeof(T));f.read((char*)v.data(),n);assert(f);return v;
}
S mul(const S&a,const S&b){S c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
S inv(const S&a){S b;for(int i=0;i<60;i++)b[a[i]]=i;return b;}
S act(const S&x,const Y&g){S y;for(int i=0;i<60;i++)y[i]=g[60+x[g[i]]];return y;}
E edge(const S&x){E e;std::copy_n(x.begin()+24,12,e.begin());return e;}
C corner(const S&x){C c;std::copy_n(x.begin(),24,c.begin());return c;}
B body(const S&x){B b;std::copy_n(x.begin()+24,36,b.begin());return b;}
int main(int argc,char**argv){
 if(argc!=4){std::cerr<<"usage: baseline INPUT_DIR QUERY.bin OUTPUT.tsv\n";return 2;}
 std::string d=argv[1];auto sy=read<Y>(d+"/syms");
 auto roots=read<S>(d+"/roots"),extra=read<S>(d+"/A428"),trits=read<S>(d+"/trit1");
 auto home=read<S>(d+"/home").at(0);auto full=read<B>(d+"/full82");
 std::vector<S> core[2]={read<S>(d+"/core0"),read<S>(d+"/core1")};
 auto queries=read<S>(argv[2]);assert(sy.size()==576&&roots.size()==29988&&extra.size()==428
  &&trits.size()==81&&full.size()==39744&&core[0].size()==11520&&core[1].size()==11520);
 std::map<C,S> back[2];
 for(int j=0;j<2;j++)for(const auto&p:core[j])
   assert(back[j].emplace(corner(mul(home,p)),inv(p)).second);
 std::unordered_set<B,Hash<B>> whole(full.begin(),full.end());assert(whole.size()==full.size());
 // The full-family input is closed under every symmetry. This makes a
 // direct body lookup sufficient even on edges with a stabilizer.
 for(const B& b:full){
   S x=home;std::copy(b.begin(),b.end(),x.begin()+24);
   for(const Y& g:sy)assert(whole.count(body(act(x,g))));
 }
 for(int side=0;side<2;side++)for(const S& p:core[side]){
   for(int i=24;i<36;i++)assert(p[i]==i);
   const int faces[2][4]={{0,1,2,5},{3,4,6,7}};
   for(int f:faces[side])for(int i=36+3*f;i<39+3*f;i++)assert(p[i]==i);
 }
 auto swapper=*std::find_if(sy.begin(),sy.end(),[](const Y& g){return g[120]==0;});
 for(auto&x:extra)roots.push_back(act(x,swapper));
 // For every requested canonical edge, invert the edge portion of each symmetry.
 // A raw edge can have several transporters on nonfree edges. Keep them all.
 std::unordered_set<E,Hash<E>> wanted;
 for(const auto&x:queries)wanted.insert(edge(x));
 struct Map {E target;int g;};
 std::unordered_map<E,std::vector<Map>,Hash<E>> pre;
 for(const E&e:wanted)for(int i=0;i<576;i++){
   const auto&g=sy[i];std::array<U,60> ci;
   for(int j=0;j<60;j++)ci[g[60+j]]=j;
   E raw;
   for(int j=24;j<36;j++){int k=g[j];assert(k>=24&&k<36);raw[k-24]=ci[e[j-24]];}
   pre[raw].push_back({e,i});
 }
 std::unordered_set<B,Hash<B>> packed[2];
 for(const auto&r:roots)for(const auto&t:trits){
   S x=mul(r,t);auto it=pre.find(edge(x));if(it==pre.end())continue;
   for(const auto&map:it->second){
     S y=act(x,sy[map.g]);assert(edge(y)==map.target);
     int side=sy[map.g][120];assert(side<2);
     auto b=back[side].at(corner(y));S z=mul(y,b);
     assert(corner(z)==corner(home)&&edge(z)==edge(y));packed[side].insert(body(z));
   }
 }
 std::ofstream out(argv[3]);assert(out);
 std::ofstream slices(std::string(argv[3])+".packed",std::ios::binary);assert(slices);
 for(int j=0;j<2;j++)for(const B& b:packed[j]){
   slices.put(char(j));slices.write((const char*)b.data(),b.size());
 }
 for(size_t i=0;i<queries.size();i++){
   const S&x=queries[i];bool hit[2];
   for(int j=0;j<2;j++)hit[j]=packed[j].count(body(mul(x,back[j].at(corner(x)))));
   out<<i<<'\t'<<hit[0]<<'\t'<<hit[1]<<'\t'<<whole.count(body(x))<<'\n';
 }
 std::cerr<<"indexed normalized bodies "<<packed[0].size()<<" "<<packed[1].size()
          <<"; queried "<<queries.size()<<" states on "<<wanted.size()<<" edges\n";
}
