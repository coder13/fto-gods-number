// Full-site canonical keys for a bounded inverse-ball pilot.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using C=std::array<U,24>;using E=std::array<U,12>;using Y=std::array<U,120>;
template<class T>struct Hash{size_t operator()(const T& x)const{uint64_t h=1469598103934665603ULL;for(U v:x){h^=v;h*=1099511628211ULL;}return h;}};
void ck(bool b){if(!b)throw std::runtime_error("invariant");}
template<class T>std::vector<T> read(std::string p){std::ifstream f(p,std::ios::binary|std::ios::ate);ck(bool(f));auto n=f.tellg();ck(n>=0&&n%sizeof(T)==0);f.seekg(0);std::vector<T> v(n/sizeof(T));ck(bool(f.read((char*)v.data(),n)));return v;}
S act(const S& x,const S& p){S y;for(int j=0;j<60;j++)y[j]=x[p[j]];return y;}
S transform(const S& x,const Y& p){S y;for(int j=0;j<60;j++)y[j]=p[60+x[p[j]]];return y;}
int main(int argc,char**argv)try{
 ck(argc==2);std::string d=argv[1];
 auto roots=read<S>(d+"/b"),core=read<S>(d+"/bc"),trit=read<S>(d+"/bt"),gi=read<S>(d+"/gi"),wi=read<S>(d+"/wi");
 auto sy=read<Y>(d+"/sym"),all=read<Y>(d+"/all"),sw=read<Y>(d+"/swap");S solved=read<S>(d+"/solved")[0];
 ck(roots.size()==30416&&core.size()==11520&&trit.size()==81&&gi.size()==933088&&wi.size()<=16&&sy.size()==288&&all.size()==576&&sw.size()==1);
 std::unordered_map<C,int,Hash<C>> vis,ci;std::vector<S> invc(core.size());
 for(int i=0;i<11520;i++){C x,y;for(int j=0;j<24;j++){x[j]=core[i][j];y[j]=solved[x[j]];}ck(ci.emplace(x,i).second&&vis.emplace(y,i).second);for(int j=0;j<60;j++)invc[i][core[i][j]]=j;}
 std::unordered_map<E,int,Hash<E>> ti;
 for(int i=0;i<81;i++){E e;for(int j=0;j<12;j++)e[j]=trit[i][24+j];ck(ti.emplace(e,i).second);}
 // B's core fixes edges, and its trits fix corners. Normalize corners by
 // the unique core inverse, then minimize the edge over the 81 trits.
 std::unordered_map<E,int,Hash<E>> edgecache;
 auto key=[&](const S& x){
  C c;std::copy_n(x.begin(),24,c.begin());int ci0=vis.at(c);
  E e;std::copy_n(x.begin()+24,12,e.begin());auto it=edgecache.find(e);
  int t;
  if(it==edgecache.end()){
   E best;best.fill(255);t=-1;
   for(int i=0;i<81;i++){if(x[trit[i][24]]>best[0])continue;E v;for(int j=0;j<12;j++)v[j]=x[trit[i][24+j]];
    if(v<best){best=v;t=i;}}
   ck(t>=0);edgecache.emplace(e,t);
  }else t=it->second;
  S k;for(int j=0;j<60;j++)k[j]=x[trit[t][invc[ci0][j]]];
  return k;
 };
 struct Rec{S key;uint32_t row;uint16_t sym;};
 std::vector<Rec> index;index.reserve(roots.size()*sy.size());
 for(int r=0;r<int(roots.size());r++)for(int s=0;s<int(sy.size());s++)
  index.push_back({key(transform(roots[r],sy[s])),uint32_t(r),uint16_t(s)});
 std::sort(index.begin(),index.end(),[](const Rec&a,const Rec&b){return a.key<b.key;});
 std::cerr<<"indexed "<<index.size()<<std::endl;
 auto match=[&](const S& y){
  S k=key(y);auto it=std::lower_bound(index.begin(),index.end(),k,[](const Rec&r,const S& k){return r.key<k;});
  return it!=index.end()&&it->key==k ? &*it : nullptr;
 };
 std::unordered_map<E,std::vector<int>,Hash<E>> canon_cache;
 auto canonical=[&](const S& x){
  E e;std::copy_n(x.begin()+24,12,e.begin());auto it=canon_cache.find(e);
  if(it==canon_cache.end()){
   E best;best.fill(255);std::vector<int> which;
   for(int i=0;i<int(all.size());i++){E z;for(int j=0;j<12;j++)z[j]=all[i][60+x[all[i][24+j]]];
    if(z<best){best=z;which.clear();}if(z==best)which.push_back(i);}
   it=canon_cache.emplace(e,std::move(which)).first;
  }
  S best;best.fill(255);for(int i:it->second)best=std::min(best,transform(x,all[i]));return best;
 };
 for(int i=0;i<1000;i++){
  S z=transform(roots[(i*7919)%roots.size()],sy[(i*31)%sy.size()]);
  z=act(act(z,core[(i*97)%core.size()]),trit[(i*17)%trit.size()]);
  ck(match(z));
  if(i<100)ck(canonical(z)==canonical(transform(z,all[(i*29)%all.size()])));
 }
 std::unordered_set<S,Hash<S>> seen;seen.reserve(wi.size()*gi.size());
 uint64_t total=0,oldb=0,olda=0,oldboth=0,fresh=0;
 for(int w=0;w<int(wi.size());w++){
  uint64_t b=0,a=0,ab=0,n=0;
  for(int gi0=0;gi0<int(gi.size());gi0++){const auto& g=gi[gi0];
   S y=act(act(solved,g),wi[w]);
   auto rb=match(y),ra=match(transform(y,sw[0]));bool hb=rb!=nullptr,ha=ra!=nullptr;
   if(hb||ha){auto r=hb?rb:ra;std::cout<<"witness "<<w<<" "<<gi0<<" "<<(hb?"B":"A")<<" "<<r->row<<" "<<r->sym<<std::endl;}
   b+=hb;a+=ha;ab+=hb&&ha;
   if(!hb&&!ha)n+=seen.insert(canonical(y)).second;
  }
  total+=gi.size();oldb+=b;olda+=a;oldboth+=ab;fresh+=n;
  std::cout<<"ball "<<w<<" states "<<gi.size()<<" old_B "<<b<<" old_A "<<a<<" both "<<ab<<" new_orbits "<<n<<std::endl;
 }
 std::cout<<"total "<<total<<" old_B "<<oldb<<" old_A "<<olda<<" both "<<oldboth<<" new_full_symmetry_orbits "<<fresh<<" edge_cache "<<canon_cache.size()<<std::endl;
}catch(const std::exception&e){std::cerr<<e.what()<<std::endl;return 1;}
