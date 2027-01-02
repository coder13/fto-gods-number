// Enumerate labelled-site word relations through length seven.
// Input is 16 move permutations of 60 bytes followed by the 256 allow bits.
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <unordered_map>
using namespace std;
using P=array<uint8_t,60>;
struct Hash {
 size_t operator()(const P& p) const noexcept {
  uint64_t h=0x9e3779b97f4a7c15ull;
  for(int i=0;i<56;i+=8) {
   uint64_t x;memcpy(&x,p.data()+i,8);
   h ^= x + 0x9e3779b97f4a7c15ull + (h<<6) + (h>>2);
  }
  uint32_t x;memcpy(&x,p.data()+56,4);
  return h^(uint64_t(x)*0x9e3779b97f4a7c15ull);
 }
};
P moves[16];
uint8_t allow_[256];
P advance_(const P& p,int m) {
 P q; for(int i=0;i<60;i++)q[i]=p[moves[m][i]]; return q;
}
unordered_map<P,uint64_t,Hash> short_;
ostream* dest;
uint64_t rules=0, visits=0;
string show(uint64_t code,int n) {
 string s(n,'0');const char *hex="0123456789abcdef";
 for(int i=n-1;i>=0;i--){s[i]=hex[code&15];code>>=4;}
 return s;
}
void index_(const P& p,int n,int last,uint64_t code) {
 auto [it,inserted]=short_.emplace(p,(uint64_t(n)<<32)|code);
 if(!inserted && n<int(it->second>>32))it->second=(uint64_t(n)<<32)|code;
 if(n==6)return;
 for(int m=0;m<16;m++)if(last<0 || allow_[16*last+m])
  index_(advance_(p,m),n+1,m,(code<<4)|m);
}
void scan_(const P& p,int n,int last,uint64_t code) {
 if(n==7) {
  visits++;
  auto it=short_.find(p);
  if(it!=short_.end()) {
   int len=it->second>>32;
   *dest<<show(code,7)<<"\t"<<show(it->second & 0xffffffffull,len)<<"\n";
   rules++;
  }
  return;
 }
 for(int m=0;m<16;m++)if(last<0 || allow_[16*last+m])
  scan_(advance_(p,m),n+1,m,(code<<4)|m);
}
int main(int argc,char**argv) {
 if(argc!=3)return 1;
 ifstream in(argv[1],ios::binary);
 in.read(reinterpret_cast<char*>(moves),sizeof(moves));
 in.read(reinterpret_cast<char*>(allow_),sizeof(allow_));
 if(!in)return 2;
 ofstream out(argv[2]);if(!out)return 3;dest=&out;
 P id;for(int i=0;i<60;i++)id[i]=i;
 short_.max_load_factor(.85f);short_.reserve(7000000);
 index_(id,0,-1,0);
 cerr<<"short endpoints "<<short_.size()<<"\n";
 scan_(id,0,-1,0);
 cerr<<"seven words "<<visits<<" rules "<<rules<<"\n";
 return out?0:4;
}
