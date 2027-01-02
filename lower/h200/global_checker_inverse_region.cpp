// Invert explicit scrambling words, not coloured states. Compare each inverse
// witness in the canonical outer-edge fibre using its full physical action.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
constexpr int G=11520;
template<class T>void rd(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Row{uint64_t z;uint32_t u,v;uint8_t du,dv;};
bool readrow(istream& f,Row& r){if(!f.read((char*)&r.z,8))return false;rd(f,r.u);rd(f,r.v);rd(f,r.du);rd(f,r.dv);return true;}
using Perm=array<uint8_t,60>;
Perm mul(const Perm& p,const Perm& q){Perm r;for(int i=0;i<60;i++)r[i]=p[q[i]];return r;}
struct Group{Perm iu,ip;uint8_t du,dp;};
struct Record{uint64_t key;uint32_t row;uint16_t k;uint8_t cost;};
int main(int argc,char**argv){
 if(argc!=6)return 2;
 ifstream codec(argv[1],ios::binary),a(argv[2],ios::binary),meta(argv[4],ios::binary);
 uint16_t next[G][16];codec.read((char*)next,sizeof(next));
 uint32_t nk;rd(codec,nk);if(nk!=225)throw runtime_error("K");
 vector<uint16_t> kid(nk);vector<uint8_t> kc(nk);
 for(int i=0;i<nk;i++){rd(codec,kid[i]);rd(codec,kc[i]);}
 vector<array<uint16_t,G>> left(nk);
 for(auto& row:left){codec.read((char*)row.data(),2*G);if(!codec)throw runtime_error("codec");}
 array<Perm,16> moves;for(auto& p:moves){meta.read((char*)p.data(),60);if(!meta)throw runtime_error("moves");}
 Perm solved;meta.read((char*)solved.data(),60);
 array<array<uint8_t,12>,2> sites;for(auto& s:sites)meta.read((char*)s.data(),12);
 vector<Perm> ik(nk);for(auto& p:ik)meta.read((char*)p.data(),60);
 uint16_t ng;rd(meta,ng);vector<Group> groups(ng);
 for(auto& g:groups){meta.read((char*)g.iu.data(),60);meta.read((char*)g.ip.data(),60);rd(meta,g.du);rd(meta,g.dp);}
 if(!meta)throw runtime_error("meta");
 Perm id;for(int i=0;i<60;i++)id[i]=i;
 // BFS order agrees with the corner codec. Faithfulness is checked when built.
 vector<string> corners{string((char*)solved.data(),24)};
 unordered_map<string,int> ci{{corners[0],0}};
 for(size_t i=0;i<corners.size();i++)for(auto& m:moves){
  string q(24,' ');for(int j=0;j<24;j++)q[j]=corners[i][m[j]];
  if(ci.emplace(q,corners.size()).second)corners.push_back(q);
 }
 if(corners.size()!=G)throw runtime_error("corner group");
 int lab[2][256];for(auto& x:lab)fill(begin(x),end(x),-1);
 for(int j=0;j<2;j++){vector<int> colors;for(int i:sites[j])colors.push_back(solved[i]);
  sort(colors.begin(),colors.end());colors.erase(unique(colors.begin(),colors.end()),colors.end());
  if(colors.size()!=4)throw runtime_error("palette");for(int i=0;i<4;i++)lab[j][colors[i]]=i;
 }
 auto center=[&](const Perm& p){
  uint64_t z=0;for(int j=0;j<2;j++)for(int i=0;i<12;i++){
   int c=lab[j][solved[p[sites[j][i]]]];if(c<0)throw runtime_error("palette action");
   z|=uint64_t(c)<<(2*(12*j+i));}return z;
 };
 auto corner=[&](const Perm& p){
  string s(24,' ');for(int i=0;i<24;i++)s[i]=solved[p[i]];
  auto it=ci.find(s);if(it==ci.end())throw runtime_error("corner action");return it->second;
 };
 auto apply=[&](int g,Row w){
  for(int j=0;j<w.du;j++)g=next[g][(w.u>>(4*j))&15];
  for(int j=w.dv-1;j>=0;j--)g=next[g][((w.v>>(4*j))&15)^8];return g;
 };
 vector<Row> rows;string dir=argv[3];
 {ifstream f(dir+"/0.bin",ios::binary);if(!f)throw runtime_error("shard");
  Row w;while(readrow(f,w))if(mix(w.z)%65536==0)rows.push_back(w);}
 vector<Perm> iv;
 for(auto w:rows){
  Perm p=id;
  for(int j=0;j<w.dv;j++)p=mul(p,moves[(w.v>>(4*j))&15]);
  for(int j=w.du-1;j>=0;j--)p=mul(p,moves[((w.u>>(4*j))&15)^8]);
  iv.push_back(p);
 }
 vector<vector<Record>> all(ng);unordered_set<uint64_t>wanted;
 uint64_t generated=0;
 for(int gi=0;gi<ng;gi++){
  auto& g=groups[gi];auto& out=all[gi];
  for(uint32_t ri=0;ri<rows.size();ri++){
   Perm prefix=mul(g.iu,iv[ri]);
   for(int k=0;k<225;k++){
    int cost=rows[ri].du+rows[ri].dv+kc[k]+g.du;if(cost>23)continue;
    Perm p=mul(mul(prefix,ik[k]),g.ip);
    for(int i=24;i<36;i++)if(p[i]!=i)throw runtime_error("edge fixer");
    uint64_t z=center(p);int h=corner(p);
    out.push_back({(z<<14)|uint64_t(h),ri,uint16_t(k),uint8_t(cost)});generated++;
   }
  }
  sort(out.begin(),out.end(),[](auto& x,auto& y){return x.key!=y.key?x.key<y.key:x.cost<y.cost;});
  out.erase(unique(out.begin(),out.end(),[](auto& x,auto& y){return x.key==y.key;}),out.end());
  for(auto& r:out)wanted.insert(r.key>>14);
 }
 unordered_map<uint64_t,uint8_t> oldA;uint64_t z;uint8_t c;
 while(a.read((char*)&z,8)){rd(a,c);if(wanted.count(z))oldA.emplace(z,c);}
 unordered_map<uint64_t,vector<Row>> oldB;uint64_t scanned=0;
 for(int i=0;i<64;i++){ifstream f(dir+"/"+to_string(i)+".bin",ios::binary);if(!f)throw runtime_error("shard");
  Row w;while(readrow(f,w)){scanned++;if(wanted.count(w.z))oldB[w.z].push_back(w);}}
 ofstream samples(argv[5],ios::binary);if(!samples)throw runtime_error("samples");
 uint64_t gain=0,improved=0,distinct=0,ns=0;
 for(uint16_t gi=0;gi<ng;gi++){
  auto& out=all[gi];uint64_t last=~uint64_t(0);array<uint8_t,G> old;
  for(auto& r:out){
   distinct++;uint64_t key=r.key>>14;int h=r.key&16383;
   if(key!=last){
    last=key;old.fill(255);
    if(auto it=oldA.find(key);it!=oldA.end())for(int k=0;k<nk;k++)old[kid[k]]=min<int>(old[kid[k]],it->second+kc[k]);
    if(auto it=oldB.find(key);it!=oldB.end())for(auto w:it->second){
     int g=apply(0,w);for(int k=0;k<nk;k++){int hh=left[k][g];old[hh]=min<int>(old[hh],w.du+w.dv+kc[k]);}
    }
   }
   int prev=old[h]==255?255:old[h]+groups[gi].dp;
   if(prev>23)gain++;else if(r.cost<prev)improved++;
   if(r.cost<prev&&ns<64){
    Row w=rows[r.row];uint16_t hh=h;uint8_t cc=r.cost,oo=min(255,prev);
    samples.write((char*)&w.u,4);samples.write((char*)&w.v,4);
    samples.write((char*)&w.du,1);samples.write((char*)&w.dv,1);
    samples.write((char*)&r.k,2);samples.write((char*)&hh,2);
    samples.write((char*)&gi,2);samples.write((char*)&cc,1);samples.write((char*)&oo,1);ns++;
   }
  }
 }
 cout<<"{\"outer_edges\":"<<ng<<",\"source_rows\":"<<rows.size()<<",\"generated_words\":"<<generated
     <<",\"distinct_inverse_states\":"<<distinct<<",\"scanned_join_rows\":"<<scanned
     <<",\"fixed_frame_additional\":"<<gain<<",\"improved_existing_costs\":"<<improved
     <<",\"samples\":"<<ns<<"}\n";
}
