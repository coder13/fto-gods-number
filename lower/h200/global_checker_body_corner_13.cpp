// One-body 6+1+6 join with a Bloom prefilter and exact 120-bit confirmation.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <cstdlib>
#include <unordered_map>
#include <algorithm>
using namespace std;
using U=unsigned __int128;
struct Key {uint64_t lo,hi;};
struct Row {uint64_t lo,hi;uint32_t word;};
static_assert(sizeof(Row)==24);
constexpr uint32_t BLOOM_BITS=1u<<30, MAXCAND=2000000, MAXMATCH=100000;

Key lut[16][15][256];
int pull[16][36],allow_[16][16],depth;
uint64_t found=0,nodes=0;
uint64_t mix(uint64_t x) {
 x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;
 x*=0x94d049bb133111ebULL;return x^(x>>31);
}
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
// Bloom membership is only a prefilter. Every reported match is verified
// against an exact 120-bit key in a second goal traversal.
struct Eq {bool operator()(Key a,Key b)const{return a.lo==b.lo&&a.hi==b.hi;}};
struct Hash {size_t operator()(Key a)const{return mix(a.lo ^ ((a.hi<<31)|(a.hi>>33)));}};
vector<uint64_t> bloom(BLOOM_BITS/64);
void bits(Key k,bool add,bool& ok) {
 uint64_t h=Hash{}(k), d=mix(h^0x9e3779b97f4a7c15ULL)|1;
 for(int i=0;i<5;i++,h+=d) {
  uint32_t b=h&(BLOOM_BITS-1);
  if(add)bloom[b>>6]|=1ULL<<(b&63);
  else if(!(bloom[b>>6]>>(b&63)&1)){ok=false;return;}
 }
}
struct Candidate {uint32_t word;uint8_t mid,owner;};
unordered_map<Key,vector<Candidate>,Hash,Eq> candidates;
uint64_t nc=0, right_nodes=0, left_nodes=0;
void right(Key k,int f,int last,int d,uint32_t w,bool add) {
 ++right_nodes;
 if(add){bool ok=true;bits(k,true,ok);}
 else {
  auto it=candidates.find(k);
  if(it!=candidates.end())for(auto a:it->second) {
   if(++found>MAXMATCH)exit(6);
   cout<<int(a.owner)<<" "<<f<<" "<<(a.word>>24)<<" "<<(a.word&0xffffff)
       <<" "<<int(a.mid)<<" "<<d<<" "<<w<<"\n";
  }
 }
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  right(advance_(k,m),f,m,d+1,w|(uint32_t(m)<<(4*d)),add);
}
void probe(Key k,int owner,uint32_t w,int mid) {
 bool ok=true;bits(k,false,ok);
 if(!ok)return;
 if(++nc>MAXCAND)exit(5);
 candidates[k].push_back(Candidate{w,uint8_t(mid),uint8_t(owner)});
}
void left(Key k,int owner,int last,int d,uint32_t w) {
 ++left_nodes;
 uint32_t word=w|(uint32_t(d)<<24);
 probe(k,owner,word,16);
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  probe(advance_(k,m),owner,word,m);
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  left(advance_(k,m),owner,m,d+1,w|(uint32_t(m)<<(4*d)));
}
int main(){
 cin>>depth;if(depth<0 || depth>6)return 1;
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
 for(int f=0;f<12;f++)right(goals[f],f,16,0,0,true);
 left(target,0,16,0,0);
 left(control,1,16,0,0);
 for(int f=0;f<12;f++)right(goals[f],f,16,0,0,false);
 cerr<<"right_nodes "<<right_nodes<<" left_nodes "<<left_nodes<<" candidates "<<nc
     <<" exact_matches "<<found<<"\n";
}
