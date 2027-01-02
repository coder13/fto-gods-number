// Join target prefixes to intermediate states of certified source solutions.
// Hash hits are candidates only. Python reconstructs and checks full states.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Entry {uint64_t hash,ref;bool operator<(const Entry&o)const{return hash<o.hash;}};
uint64_t hash_(const P& p) {
 uint64_t h=0x9e3779b97f4a7c15ull;
 for(int i=0;i<56;i+=8){uint64_t x;memcpy(&x,p.data()+i,8);h^=x+0x9e3779b97f4a7c15ull+(h<<6)+(h>>2);}
 uint32_t x;memcpy(&x,p.data()+56,4);h^=uint64_t(x)*0x9e3779b97f4a7c15ull;
 h^=h>>30;h*=0xbf58476d1ce4e5b9ull;h^=h>>27;h*=0x94d049bb133111ebull;
 return h^(h>>31);
}
P apply_(const P&s,const P&p){P t;for(int i=0;i<60;i++)t[i]=s[p[i]];return t;}
uint32_t read32(ifstream&f){uint32_t x;f.read((char*)&x,4);return x;}
int main(int argc,char**argv) {
 if(argc!=6)return 1;
 ifstream model(argv[1],ios::binary), targets(argv[2],ios::binary),
          sources(argv[3],ios::binary), corners(argv[4],ios::binary);
 ofstream out(argv[5],ios::binary);
 P moves[16],prefix[4096];uint8_t plen[4096];
 model.read((char*)moves,sizeof(moves));
 uint32_t np=read32(model);
 if(np>4096)return 2;
 for(uint32_t i=0;i<np;i++){model.read((char*)&plen[i],1);model.read((char*)prefix[i].data(),60);}
 uint32_t nt=read32(targets);
 vector<Entry> index;index.reserve(size_t(nt)*np);
 for(uint32_t t=0;t<nt;t++) {
  P s;targets.read((char*)s.data(),60);
  for(uint32_t p=0;p<np;p++)index.push_back({hash_(apply_(s,prefix[p])),(uint64_t(t)<<12)|p});
 }
 if(!targets || !model)return 3;
 sort(index.begin(),index.end());
 // Narrow each binary search to the top 16 hash bits.
 vector<size_t> bucket(65537);size_t at=0;
 for(size_t b=0;b<=65536;b++){
  while(at<index.size() && (index[at].hash>>48)<b)at++;
  bucket[b]=at;
 }
 vector<array<uint8_t,24>> cs(11520);
 for(auto &c:cs)corners.read((char*)c.data(),24);
 uint32_t ns=read32(sources);uint64_t probes=0,hits=0;
 for(uint32_t r=0;r<ns;r++) {
  array<uint8_t,36> body;sources.read((char*)body.data(),36);
  for(uint32_t c=0;c<11520;c++) {
   uint8_t len;array<uint8_t,23>w;
   sources.read((char*)&len,1);sources.read((char*)w.data(),23);
   if(len>23)return 4;
   P s;copy(cs[c].begin(),cs[c].end(),s.begin());copy(body.begin(),body.end(),s.begin()+24);
   for(uint32_t j=0;j<=len;j++) {
    uint64_t h=hash_(s);probes++;
    size_t b=h>>48;
    auto lo=lower_bound(index.begin()+bucket[b],index.begin()+bucket[b+1],Entry{h,0});
    for(auto it=lo;it!=index.end() && it->hash==h;++it){
     uint32_t pi=it->ref&4095;
     if(plen[pi]+len-j>23)continue;
     uint32_t rec[5]={r,c,j,uint32_t(it->ref>>12),pi};
     out.write((char*)rec,sizeof(rec));hits++;
    }
    if(j<len)s=apply_(s,moves[w[j]]);
   }
  }
 }
 cerr<<"target_prefixes "<<index.size()<<" source_probes "<<probes<<" hash_hits "<<hits<<"\n";
 return sources&&corners&&out?0:5;
}
