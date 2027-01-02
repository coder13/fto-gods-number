// Bounded enumeration of full-colour states along shortest edge descents.
// Input metadata is solved + 16 physical move permutations. No distance claim
// outside the fixed shortest-edge-descents language.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
#include <stdexcept>
using B=uint8_t;using P=std::array<B,60>;using E=std::array<int,10>;
void need(bool b){if(!b)throw std::runtime_error("invalid input");}
template<class T>void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
int rank10(const E& e){int used=0,r=0;for(int i=0;i<10;i++){
 int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));used|=1<<x;}return r;}
E decode10(int r){E e;int d[10];for(int i=9;i>=0;i--){d[i]=r%(12-i);r/=12-i;}
 int bits=4095;for(int i=0;i<10;i++){int b=bits;for(int j=0;j<d[i];j++)b&=b-1;
 int x=__builtin_ctz(unsigned(b));e[i]=x;bits^=1<<x;}return e;}
std::string key(const P& p){return std::string((const char*)p.data(),60);}
int main(int argc,char**argv)try{
 need(argc==5);int cap=std::stoi(argv[4]);need(cap>0);
 std::ifstream meta(argv[1],std::ios::binary),df(argv[2],std::ios::binary),in(argv[3],std::ios::binary);
 P solved;read(meta,solved);std::array<P,16> moves;for(auto& m:moves)read(meta,m);
 std::vector<B> dist(239500800);need(bool(df.read((char*)dist.data(),dist.size())));
 int tr[16][12];for(int m=0;m<16;m++)for(int j=0;j<12;j++)tr[m][moves[m][24+j]-24]=j;
 P x;int idx=0;
 while(in.read((char*)x.data(),60)){
  E e;std::array<int,12> inv;int mask=0;
  for(int j=0;j<12;j++){int v=x[24+j]-24;need(v>=0&&v<12&&!(mask&(1<<v)));mask|=1<<v;inv[v]=j;}
  for(int j=0;j<10;j++)e[j]=inv[j];
  int r=rank10(e),d=dist[r],term=0,trans=0,duplicate=0;bool truncated=false;
  std::unordered_set<std::string> seen;seen.reserve(cap);
  auto visit=[&](auto&& self,const P& y,int rank)->void{
   if(truncated)return;
   auto k=key(y);
   if(seen.find(k)!=seen.end()){duplicate++;return;}
   if((int)seen.size()>=cap){truncated=true;return;}
   seen.insert(std::move(k));
   if(!dist[rank]){need(std::equal(y.begin()+24,y.begin()+36,solved.begin()+24));term++;return;}
   E a=decode10(rank);
   for(int m=0;m<16;m++){
    E b;for(int j=0;j<10;j++)b[j]=tr[m][a[j]];
    int nr=rank10(b);if(int(dist[nr])+1!=dist[rank])continue;
    trans++;P z;for(int i=0;i<60;i++)z[i]=y[moves[m][i]];
    self(self,z,nr);if(truncated)return;
   }
  };
  visit(visit,x,r);
  std::cout<<idx++<<"\t"<<d<<"\t"<<seen.size()<<"\t"<<term<<"\t"<<trans<<"\t"<<duplicate<<"\t"<<truncated<<"\n";
 }
 need(in.eof()&&in.gcount()==0);
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
