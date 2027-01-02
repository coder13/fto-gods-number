// Union selected shortest edge paths for each target edge before comparing
// with the full frozen inner bank. Target-edge fibres are disjoint.
#include <array>
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
constexpr int G=11520;
template<class T>void rd(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Row{uint64_t z;uint32_t u,v;uint8_t du,dv;};
bool readrow(istream& f,Row& r){if(!f.read((char*)&r.z,8))return false;rd(f,r.u);rd(f,r.v);rd(f,r.du);rd(f,r.dv);return true;}
struct Route{vector<uint8_t> u,delta;array<uint8_t,24> sites;};
struct Group{vector<uint8_t> prime;vector<Route> r;};
struct Trace{Row w;uint16_t k;};
int main(int argc,char**argv){
 if(argc!=6)return 2;
 ifstream codec(argv[1],ios::binary),a(argv[2],ios::binary),meta(argv[4],ios::binary);
 uint16_t next[G][16];codec.read((char*)next,sizeof(next));
 uint32_t nk;rd(codec,nk);if(nk!=225)throw runtime_error("K");
 vector<uint16_t> kid(nk);vector<uint8_t> kc(nk);
 for(int i=0;i<nk;i++){rd(codec,kid[i]);rd(codec,kc[i]);}
 vector<array<uint16_t,G>> left(nk);
 for(auto& row:left){codec.read((char*)row.data(),2*G);if(!codec)throw runtime_error("codec");}
 uint16_t ng;rd(meta,ng);vector<Group> groups(ng);
 for(auto& g:groups){
  uint8_t n;rd(meta,n);g.prime.resize(n);meta.read((char*)g.prime.data(),n);
  uint16_t nr;rd(meta,nr);g.r.resize(nr);
  for(auto& r:g.r){
   rd(meta,n);r.u.resize(n);meta.read((char*)r.u.data(),n);
   rd(meta,n);r.delta.resize(n);meta.read((char*)r.delta.data(),n);
   meta.read((char*)r.sites.data(),24);if(!meta)throw runtime_error("meta");
  }
 }
 auto transform=[](uint64_t z,const Route& r){
  uint64_t out=0;for(int i=0;i<24;i++)out|=((z>>(2*r.sites[i]))&3)<<(2*i);return out;
 };
 auto apply=[&](int g,Row w){
  for(int j=0;j<w.du;j++)g=next[g][(w.u>>(4*j))&15];
  for(int j=w.dv-1;j>=0;j--)g=next[g][((w.v>>(4*j))&15)^8];
  return g;
 };
 unordered_map<uint64_t,vector<Row>> source;
 string dir=argv[3];
 {ifstream f(dir+"/0.bin",ios::binary);Row w;while(readrow(f,w))if(mix(w.z)%65536==0)source[w.z].push_back(w);}
 unordered_set<uint64_t> wanted;
 for(auto& [z,rows]:source)for(auto& g:groups)for(auto& r:g.r)wanted.insert(transform(z,r));
 unordered_map<uint64_t,uint8_t> oldA;uint64_t z;uint8_t c;
 while(a.read((char*)&z,8)){rd(a,c);if(wanted.count(z))oldA.emplace(z,c);}
 unordered_map<uint64_t,vector<Row>> oldB;uint64_t scanned=0;
 for(int i=0;i<64;i++){ifstream f(dir+"/"+to_string(i)+".bin",ios::binary);if(!f)throw runtime_error("shard");
  Row w;while(readrow(f,w)){scanned++;if(wanted.count(w.z))oldB[w.z].push_back(w);}}
 // Minimize the inner cost over all W and corner loops for each source centre.
 struct Inner{array<uint8_t,G> cost;array<Trace,G> trace;};
 unordered_map<uint64_t,Inner> inner;
 for(auto& [key,rows]:source){
  auto& in=inner[key];in.cost.fill(255);
  for(auto w:rows){int g=apply(0,w);for(int k=0;k<nk;k++){
   int h=left[k][g],v=w.du+w.dv+kc[k];if(v<in.cost[h]){in.cost[h]=v;in.trace[h]={w,uint16_t(k)};}
  }}
 }
 ofstream samples(argv[5],ios::binary);if(!samples)throw runtime_error("samples");
 uint64_t gain=0,improved=0,ns=0,visited=0;
 for(uint16_t gi=0;gi<ng;gi++){
  auto& group=groups[gi];
  // value encodes cost and winning final move. One entry per actual inner state.
  unordered_map<uint64_t,array<uint16_t,G>> best;
  vector<array<uint16_t,G>> perm(group.r.size()),inv(group.r.size());
  for(int m=0;m<(int)group.r.size();m++)for(int h=0;h<G;h++){
   int hh=h;for(int x:group.r[m].delta)hh=next[hh][x];
   perm[m][h]=hh;inv[m][hh]=h;
  }
  for(auto& [src,in]:inner)for(int m=0;m<(int)group.r.size();m++){
   auto& r=group.r[m];uint64_t target=transform(src,r);
   auto [it,inserted]=best.try_emplace(target);
   if(inserted)it->second.fill(65535);
   auto& out=it->second;
   for(int h=0;h<G;h++)if(in.cost[h]!=255){
    int cost=in.cost[h]+r.u.size();
    if(cost<=23){uint16_t val=cost*256+m;auto& dst=out[perm[m][h]];if(val<dst)dst=val;}
   }
  }
  visited+=best.size();
  for(auto& [target,vals]:best){
   array<uint8_t,G> old;old.fill(255);
   if(auto it=oldA.find(target);it!=oldA.end())
    for(int k=0;k<nk;k++)old[kid[k]]=min<int>(old[kid[k]],it->second+kc[k]);
   if(auto it=oldB.find(target);it!=oldB.end())for(auto w:it->second){
    int g=apply(0,w);for(int k=0;k<nk;k++){
     int h=left[k][g];old[h]=min<int>(old[h],w.du+w.dv+kc[k]);}}
   for(int h=0;h<G;h++)if(vals[h]!=65535){
    int cost=vals[h]/256,m=vals[h]%256;
    int prev=old[h]==255?255:old[h]+group.prime.size();
    if(prev>23)gain++;else if(cost<prev)improved++;
    if(cost<prev&&ns<64){
     bool found=false;
     for(auto& [src,in]:inner)if(transform(src,group.r[m])==target){
      int orig=inv[m][h];auto t=in.trace[orig];
      uint64_t srcz=src;uint16_t hh=orig;uint8_t mm=m,cc=cost,oo=prev;
      samples.write((char*)&srcz,8);samples.write((char*)&target,8);
      samples.write((char*)&t.w.u,4);samples.write((char*)&t.w.v,4);
      samples.write((char*)&t.w.du,1);samples.write((char*)&t.w.dv,1);
      samples.write((char*)&t.k,2);samples.write((char*)&hh,2);
      samples.write((char*)&gi,2);samples.write((char*)&mm,1);
      samples.write((char*)&cc,1);samples.write((char*)&oo,1);
      found=true;ns++;break;
     }
     if(!found)throw runtime_error("trace");
    }
   }
  }
 }
 cout<<"{\"target_edges\":"<<ng<<",\"source_centers\":"<<source.size()
     <<",\"target_center_keys_by_edge\":"<<visited<<",\"scanned_join_rows\":"<<scanned
     <<",\"fixed_frame_additional\":"<<gain<<",\"improved_existing_costs\":"<<improved
     <<",\"samples\":"<<ns<<"}\n";
}
