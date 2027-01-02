// Exact membership in one selected fixed-frame ordered product k v u.
// The edge descent is deterministic; v uses the least recorded middle cost,
// preferring the edge-fibre witness on ties. No unrestricted distance claim.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using B=uint8_t;using P=std::array<B,60>;using E=std::array<int,10>;
struct G{P p,c;};
void need(bool x){if(!x)throw std::runtime_error("invalid input");}
template<class T>void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
std::string key(const B* x,int n){return std::string((char*)x,n);}
int rank10(const E& e){int used=0,r=0;for(int i=0;i<10;i++){
 int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));used|=1<<x;}return r;}
E decode10(int r){E e;int d[10];for(int i=9;i>=0;i--){d[i]=r%(12-i);r/=12-i;}
 int bits=4095;for(int i=0;i<10;i++){int b=bits;for(int j=0;j<d[i];j++)b&=b-1;
 int x=__builtin_ctz(unsigned(b));e[i]=x;bits^=1<<x;}return e;}
struct Middle{uint32_t u=0,v=0;B du=0,dv=0,cost=0,hasB=0;};
struct EdgePath{P inv;uint64_t word;B len;};
int main(int argc,char**argv)try{
 need(argc==10||argc==11);
 bool trace=argc==11;
 uint32_t real=std::stoul(argv[9]);
 std::ifstream fac(argv[1],std::ios::binary),meta(argv[2],std::ios::binary),
  distf(argv[3],std::ios::binary),unionf(argv[4],std::ios::binary),
  fibre(argv[5],std::ios::binary),sample(argv[6],std::ios::binary),in(argv[7],std::ios::binary);
 std::ofstream out(argv[8],std::ios::binary);
 std::array<G,576> gs;for(auto& g:gs){read(fac,g.p);read(fac,g.c);}
 P solved;read(meta,solved);std::array<P,16> moves;for(auto& m:moves)read(meta,m);
 std::array<B,24> sites;read(meta,sites);
 uint32_t nc;read(meta,nc);need(nc==225);
 std::unordered_map<std::string,std::pair<uint32_t,B>> corners;
 for(uint32_t i=0;i<nc;i++){std::array<B,24> c;B n;read(meta,c);read(meta,n);
  need(corners.emplace(key(c.data(),24),std::make_pair(i,n)).second);}
 std::vector<B> dist(239500800);need(bool(distf.read((char*)dist.data(),dist.size())));
 int tr[16][12];for(int m=0;m<16;m++)for(int j=0;j<12;j++)tr[m][moves[m][24+j]-24]=j;
 int label[2][256]{};for(int s=0;s<2;s++){
  std::array<B,12> a;for(int j=0;j<12;j++)a[j]=solved[sites[12*s+j]];
  std::sort(a.begin(),a.end());int k=0;for(int j=0;j<12;j++)if(!j||a[j]!=a[j-1])label[s][a[j]]=k++;
  need(k==4);
 }
 std::unordered_map<uint64_t,B> aCosts;aCosts.reserve(10000000);
 uint64_t ck;B cost;
 while(unionf.read((char*)&ck,8)){read(unionf,cost);need(aCosts.emplace(ck,cost).second);}
 need(aCosts.size()==9623175);
 std::unordered_map<uint64_t,Middle> bCosts;bCosts.reserve(7500000);
 uint32_t u,v;B du,dv;uint64_t fibreRows=0;
 while(fibre.read((char*)&ck,8)){read(fibre,u);read(fibre,v);read(fibre,du);read(fibre,dv);
  Middle z;z.u=u;z.v=v;z.du=du;z.dv=dv;z.cost=du+dv;z.hasB=1;
  need(bCosts.emplace(ck,z).second);fibreRows++;
 }
 need(fibreRows==7234379);
 std::unordered_map<uint64_t,std::vector<Middle>> variants;
 uint64_t sampleRows=0;
 while(sample.read((char*)&ck,8)){read(sample,u);read(sample,v);read(sample,du);read(sample,dv);
  Middle z;z.u=u;z.v=v;z.du=du;z.dv=dv;z.cost=du+dv;z.hasB=1;
  variants[ck].push_back(z);sampleRows++;
 }
 need(variants.size()==174300&&sampleRows==2014080);
 std::unordered_map<std::string,EdgePath> cache;cache.reserve(250000);
 auto edgepath=[&](const P& y)->const EdgePath&{
  std::string k=key(y.data()+24,12);auto it=cache.find(k);if(it!=cache.end())return it->second;
  std::array<int,12> inv;int mask=0;for(int i=0;i<12;i++){
   int v=y[24+i]-24;need(v>=0&&v<12&&!(mask&(1<<v)));mask|=1<<v;inv[v]=i;}
  E e;std::copy_n(inv.begin(),10,e.begin());int r=rank10(e),n=0;int path[32];
  while(dist[r]){bool found=false;for(int m=0;m<16;m++){E f;
    for(int j=0;j<10;j++)f[j]=tr[m][e[j]];int t=rank10(f);
    if(int(dist[t])+1==dist[r]){need(n<16);path[n++]=m;r=t;e=decode10(r);found=true;break;}}
   need(found);
  }
  EdgePath z;z.len=n;z.word=0;P p;for(int i=0;i<60;i++)p[i]=i;
  for(int j=0;j<n;j++){int m=path[n-1-j]^8;z.word|=uint64_t(m)<<(4*j);
   P old=p;for(int i=0;i<60;i++)p[i]=old[moves[m][i]];}
  for(int i=0;i<60;i++)z.inv[p[i]]=i;
  return cache.emplace(k,z).first->second;
 };
 auto corner_for=[&](const P& z,const Middle& v0,int ulen,bool allowTrace=false)->int {
  if(!allowTrace&&ulen+v0.cost>23)return -1;
  std::array<B,24> c;std::copy_n(z.begin(),24,c.begin());
  if(v0.hasB){
   std::array<B,24> p;for(int i=0;i<24;i++)p[i]=i;
   auto apply=[&](int m){auto old=p;for(int i=0;i<24;i++)p[i]=old[moves[m][i]];};
   for(int j=0;j<v0.du;j++)apply((v0.u>>(4*j))&15);
   for(int j=v0.dv-1;j>=0;j--)apply(((v0.v>>(4*j))&15)^8);
   for(int i=0;i<24;i++)c[p[i]]=z[i];
  }
  auto it=corners.find(key(c.data(),24));
  if(it==corners.end()||(!allowTrace&&ulen+v0.cost+it->second.second>23))return -1;
  return it->second.first;
 };
 struct Hit{uint32_t g,ci;uint64_t u,key;B lu,cost;Middle v;};
 P x;uint32_t n=0;uint64_t baseline=0,expanded=0,fresh=0,frames=0;
 while(in.read((char*)x.data(),60)){
  bool old=false;std::vector<Hit> hits;
  for(uint32_t g=0;g<576;g++){
   P y;for(int i=0;i<60;i++)y[i]=gs[g].c[x[gs[g].p[i]]];
   const EdgePath& u0=edgepath(y);P z;for(int i=0;i<60;i++)z[i]=y[u0.inv[i]];
   need(std::equal(z.begin()+24,z.begin()+36,solved.begin()+24));
   uint64_t center=0;for(int s=0;s<2;s++)for(int j=0;j<12;j++)
    center|=uint64_t(label[s][z[sites[12*s+j]]])<<(2*(12*s+j));
   auto ac=aCosts.find(center);
   if(ac!=aCosts.end()){Middle a;a.cost=ac->second;if(corner_for(z,a,u0.len)>=0)old=true;}
   auto bc=bCosts.find(center);
   if(bc!=bCosts.end()&&corner_for(z,bc->second,u0.len)>=0)old=true;
   auto it=variants.find(center);if(it==variants.end())continue;
   for(auto v0:it->second){
    int ci=corner_for(z,v0,u0.len,trace);if(ci<0)continue;
    hits.push_back({g,uint32_t(ci),u0.word,center,u0.len,v0.cost,v0});frames++;
   }
  }
  baseline+=old;expanded+=old||!hits.empty();
  if((!old||n>=real)&&!hits.empty()){
   fresh++;
   for(auto h:hits){
    out.write((char*)&n,4);out.write((char*)&h.g,4);out.write((char*)&h.ci,4);
    out.write((char*)&h.u,8);out.write((char*)&h.lu,1);out.write((char*)&h.key,8);
    out.write((char*)&h.cost,1);B one=1;out.write((char*)&one,1);
    out.write((char*)&h.v.u,4);out.write((char*)&h.v.v,4);
    out.write((char*)&h.v.du,1);out.write((char*)&h.v.dv,1);
   }
  }
  n++;
 }
 need(in.eof()&&in.gcount()==0&&bool(out));
 std::cerr<<"targets "<<n<<" baseline "<<baseline<<" expanded "<<expanded
          <<" fresh "<<fresh<<" variant_frames "<<frames<<" edge_cache "<<cache.size()<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
