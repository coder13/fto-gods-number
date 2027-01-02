#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Hash {size_t operator()(const P& p) const {uint64_t h=1469598103934665603ull;for(auto x:p)h=(h^x)*1099511628211ull;return h;}};
P read(string s){assert(s.size()==120);P p;for(int i=0;i<60;i++)p[i]=stoi(s.substr(2*i,2),0,16);return p;}
P act(const P& x,const P& m){P y;for(int j=0;j<60;j++)y[j]=x[m[j]];return y;}
#include <numeric>
#include <map>
#include <set>
int main(int argc,char**argv){
 vector<P> m;string s;ifstream f("../model.txt");
 while(f>>s)m.push_back(read(s));assert(m.size()==28);
 P id;iota(id.begin(),id.end(),0);
 string hex="0123456789abcdef",B="3467bcef";
 auto play=[&](P x,string w){for(char c:w){int j=hex.find(c);assert(0<=j&&j<16);x=act(x,m[j]);}return x;};

 // Project each move to disjoint sets of sites and tabulate the two actions.
 auto part=[&](P p,int side){
  for(int i=0;i<60;i++){
   auto block=[](int j){return (j>=24&&j<36)||(j>=45&&j<51)||j>=54;};
   assert(block(i)==block(p[i]));
   if(block(i)!=side)p[i]=i;
  }
  return p;
 };
 vector<P> group[2];unordered_map<P,int,Hash> ix[2];
 vector<array<int,8>> next[2];
 for(int side=0;side<2;side++){
  auto& a=group[side];auto& idx=ix[side];a.push_back(id);idx[id]=0;
  for(int i=0;i<a.size();i++){
   array<int,8> row;
   for(int j=0;j<8;j++){
    P z=act(a[i],part(m[hex.find(B[j])],side));
    auto [it,fresh]=idx.emplace(z,a.size());if(fresh)a.push_back(z);
    row[j]=it->second;
   }
   next[side].push_back(row);
  }
 }
 constexpr int K=11520,T=81,N=K*T;
 auto& C=group[0];auto& E=group[1];assert(C.size()==K&&E.size()==T);
 vector<int> q={0};q.reserve(N);vector<unsigned char> dist(N,255);dist[0]=0;int mx=0;
 for(int i=0;i<q.size();i++){
  int p=q[i],c=p%K,t=p/K;mx=max(mx,int(dist[p]));
  for(int j=0;j<8;j++){
   int z=next[0][c][j]+K*next[1][t][j];if(dist[z]!=255)continue;
   dist[z]=dist[p]+1;q.push_back(z);
  }
 }
 assert(q.size()==N&&mx==11);

 auto inv=[](P p){P v;for(int i=0;i<60;i++)v[p[i]]=i;return v;};
 map<array<uint8_t,12>,P> edgeImages;unordered_map<string,P> undo;
 for(auto& z:E){array<uint8_t,12> e;copy_n(z.begin()+24,12,e.begin());edgeImages.emplace(e,z);}
 for(auto& z:C){auto x=act(m[16],z);assert(undo.emplace(string((char*)x.data(),24),inv(z)).second);}
 assert(undo.size()==K&&edgeImages.size()==T);
 auto norm=[&](const P& x){
  auto a=edgeImages.begin();
  auto less=[&](const P& p,const P& r){
   for(int i=24;i<36;i++)if(x[p[i]]!=x[r[i]])return x[p[i]]<x[r[i]];
   return false;
  };
  for(auto b=edgeImages.begin();b!=edgeImages.end();++b)if(less(b->second,a->second))a=b;
  auto y=act(x,a->second);auto b=undo.at(string((char*)y.data(),24));
  return act(a->second,b);
 };
 auto distance=[&](const P& p){return int(dist[ix[0].at(part(p,0))+K*ix[1].at(part(p,1))]);};
 auto word=[&](P p){
  string w;
  while(distance(p)>0){
   int d=distance(p);bool found=false;
   for(char ch:B){
    auto z=act(p,m[hex.find(ch)^8]);
    if(distance(z)==d-1){w=ch+w;p=z;found=true;break;}
   }
   assert(found);
  }
  return w;
 };
 vector<pair<int,string>> heads;
 ifstream hf("pilot-heads.tsv");int cut,key,frame;string h;
 while(hf>>cut>>key>>frame>>h){assert(cut==12&&key==1002330&&frame<12);heads.push_back({frame,h});}
 assert(heads.size()==13&&heads[0].second.size()==13);
 auto [r,u]=heads[0];P root=play(m[16+r],u),nr=norm(root);
 vector<pair<P,P>> alternatives;
 for(auto [i,h]:heads){
  P y=play(m[16+i],h),d=act(nr,inv(norm(y)));
  assert(act(root,d)==y);alternatives.push_back({y,inv(d)});
 }
 ifstream sf("shell.tsv");ofstream out("pilot-repairs.tsv");
 string tag,x,unused;int hits=0;
 while(sf>>tag>>x>>unused){
  if(tag!="12918435")continue;
  P px=play(id,x),target=act(root,px);
  int best=-1;string tail;
  for(int j=0;j<heads.size();j++){
   P q=act(alternatives[j].second,px);int n=distance(q);
   if(heads[j].second.size()+n<=23&&(best<0||n<tail.size())){
    best=j;tail=word(q);
   }
  }
  assert(best>=0&&act(alternatives[best].first,play(id,tail))==target);
  out<<x<<" "<<heads[best].first<<" "<<heads[best].second<<" "<<(tail.empty()?"-":tail)<<endl;
  hits++;
 }
 assert(hits==32);
 cout<<"verified 32 repairs for cut 12 key 1002330; factor sizes "<<K<<" x "<<T<<", max distance "<<mx<<"\n";
}
