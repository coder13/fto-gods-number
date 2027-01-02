#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Hash{size_t operator()(const P& p)const{uint64_t h=1469598103934665603ull;for(auto c:p)h=(h^c)*1099511628211ull;return h;}};
P read(string s){assert(s.size()==120);P p;for(int i=0;i<60;i++)p[i]=stoi(s.substr(2*i,2),0,16);return p;}
P act(P x,const P& p){P y;for(int i=0;i<60;i++)y[i]=x[p[i]];return y;}
P inv(P p){P q;for(int i=0;i<60;i++)q[p[i]]=i;return q;}
string centers(P x){return string((char*)x.data()+36,24);}
using Hist=array<uint32_t,12>;
struct Group{vector<P> p,undo;vector<uint8_t>d;};
int main(){
 ifstream in("model.txt");vector<P> m;string s;
 while(in>>s)m.push_back(read(s));assert(m.size()==28);
 P id;iota(id.begin(),id.end(),0);
 for(int i=0;i<16;i++){P p=m[i];sort(p.begin(),p.end());assert(p==id&&act(m[i],m[i^8])==id);}
 vector<Group> groups;
 for(string side:{"012589ad","3467bcef"}){
  Group g;g.p.push_back(id);g.d.push_back(0);
  unordered_map<P,int,Hash> seen;seen.reserve(933120);seen[id]=0;
  for(size_t i=0;i<g.p.size();i++){
   P p=g.p[i];int d=g.d[i];
   for(char c:side){
    P q=act(p,m[string("0123456789abcdef").find(c)]);
    if(seen.emplace(q,g.p.size()).second){g.p.push_back(q);g.d.push_back(d+1);}
   }
  }
  assert(g.p.size()==933120&&*max_element(g.d.begin(),g.d.end())==11);
  for(auto& p:g.p)g.undo.push_back(inv(p));
  groups.push_back(std::move(g));
 }
 vector<pair<string,P>> targets={{"solved",m[16]}};
 // Fixed held-out targets. The seed and lengths are part of the test.
 mt19937 rng(20270101);
 for(int n:{6,12,18,23}){
  P x=m[16];string w;
  for(int j=0;j<n;j++){int k=rng()%16;x=act(x,m[k]);w+="0123456789abcdef"[k];}
  targets.push_back({w,x});
 }
 for(int side=0;side<2;side++){
  auto& first=groups[side];auto& second=groups[1-side];
  unordered_map<string,Hist> heads;
  for(int frame=16;frame<28;frame++){
   for(size_t i=0;i<first.p.size();i++){
    auto& h=heads[centers(act(m[frame],first.p[i]))];
    h[first.d[i]]++;
   }
  }
  cerr<<"side "<<side<<" distinct center rows "<<heads.size()<<endl;
  vector<pair<string,P>> middle={{"",id}};
  for(int j=0;j<16;j++)middle.push_back({string(1,"0123456789abcdef"[j]),inv(m[j])});
  for(int j=0;j<16;j++)for(int k=0;k<16;k++){
   string w;w+="0123456789abcdef"[j];w+="0123456789abcdef"[k];
   middle.push_back({w,inv(act(m[j],m[k]))});
  }
  for(size_t t=0;t<targets.size();t++){
   auto [word,target]=targets[t];
   // Test all targets through one middle move, and the first held-out target through two.
   int maxmid=t==1?2:1;
   array<uint64_t,3> totals{};
   for(auto& [w,back]:middle){
    if(w.size()>maxmid)continue;
    P y=target;
    for(size_t j=0;j<second.p.size();j++){
     // Only the 24 center values are needed for this lookup.
     string key(24,' ');
     const P& q=second.undo[j];
     for(int k=36;k<60;k++)key[k-36]=y[q[back[k]]];
     auto it=heads.find(key);if(it==heads.end())continue;
     int limit=23-int(w.size())-second.d[j];
     for(int c=0;c<=11&&c<=limit;c++)totals[w.size()]+=it->second[c];
    }
   }
   for(int n=0;n<=maxmid;n++)cout<<side<<" "<<word<<" middle "<<n<<" tuples "<<totals[n]<<endl;
  }
 }
}
