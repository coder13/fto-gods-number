// One-body 6+6 join. Exact 120-bit physical body keys, bounded flat index.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <cstdlib>
using namespace std;
using U=unsigned __int128;
struct Key {uint64_t lo,hi;};
struct Row {uint64_t lo,hi;uint32_t word;};
static_assert(sizeof(Row)==24);
constexpr uint32_t SLOTS=1u<<24, MAXROWS=6300000, MAXMATCH=100000;
vector<Row> rows;
vector<uint32_t> slots;
Key lut[16][15][256];
int pull[16][36],allow_[16][16],depth;
uint64_t found=0,nodes=0;
uint64_t mix(uint64_t x) {
 x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;
 x*=0x94d049bb133111ebULL;return x^(x>>31);
}
uint32_t slot(Key k) {return mix(k.lo ^ ((k.hi<<31)|(k.hi>>33)))&(SLOTS-1);}
Key advance_(Key k,int m) {
 Key q{0,0};
 for(int j=0;j<8;j++){auto a=lut[m][j][(k.lo>>(8*j))&255];q.lo|=a.lo;q.hi|=a.hi;}
 for(int j=0;j<7;j++){auto a=lut[m][j+8][(k.hi>>(8*j))&255];q.lo|=a.lo;q.hi|=a.hi;}
 return q;
}
int offset(int j){return j<12?4*j:48+3*(j-12);}
int width(int j){return j<12?4:3;}
Key read_key(){
 U x=0;int v;
 for(int j=0;j<36;j++){
  cin>>v;v-=j<12?24:36;
  if(v<0||v>(j<12?11:7))exit(3);
  x|=U(v)<<offset(j);
 }
 return Key{uint64_t(x),uint64_t(x>>64)};
}
void insert(Key k,uint32_t w){
 if(rows.size()>=MAXROWS)exit(5);
 uint32_t s=slot(k);while(slots[s])s=(s+1)&(SLOTS-1);
 rows.push_back(Row{k.lo,k.hi,w});slots[s]=rows.size();
}
void build(Key k,int last,int d,uint32_t w){
 insert(k,w|(uint32_t(d)<<24));
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  build(advance_(k,m),m,d+1,w|(uint32_t(m)<<(4*d)));
}
void query(Key k,int f,int last,int d,uint32_t w){
 ++nodes;
 uint32_t s=slot(k);
 while(slots[s]){
  auto a=rows[slots[s]-1];
  if(a.lo==k.lo&&a.hi==k.hi){
   if(++found>MAXMATCH)exit(6);
   cout<<f<<" "<<(a.word>>24)<<" "<<(a.word&0xffffff)<<" "<<d<<" "<<w<<"\n";
  }
  s=(s+1)&(SLOTS-1);
 }
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  query(advance_(k,m),f,m,d+1,w|(uint32_t(m)<<(4*d)));
}
int main(){
 cin>>depth;if(depth<0||depth>6)return 1;
 for(auto& row:pull)for(auto& x:row){cin>>x;if(x<0||x>=36)return 2;}
 for(auto& row:allow_)for(auto& x:row)cin>>x;
 Key target=read_key();array<Key,12> goals;for(auto& g:goals)g=read_key();
 Key control=read_key();
 if(!cin)return 4;
 for(int m=0;m<16;m++){
  array<int,36> seen{};
  for(int j=0;j<36;j++)if(seen[pull[m][j]]++ || width(j)!=width(pull[m][j]))return 7;
  for(int b=0;b<15;b++)for(int v=0;v<256;v++){
   U out=0;
   for(int j=0;j<36;j++)for(int k=0;k<width(j);k++){
    int src=offset(pull[m][j])+k;
    if(src/8==b && (v>>(src%8)&1))out|=U(1)<<(offset(j)+k);
   }
   lut[m][b][v]=Key{uint64_t(out),uint64_t(out>>64)};
  }
 }
 // Check the packed transition against literal site pulls on every
 // individual input bit, including the byte and 64-bit boundaries.
 auto encode=[](const array<int,36>& v) {
  U k=0;for(int j=0;j<36;j++)k|=U(v[j])<<offset(j);
  return Key{uint64_t(k),uint64_t(k>>64)};
 };
 for(int j=0;j<36;j++)for(int bit=0;bit<width(j);bit++){
  array<int,36> a{};a[j]=1<<bit;
  for(int m=0;m<16;m++){
   array<int,36> b{};for(int i=0;i<36;i++)b[i]=a[pull[m][i]];
   auto x=advance_(encode(a),m),y=encode(b);
   if(x.lo!=y.lo||x.hi!=y.hi)return 8;
  }
 }
 slots.resize(SLOTS);rows.reserve(MAXROWS);
 build(target,16,0,0);
 for(int f=0;f<12;f++)query(goals[f],f,16,0,0);
 query(control,12,16,0,0);
 cerr<<"rows "<<rows.size()<<" right_nodes "<<nodes<<" matches "<<found<<"\n";
}
