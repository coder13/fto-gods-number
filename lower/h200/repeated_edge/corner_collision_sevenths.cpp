// Positive-only corner loops from collisions of short coloured-body scrambles.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using B=uint8_t;using State=std::array<B,60>;using Body=std::array<B,36>;
struct Hash {
 size_t operator()(const Body& x)const {
   uint64_t h=1469598103934665603ULL;
   for(B b:x){h^=b;h*=1099511628211ULL;}return h;
 }
};
void need(bool x){if(!x)throw std::runtime_error("invalid input");}
State solved,moves[16];B allow[256];
State step(const State& s,int m){State t;for(int i=0;i<60;i++)t[i]=s[moves[m][i]];return t;}
std::vector<int> unpack(uint64_t code) {
 int n=code>>60;std::vector<int>w(n);
 for(int j=n-1;j>=0;j--){w[j]=code&15;code>>=4;}return w;
}
uint64_t pack(const std::vector<int>& w){uint64_t x=0;for(int m:w)x=(x<<4)|m;return (uint64_t(w.size())<<60)|x;}
State run(State s,const std::vector<int>& w){for(int m:w)s=step(s,m);return s;}
std::unordered_map<Body,uint64_t,Hash> first;
std::unordered_map<std::string,uint64_t> loops;
uint64_t visits=0,collisions=0;
std::vector<int> path;
void visit(const State& s,int maxdepth) {
 visits++;Body body;std::copy_n(s.begin()+24,36,body.begin());
 uint64_t code=pack(path);
 auto [it,inserted]=first.emplace(body,code);
 if(!inserted&&it->second!=code) {
   collisions++;
   auto w=path,other=unpack(it->second);
   for(auto j=other.rbegin();j!=other.rend();j++)w.push_back(*j^8);
   auto y=run(solved,w);
   need(std::equal(y.begin()+24,y.end(),solved.begin()+24));
   if(!std::equal(y.begin(),y.begin()+24,solved.begin())){
     std::string k((char*)y.data(),24);
     auto q=loops.find(k);
     if(q==loops.end()||w.size()<q->second>>60) {
       // The packed format supports at most 14 moves.
       loops[k]=pack(w);
     }
   }
 }
 if((int)path.size()==maxdepth)return;
 for(int m=0;m<16;m++)if(path.empty()||allow[16*path.back()+m]){
   path.push_back(m);visit(step(s,m),maxdepth);path.pop_back();
 }
}
// Probe depth seven with first turn fixed by the transitive move symmetry.
// The depth-six table is unchanged; every discovered loop is constructive.
uint64_t probes=0, matches=0;
void probe(const State& s,int depth) {
 if(depth==7) {
   probes++;Body body;std::copy_n(s.begin()+24,36,body.begin());
   auto it=first.find(body);if(it==first.end())return;
   matches++;
   auto w=path,other=unpack(it->second);
   for(auto j=other.rbegin();j!=other.rend();++j)w.push_back(*j^8);
   auto y=run(solved,w);
   need(std::equal(y.begin()+24,y.end(),solved.begin()+24));
   if(!std::equal(y.begin(),y.begin()+24,solved.begin())){
     std::string k((char*)y.data(),24);
     auto q=loops.find(k);
     if(q==loops.end()||w.size()<(q->second>>60))loops[k]=pack(w);
   }
   return;
 }
 for(int m=0;m<16;m++)if(path.empty()||allow[16*path.back()+m]){
   path.push_back(m);probe(step(s,m),depth+1);path.pop_back();
 }
}
int main(int argc,char**argv)try{
 need(argc==4);int d=std::stoi(argv[3]);need(d>=1&&d<=7);
 std::ifstream f(argv[1],std::ios::binary);f.read((char*)solved.data(),60);
 for(auto& m:moves)f.read((char*)m.data(),60);f.read((char*)allow,256);need(bool(f));
 need(d==7);
 // Transitivity of normalized move symmetries permits fixing the first
 // turn of the stored half to 0. The streamed half ranges over all turns.
 path.push_back(0);visit(step(solved,0),7);path.pop_back();
 probe(solved,0);
 std::ofstream out(argv[2]);need(bool(out));
 const char* hex="0123456789abcdef";
 std::vector<std::string> keys;
 for(auto& entry:loops)keys.push_back(entry.first);
 std::sort(keys.begin(),keys.end());
 for(auto& key:keys){
   for(int m:unpack(loops.at(key)))out<<hex[m];out<<"\n";
 }
 std::cerr<<"visits "<<visits<<" bodies "<<first.size()<<" collisions "<<collisions<<" probes "<<probes<<" matches "<<matches<<" loops "<<loops.size()<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
