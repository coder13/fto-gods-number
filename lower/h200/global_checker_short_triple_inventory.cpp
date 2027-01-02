// Enumerate priced three-run actions preserving the selected center readings.
// Input is two depth-four board balls and the selected physical frame.
#include <array>
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using Perm=std::array<unsigned char,60>;
struct Hash {
  size_t operator()(const Perm& p) const {
    uint64_t h=1469598103934665603ULL;
    for(auto x:p) { h^=x; h*=1099511628211ULL; }
    return h;
  }
};
struct Item { Perm p; std::vector<unsigned char> w; };
struct Best { unsigned char n; std::array<unsigned char,7> w; };
int main(int argc,char**argv) {
  if(argc!=3) return 2;
  std::ifstream in(argv[1],std::ios::binary);
  Perm frame; in.read((char*)frame.data(),60);
  std::vector<Item> ball[2];
  for(auto &v:ball) {
    uint32_t n; in.read((char*)&n,4);
    for(uint32_t i=0;i<n;i++) {
      Item a; unsigned char d; in.read((char*)&d,1);
      a.w.resize(d); in.read((char*)a.w.data(),d); in.read((char*)a.p.data(),60);
      v.push_back(a);
    }
  }
  if(!in) return 3;
  std::array<int,12> sites={45,46,47,48,49,50,54,55,56,57,58,59};
  std::unordered_map<Perm,Best,Hash> out;
  uint64_t raw=0,pass=0;
  for(int side=0;side<2;side++) {
    for(const auto&a:ball[side]) if(!a.w.empty())
    for(const auto&b:ball[1-side]) if(!b.w.empty() && b.w.size()<=2)
    for(const auto&c:ball[side]) if(!c.w.empty() && a.w.size()+c.w.size()<=5) {
      raw++;
      bool ok=true;
      for(int j:sites) if(frame[a.p[b.p[c.p[j]]]]!=frame[j]) {ok=false;break;}
      if(!ok) continue;
      pass++;
      Perm p;for(int j=0;j<60;j++) p[j]=a.p[b.p[c.p[j]]];
      Best v{};v.n=0;
      for(const auto*z:{&a,&b,&c}) for(auto m:z->w) v.w[v.n++]=m;
      auto it=out.find(p);
      if(it==out.end() || v.n<it->second.n ||
         (v.n==it->second.n && v.w<it->second.w)) out[p]=v;
    }
  }
  std::ofstream f(argv[2],std::ios::binary);
  for(const auto&[p,v]:out) {
    f.write((const char*)p.data(),60);f.write((const char*)&v.n,1);
    f.write((const char*)v.w.data(),7);
  }
  std::cerr<<"raw="<<raw<<" guard="<<pass<<" distinct="<<out.size()<<"\n";
}
