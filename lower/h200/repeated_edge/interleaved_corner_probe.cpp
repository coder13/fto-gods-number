// Find body matches after undoing a short corner loop in every symmetry frame.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
using B=uint8_t;using P=std::array<B,60>;
struct Action{P p,c;};
static void need(bool x){if(!x)throw std::runtime_error("invalid input");}
template<class T>static void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
static std::string key(const B* p,int n){return std::string((const char*)p,n);}
int main(int argc,char**argv)try{
 need(argc==5);
 std::ifstream f(argv[1],std::ios::binary),t(argv[2],std::ios::binary),k(argv[3],std::ios::binary);
 std::ofstream o(argv[4],std::ios::binary);need(bool(f)&&bool(t)&&bool(k)&&bool(o));
 std::array<Action,576> gs;for(auto& g:gs){read(f,g.p);read(f,g.c);}
 uint32_t nk,nb;read(f,nk);need(nk==225);f.seekg(24*nk,std::ios::cur);read(f,nb);need(nb==485857);
 std::unordered_map<std::string,uint32_t> bodies;
 std::unordered_set<std::string> edges;
 for(uint32_t i=0;i<nb;i++){
   std::array<B,36>b;std::array<B,24>p;read(f,b);read(f,p);
   need(bodies.emplace(key(b.data(),36),i).second);edges.insert(key(b.data(),12));
 }
 need(f.peek()==EOF);
 uint32_t nloops;read(k,nloops);need(nloops<=32);
 std::array<P,32> back;
 for(unsigned i=0;i<nloops;i++){
   read(k,back[i]);for(int j=24;j<36;j++)need(back[i][j]==j);
 }
 need(k.peek()==EOF);
 P x;uint32_t n=0;uint64_t matches=0;
 while(t.read((char*)x.data(),60)){
   for(unsigned g=0;g<576;g++){
     auto& a=gs[g];std::array<B,36>b;
     for(int j=0;j<12;j++)b[j]=a.c[x[a.p[24+j]]];
     if(!edges.count(key(b.data(),12)))continue;
     for(unsigned l=0;l<nloops;l++){
       for(int j=0;j<36;j++)b[j]=a.c[x[a.p[back[l][24+j]]]];
       auto it=bodies.find(key(b.data(),36));
       if(it!=bodies.end()){
         uint32_t row[4]={n,g,l,it->second};o.write((char*)row,sizeof row);matches++;
       }
     }
   }
   n++;
 }
 need(t.eof()&&t.gcount()==0&&bool(o));
 std::cerr<<"targets "<<n<<" matches "<<matches<<"\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
