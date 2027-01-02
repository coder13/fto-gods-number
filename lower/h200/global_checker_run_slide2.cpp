// Emit (price, right-short-suffix mask, commuting-short-action mask) profiles.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Factor {
 vector<P> core=vector<P>(11520), trit=vector<P>(81);
 vector<array<uint16_t,8>> ca=vector<array<uint16_t,8>>(11520);
 vector<array<uint8_t,8>> ta=vector<array<uint8_t,8>>(81);
 vector<uint8_t> d=vector<uint8_t>(933120);
 void read(){
  for(auto &p:core)cin.read((char*)p.data(),60);
  for(auto &p:trit)cin.read((char*)p.data(),60);
  for(auto &r:ca)cin.read((char*)r.data(),16);
  for(auto &r:ta)cin.read((char*)r.data(),8);
  cin.read((char*)d.data(),d.size());
 }
 int next(int x,int j) const {return 81*ca[x/81][j]+ta[x%81][j];}
 P perm(int x) const {
  P p;for(int i=0;i<60;i++)p[i]=core[x/81][trit[x%81][i]];return p;
 }
};
struct Short { int len; array<int,2> inverse; P p; };
int main(){
 Factor f[2]; f[0].read();f[1].read();
 vector<Short> sh[2];
 for(int s=0;s<2;s++){
  int n;cin>>n;if(n>63)return 2;
  for(int k=0;k<n;k++){
   int x,l,j=-1,h=-1;cin>>x>>l>>j>>h;
   sh[s].push_back({l,{j,h},f[s].perm(x)});
  }
 }
 if(!cin)return 3;
 for(int s=0;s<2;s++){
  for(int x=1;x<933120;x++){
   int d=f[s].d[x]; uint64_t right=0,comm=0;
   for(int j=0;j<(int)sh[s].size();j++){
    const auto &h=sh[s][j];if(h.len>d)continue;
    int y=x;for(int k=0;k<h.len;k++)y=f[s].next(y,h.inverse[k]);
    if(f[s].d[y]==d-h.len)right|=uint64_t(1)<<j;
   }
   P p=f[s].perm(x);
   for(int j=0;j<(int)sh[1-s].size();j++){
    const P &q=sh[1-s][j].p;bool ok=true;
    for(int i=0;i<60;i++)if(p[q[i]]!=q[p[i]]){ok=false;break;}
    if(ok)comm|=uint64_t(1)<<j;
   }
   uint8_t dd=d;cout.write((char*)&dd,1);
   cout.write((char*)&right,8);cout.write((char*)&comm,8);
  }
 }
}
