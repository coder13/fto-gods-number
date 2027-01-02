// Recover selected centre-only witnesses for requested colour keys.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;using P=array<int,12>;
P unit;
P decode(uint64_t n){P p;for(int i=0;i<12;i++)p[i]=(n>>(4*i))&15;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P&a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t color(uint64_t c,const P&p){uint64_t z=0;for(int i=0;i<12;i++)z|=((c>>(2*p[i]))&3)<<(2*i);return z;}
struct G{P a,b;uint32_t word;int len;};
struct W{uint32_t g=0,u=0,v=0;uint8_t gl=0,du=0,dv=0,cost=255;};
int main(int argc,char**argv)try{
 if(argc!=4)return 2;
 for(int i=0;i<12;i++)unit[i]=i;
 uint64_t ca,cb;cin>>ca>>cb;array<G,16> moves;
 for(int m=0;m<16;m++)for(auto p:{&moves[m].a,&moves[m].b})for(int&x:*p)cin>>x;
 if(!cin)return 3;
 vector<G> gs{{unit,unit,0,0}};
 for(int m=0;m<16;m++)gs.push_back({moves[m].a,moves[m].b,uint32_t(m),1});
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)if(a%8!=b%8)
  gs.push_back({mul(moves[a].a,moves[b].a),mul(moves[a].b,moves[b].b),uint32_t(a|(b<<4)),2});
 ifstream req(argv[3],ios::binary),f(argv[1],ios::binary);ofstream out(argv[2],ios::binary);
 unordered_map<uint64_t,W> wanted;uint64_t key;while(req.read((char*)&key,8))wanted.emplace(key,W{});
 uint64_t a,b;uint32_t u,v;uint8_t du,dv;
 while(f.read((char*)&a,8)){
  f.read((char*)&b,8);f.read((char*)&u,4);f.read((char*)&v,4);
  f.read((char*)&du,1);f.read((char*)&dv,1);if(!f)return 4;
  P pa=decode(a),pb=decode(b);
  for(auto& g:gs){
   P x=mul(mul(g.a,pa),inv(g.a)),y=mul(mul(g.b,pb),inv(g.b));
   uint64_t k=color(ca,x)|(color(cb,y)<<24);auto it=wanted.find(k);
   int cost=du+dv+2*g.len;
   if(it!=wanted.end()&&cost<it->second.cost)it->second={g.word,u,v,uint8_t(g.len),du,dv,uint8_t(cost)};
  }
 }
 for(auto [k,w]:wanted){
  // Identity is also a possible centre correction.
  if(k==(ca|(cb<<24)))w={0,0,0,0,0,0,0};
  if(w.cost==255)throw runtime_error("missing centre witness");
  out.write((char*)&k,8);out.write((char*)&w.g,4);out.write((char*)&w.u,4);out.write((char*)&w.v,4);
  out.write((char*)&w.gl,1);out.write((char*)&w.du,1);out.write((char*)&w.dv,1);out.write((char*)&w.cost,1);
 }
 return out?0:5;
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
