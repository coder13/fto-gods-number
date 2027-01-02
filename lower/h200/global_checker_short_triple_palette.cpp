// Exact pre-triple center-palette prices for a fixed decoded target guard.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using Perm=std::array<unsigned char,60>;
using Pal=std::array<unsigned char,12>;
struct Hash {
  size_t operator()(const Pal& p) const {
    size_t h=1469598103934665603ULL;
    for(auto v:p){h^=v;h*=1099511628211ULL;}return h;
  }
};
struct Item { Perm p;std::vector<unsigned char> w; };
struct Best { unsigned char n;std::array<unsigned char,7> w; };
int main(int argc,char**argv) {
  if(argc!=3)return 2;
  std::ifstream in(argv[1],std::ios::binary);Perm frame;
  in.read((char*)frame.data(),60);std::vector<Item> ball[2];
  for(auto&v:ball){
    uint32_t n;in.read((char*)&n,4);
    for(uint32_t i=0;i<n;i++){
      Item a;unsigned char d;in.read((char*)&d,1);a.w.resize(d);
      in.read((char*)a.w.data(),d);in.read((char*)a.p.data(),60);v.push_back(a);
    }
  }
  if(!in)return 3;
  constexpr std::array<int,12> sites={45,46,47,48,49,50,54,55,56,57,58,59};
  std::array<int,60> idx;idx.fill(-1);
  for(int i=0;i<12;i++)idx[sites[i]]=i;
  std::unordered_map<Pal,Best,Hash> out;uint64_t count=0;
  for(int s=0;s<2;s++)
    for(const auto&a:ball[s])if(!a.w.empty())
    for(const auto&b:ball[1-s])if(!b.w.empty()&&b.w.size()<=2)
    for(const auto&c:ball[s])if(!c.w.empty()&&a.w.size()+c.w.size()<=5){
      count++;Pal q;
      for(int j:sites){
        int k=idx[a.p[b.p[c.p[j]]]];
        if(k<0)return 4;
        q[k]=frame[j];
      }
      Best v{};v.n=0;
      for(const auto*z:{&a,&b,&c})for(auto m:z->w)v.w[v.n++]=m;
      auto it=out.find(q);
      if(it==out.end()||v.n<it->second.n||
          (v.n==it->second.n&&v.w<it->second.w))out[q]=v;
    }
  std::ofstream f(argv[2],std::ios::binary);
  for(const auto&[p,v]:out){
    f.write((const char*)p.data(),12);f.write((const char*)&v.n,1);
    f.write((const char*)v.w.data(),7);
  }
  std::cerr<<"tuples="<<count<<" distinct_palettes="<<out.size()<<"\n";
}
