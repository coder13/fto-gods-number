// Batch canonicalization under the same 576 paired actions as quotient_audit.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <unordered_map>
#include <vector>
#include <algorithm>
using U=uint8_t;using S=std::array<U,60>;using E=std::array<U,12>;
struct Hash {size_t operator()(const E& a)const{
 uint64_t h=1469598103934665603ULL;for(U x:a){h^=x;h*=1099511628211ULL;}return h;
}};
void need(bool ok){if(!ok)throw std::runtime_error("invalid canonical input");}
struct G{S p,c;};
int main(int argc,char**argv)try{
 need(argc==4);
 std::ifstream group(argv[1],std::ios::binary),in(argv[2],std::ios::binary);
 std::ofstream out(argv[3],std::ios::binary);
 need(bool(group)&&bool(in)&&bool(out));
 std::array<G,576> gs;
 for(auto&g:gs){group.read((char*)g.p.data(),60);group.read((char*)g.c.data(),60);
   for(U x:g.p)need(x<60);for(U x:g.c)need(x<60);}
 need(bool(group)&&group.peek()==EOF);
 std::map<E,std::vector<int>> sitegroups;
 for(int i=0;i<576;i++){E e;std::copy_n(gs[i].p.begin()+24,12,e.begin());sitegroups[e].push_back(i);}
 need(sitegroups.size()==48);
 struct Map{E sites;std::array<int,12> ids;};std::vector<Map> maps;
 for(auto&[sites,ids]:sitegroups){
   Map m;m.sites=sites;m.ids.fill(-1);
   for(int i:ids)for(int v=24;v<36;v++)if(gs[i].c[v]==24){
     need(m.ids[v-24]==-1);m.ids[v-24]=i;}
   for(int i:m.ids)need(i>=0);maps.push_back(m);
 }
 std::unordered_map<E,std::vector<int>,Hash> cache;
 S x;uint64_t rows=0;
 while(in.read((char*)x.data(),60)){
   for(U v:x)need(v<60);
   E edge;std::copy_n(x.begin()+24,12,edge.begin());
   auto it=cache.find(edge);
   if(it==cache.end()){
     E best;best.fill(255);std::vector<int> ids;
     for(auto&m:maps){
       U v=x[m.sites[0]];need(v>=24&&v<36);int id=m.ids[v-24];E e;
       for(int j=0;j<12;j++)e[j]=gs[id].c[x[m.sites[j]]];
       if(e<best){best=e;ids.clear();}if(e==best)ids.push_back(id);
     }
     if(cache.size()>=65536)cache.clear();
     it=cache.emplace(edge,std::move(ids)).first;
   }
   S best;int bestid=576,stabilizer=0;
   auto less=[](const S&a,const S&b){
     return std::lexicographical_compare(a.begin()+24,a.end(),b.begin()+24,b.end()) ||
       (std::equal(a.begin()+24,a.end(),b.begin()+24) &&
        std::lexicographical_compare(a.begin(),a.begin()+24,b.begin(),b.begin()+24));
   };
   for(int id:it->second){
     S y;for(int j=0;j<60;j++)y[j]=gs[id].c[x[gs[id].p[j]]];
     if(bestid==576||less(y,best)){best=y;bestid=id;stabilizer=1;}
     else if(y==best){bestid=std::min(bestid,id);stabilizer++;}
   }
   need(bestid<576&&stabilizer>0);
   out.write((char*)best.data(),60);
   U meta[4]={U(bestid),U(bestid>>8),U(stabilizer),U(stabilizer>>8)};
   out.write((char*)meta,4);rows++;
 }
 need(in.eof()&&in.gcount()==0&&bool(out));
 std::cerr<<"rows "<<rows<<" cached_edges "<<cache.size()<<"\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
