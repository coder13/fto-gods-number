// Score a small conjugate-closure sample against the original ORW1 witnesses.
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <array>
using U=uint32_t;
using Mask=__uint128_t;
constexpr U C=11520,E=81,H=C*E;
constexpr Mask all=(Mask(1)<<E)-1;
struct Reader {
 std::ifstream f;
 Reader(const char *p):f(p,std::ios::binary){assert(f);}
 template<class T> void read(T *v,size_t n){assert(bool(f.read((char*)v,n*sizeof(T))));}
 U word(){U x;read(&x,1);return x;}
};
U diff(U a,U b){
 U z=0;
 for(U p=1;p<E;p*=3) z+=((a/p%3+3-b/p%3)%3)*p;
 return z;
}
struct Table {
 std::vector<uint16_t> rel=std::vector<uint16_t>(C*C);
 std::vector<Mask> mask=std::vector<Mask>(7*H);
 Table(const char *p) {
  Reader f(p);assert(f.word()==0x314c4552);
  f.f.seekg(24*C*2,std::ios::cur);f.read(rel.data(),rel.size());
  std::vector<uint8_t> d(H);f.read(d.data(),H);
  std::array<std::array<U,E>,E> sub{};
  for(U a=0;a<E;a++)for(U b=0;b<E;b++)sub[a][b]=diff(a,b);
  for(U b=0;b<E;b++) for(U c=0;c<C;c++) {
   Mask layer[12]{};
   for(U e=0;e<E;e++){U z=d[c*E+sub[e][b]];assert(z<=11);layer[z]|=Mask(1)<<e;}
   Mask v=all;
   for(U r=0;r<=10;r++){v&=~layer[r];if(r>=4)mask[(r-4)*H+b*C+c]=v;}
  }
 }
 U missing(std::vector<U> row,U budget){
  std::sort(row.begin(),row.end());
  if(row.empty())return H;
  if((row[0]>>20)+11<=budget)return 0;
  U n=0;
  for(U c=0;c<C;c++) {
   Mask v=all;
   for(U x:row){
    U d=x>>20,h=x&0xfffff;assert(d<=16&&h<H);
    if(d<=11)return 0;
    U r=budget-d;assert(r>=4&&r<=10);
    v &= mask[(r-4)*H+(h/C)*C+rel[(h%C)*C+c]];
    if(!v)break;
   }
   n+=__builtin_popcountll(uint64_t(v))+__builtin_popcountll(uint64_t(v>>64));
  }
  return n;
 }
};
int main(int argc,char **argv){
 assert(argc==3);Table tab(argv[1]);Reader f(argv[2]);U n=f.word();
 struct Stat {uint64_t keys=0,full0=0,full1=0,miss0=0,miss1=0;} s[27][3]{};
 for(U i=0;i<n;i++){
  U shape=f.word(),v=f.word(),a=f.word(),b=f.word();
  assert(shape<27&&a<=96&&b<=24*96);std::vector<U>x(a),y(b);f.read(x.data(),a);f.read(y.data(),b);
  for(U k=20;k<=22;k++){
   U m=tab.missing(x,k),z=tab.missing(y,k);assert(z<=m);
   auto &t=s[shape][k-20];t.keys++;t.full0+=!m;t.full1+=!z;t.miss0+=m;t.miss1+=z;
  }
 }
 for(U k=20;k<=22;k++){
  uint64_t a=0,b=0,c=0,d=0;
  for(U i=0;i<27;i++) {auto t=s[i][k-20];a+=t.full0;b+=t.full1;c+=t.miss0;d+=t.miss1;}
  std::cout<<"budget "<<k<<" complete "<<a<<" -> "<<b<<" missing shifts "<<c<<" -> "<<d<<"\n";
  for(U i=0;i<27;i++)if(s[i][k-20].keys){auto t=s[i][k-20];std::cout<<i<<" "<<t.full0<<"/"<<t.keys<<" -> "<<t.full1<<" "<<t.miss0<<" -> "<<t.miss1<<"\n";}
 }
}
