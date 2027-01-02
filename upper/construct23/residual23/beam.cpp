// Bounded target-side search for U<=13 followed by H x H.
// The centre-pair distance tables rank the beam. Only full-site witnesses
// with all move costs charged are accepted.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using B=uint8_t;using P=array<B,60>;using C=array<B,24>;
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P b;for(int i=0;i<60;i++)b[a[i]]=i;return b;}
C corner(const P&a){C c;copy_n(a.begin(),24,c.begin());return c;}
struct Hash {
 template<size_t N> size_t operator()(const array<B,N>& x)const{
  uint64_t h=0x9e3779b97f4a7c15ULL;
  for(size_t i=0;i<N;i+=8){uint64_t v=0;memcpy(&v,x.data()+i,min(size_t(8),N-i));
   h=(h^v)*0xd6e8feb86659fd93ULL;h^=h>>29;}
  return h;
 }
};
P id,sol,m[16];
struct Node{P p;int parent;B move,depth;};
vector<Node> h;
unordered_map<P,int,Hash> hi;
unordered_map<C,vector<int>,Hash> corners;
struct Canon{P s;int h;};
Canon canon(const P&s){
 auto it=corners.find(corner(s));assert(it!=corners.end());
 P best;int j=-1;
 for(int i:it->second){P t=mul(s,inv(h[i].p));if(j<0||t<best){best=t;j=i;}}
 return {best,j};
}
vector<int> word(int i){
 vector<int> w;while(i){w.push_back(h[i].move);i=h[i].parent;}
 reverse(w.begin(),w.end());return w;
}
vector<int> reverseWord(int i){
 auto w=word(i);reverse(w.begin(),w.end());for(int& x:w)x^=8;return w;
}
void buildH(const vector<int>& gen){
 h.push_back({id,0,0,0});hi.emplace(id,0);hi.reserve(1000000);h.reserve(933120);
 for(size_t i=0;i<h.size();i++){
  P p=h[i].p;int d=h[i].depth;
  for(int g:gen){P q=mul(p,m[g]);int j=h.size();
   if(hi.emplace(q,j).second){assert(j<933120);h.push_back({q,(int)i,(B)g,(B)(d+1)});}
  }
 }
 assert(h.size()==933120);
 for(int i=0;i<(int)h.size();i++)corners[corner(mul(sol,h[i].p))].push_back(i);
 assert(corners.size()==11520);
 for(auto& [c,v]:corners)assert(v.size()==81);
}
struct Tail {int rep,x,h2;};
struct Side {
 unordered_map<P,vector<Tail>,Hash> tails;
 vector<P> seeds;
 vector<int> gen,other;
 array<vector<int>,16> ks;
 int side;
 void build(int which){
  side=which;
  gen=which?vector<int>{3,4,6,7,11,12,14,15}:vector<int>{0,1,2,5,8,9,10,13};
  other=which?vector<int>{0,1,2,5,8,9,10,13}:vector<int>{3,4,6,7,11,12,14,15};
 }
 void tailsBuild(){
  for(int x:other){
   vector<int> k;
   P xi=inv(m[x]);
   for(int i=0;i<(int)h.size();i++)
    if(hi.count(mul(mul(xi,h[i].p),m[x])))k.push_back(i);
   assert(k.size()==108);ks[x]=k;
   vector<bool> seen(h.size());
   for(int i=0;i<(int)h.size();i++)if(!seen[i]){
    for(int j:k)seen[hi.at(mul(h[i].p,h[j].p))]=true;
    P s=mul(mul(sol,h[i].p),m[x]);
    auto c=canon(s);
    tails[c.s].push_back({i,x,c.h});
    seeds.push_back(s);
   }
  }
  assert(seeds.size()==69120);
 }
 // Check the exact coloured full state. On a match enumerate all 108
 // decompositions of H x H for the matching directed interruption.
 bool solve(const P&s,int budget,vector<int>& result)const{
  auto c=canon(s);auto it=tails.find(c.s);if(it==tails.end())return false;
  int best=budget+1,bi=-1,bx=-1,bj=-1;
  int d0=h[c.h].depth;
  for(auto v:it->second){
   P xi=inv(m[v.x]);
   for(int k:ks[v.x]){
    int i=hi.at(mul(h[v.rep].p,h[k].p));
    int kp=hi.at(mul(mul(xi,h[k].p),m[v.x]));
    int j=hi.at(mul(h[v.h2].p,h[kp].p));
    int d=d0+h[i].depth+1+h[j].depth;
    if(d<best){best=d;bi=i;bx=v.x;bj=j;}
   }
  }
  if(bi<0||best>budget)return false;
  result=reverseWord(c.h);
  auto v=word(bj);result.insert(result.end(),v.begin(),v.end());
  result.push_back(bx^8);
  v=reverseWord(bi);result.insert(result.end(),v.begin(),v.end());
  assert((int)result.size()==best);
  P t=s;for(int x:result)t=mul(t,m[x]);assert(t==sol);
  return true;
 }
};
// Dense index of six occupied centre sites among 24.
struct Projections {
 vector<int> rank;
 vector<uint32_t> masks;
 vector<array<int,16>> next;
 array<vector<B>,28> dist;
 array<pair<int,int>,28> pairs;
 void setup(const Side& side){
  rank.assign(1<<24,-1);
  for(uint32_t v=0;v<(1u<<24);v++)if(__builtin_popcount(v)==6){
   rank[v]=masks.size();masks.push_back(v);
  }
  assert(masks.size()==134596);
  next.resize(masks.size());
  for(int i=0;i<(int)masks.size();i++)for(int g=0;g<16;g++){
   uint32_t v=0;
   for(int j=0;j<24;j++)if(masks[i]>> (m[g][36+j]-36)&1)v|=1u<<j;
   assert(rank[v]>=0);next[i][g]=rank[v];
  }
  int pi=0;
  for(int a=0;a<8;a++)for(int b=a+1;b<8;b++){
   pairs[pi]={a,b};
   vector<B> d(masks.size(),255);vector<int> q;
   for(const P&s:side.seeds){
    uint32_t v=0;
    for(int j=0;j<24;j++)if(s[36+j]==36+a||s[36+j]==36+b)v|=1u<<j;
    int r=rank[v];assert(r>=0);
    if(d[r]==255){d[r]=0;q.push_back(r);}
   }
   for(size_t i=0;i<q.size();i++)for(int g:side.gen){
    int v=next[q[i]][g];if(d[v]==255){d[v]=0;q.push_back(v);}
   }
   for(size_t i=0;i<q.size();i++)for(int g=0;g<16;g++){
    int v=next[q[i]][g];if(d[v]==255){d[v]=d[q[i]]+1;q.push_back(v);}
   }
   assert(q.size()<=masks.size());dist[pi++]=std::move(d);
  }
 }
 int score(const P&s)const{
  uint32_t col[8]={};
  for(int j=0;j<24;j++){int c=s[36+j]-36;assert(c>=0&&c<8);col[c]|=1u<<j;}
  int sum=0,mx=0;
  for(int i=0;i<28;i++){
   int r=rank[col[pairs[i].first]|col[pairs[i].second]];assert(r>=0);
   int d=dist[i][r];sum+=d;mx=max(mx,d);
  }
  return sum+4*mx;
 }
};
struct BeamNode{P s;array<B,13> path;int score,last;uint64_t tie;};
uint64_t stateTie(const P&s){return Hash{}(s);}
bool solveTarget(const P& start,const Side& side,const Projections& proj,int width,
                 vector<int>& answer,uint64_t& expanded,uint64_t& exact){
 vector<BeamNode> beam{{start,{},proj.score(start),-1,stateTie(start)}};
 for(int depth=0;depth<=13;depth++){
  for(auto& n:beam){
   // The heuristic can be nonzero even for an affordable tail only if
   // projection construction is wrong. Zero means exact checking is useful.
   if(n.score==0){
    ++exact;vector<int> tail;
    if(side.solve(n.s,23-depth,tail)){
     answer.assign(n.path.begin(),n.path.begin()+depth);
     answer.insert(answer.end(),tail.begin(),tail.end());return true;
    }
   }
  }
  if(depth==13)break;
  vector<BeamNode> next;next.reserve(width*16);
  unordered_map<P,int,Hash> seen;seen.reserve(width*16);
  for(auto& n:beam)for(int g=0;g<16;g++){
   if(g%8==n.last)continue;
   P t=mul(n.s,m[g]);++expanded;
   if(!seen.emplace(t,1).second)continue;
   BeamNode v{t,n.path,proj.score(t),g%8,stateTie(t)};v.path[depth]=g;next.push_back(v);
  }
  auto less=[](const BeamNode&a,const BeamNode&b){
   if(a.score!=b.score)return a.score<b.score;
   return a.tie<b.tie;
  };
  if((int)next.size()>width){nth_element(next.begin(),next.begin()+width,next.end(),less);next.resize(width);}
  beam=std::move(next);
 }
 return false;
}
P parse(const string&s){
 if(s.size()!=120)throw runtime_error("hex");
 P p;for(int i=0;i<60;i++)p[i]=stoi(s.substr(2*i,2),nullptr,16);return p;
}
int main(int argc,char**argv){
 if(argc!=6)throw runtime_error("model targets output side width");
 int which=stoi(argv[4]),width=stoi(argv[5]);assert(which>=0&&which<=1&&width>0&&width<=1024);
 ifstream f(argv[1],ios::binary);f.read((char*)sol.data(),60);
 for(auto& g:m)f.read((char*)g.data(),60);assert(f);
 iota(id.begin(),id.end(),0);
 Side side;side.build(which);
 auto t=chrono::steady_clock::now();
 buildH(side.gen);side.tailsBuild();Projections proj;proj.setup(side);
 cerr<<"setup seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()
     <<" tail keys "<<side.tails.size()<<"\n";
 ifstream targets(argv[2]);ofstream out(argv[3]);string key,raw;
 while(targets>>key>>raw){
  P s=parse(raw);vector<int> w;uint64_t expanded=0,exact=0;
  auto start=chrono::steady_clock::now();
  bool ok=solveTarget(s,side,proj,width,w,expanded,exact);
  if(ok){
   P y=s;for(int g:w)y=mul(y,m[g]);assert(y==sol&&w.size()<=23);
   out<<key<<'\t';for(int g:w)out<<"0123456789abcdef"[g];out<<'\n';out.flush();
  }
  cerr<<key<<" "<<ok<<" "<<expanded<<" "<<exact<<" "
      <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
 }
}
