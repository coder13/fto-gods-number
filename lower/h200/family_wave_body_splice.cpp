// Positive-only short substitutions in verified full-state scrambles.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using E=std::array<U,12>;
template<class T>struct Hash{size_t operator()(const T& p)const{
 uint64_t h=1469598103934665603ULL;for(U x:p){h^=x;h*=1099511628211ULL;}return h;}};
void ck(bool b){if(!b)throw std::runtime_error("splice invariant");}
S mul(const S&a,const S&b){S c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
E edge(const S&p){E e;std::copy_n(p.begin()+24,12,e.begin());return e;}
int nib(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;throw std::runtime_error("hex");}
S state(std::string s){ck(s.size()==120);S p;for(int i=0;i<60;i++)p[i]=16*nib(s[2*i])+nib(s[2*i+1]);return p;}
std::string hex(const S&p){const char*h="0123456789abcdef";std::string s;
 for(U x:p){s+=h[x>>4];s+=h[x&15];}return s;}
std::string hexmove(int m){return std::string(1,"0123456789abcdef"[m]);}
S id,mv[16];std::array<S,12> frames;std::array<U,256> allow;
struct Alt{S p;std::array<U,6>w;int n;};
std::unordered_map<E,std::vector<Alt>,Hash<E>> alternatives;
std::unordered_set<E,Hash<E>> wanted;
void generate(S p,std::array<U,6>w,int n,int limit){
 if(wanted.count(edge(p)))alternatives[edge(p)].push_back({p,w,n});
 if(n==limit)return;
 for(int m=0;m<16;m++)if(!n||allow[16*w[n-1]+m]){
  w[n]=m;generate(mul(p,mv[m]),w,n+1,limit);
 }
}
struct Source{S x;std::vector<int> solution;};
struct Proof{std::string solution;int src,pos,width;};
int main(int argc,char**argv)try{
 ck(argc==5);int limit=std::stoi(argv[2]),sources=std::stoi(argv[3]);ck(limit>=1&&limit<=6);
 std::ifstream in(argv[1]);std::string s;
 for(int i=0;i<60;i++)id[i]=i;
 for(auto &m:mv){ck(bool(in>>s));m=state(s);}
 for(auto &f:frames){ck(bool(in>>s));f=state(s);}
 ck(bool(in>>s)&&s.size()==512);for(int i=0;i<256;i++)allow[i]=16*nib(s[2*i])+nib(s[2*i+1]);
 int count;ck(bool(in>>count)&&count>=sources&&sources>=0);
 std::vector<Source> rows;std::unordered_set<S,Hash<S>> known;
 for(int i=0;i<count;i++){
  std::string x,w;ck(bool(in>>x>>w));S p=state(x);std::vector<int> sol;
  if(w!="-")for(char c:w)sol.push_back(nib(c));
  ck(sol.size()<=23);
#ifdef SPLICE_MULTISOURCE
  known.insert(p);
#else
  ck(known.insert(p).second);
#endif
  S g=p;for(int m:sol)g=mul(g,mv[m]);
  ck(std::find(frames.begin(),frames.end(),g)!=frames.end());
  rows.push_back({p,sol});
 }
 std::array<U,6> empty{};
 for(int r=0;r<sources;r++){
  auto &sol=rows[r].solution;std::vector<int>w;
  for(auto it=sol.rbegin();it!=sol.rend();++it)w.push_back(*it^8);
  for(int j=0;j<int(w.size());j++){S p=id;
   for(int n=1;n<=limit&&j+n<=int(w.size());n++){
    p=mul(p,mv[w[j+n-1]]);wanted.insert(edge(p));}}
 }
 generate(id,empty,0,limit);
 std::unordered_map<S,Proof,Hash<S>> added;
 uint64_t windows=0,candidates=0,bodymatches=0,valid=0;
 for(int r=0;r<sources;r++){
  auto &src=rows[r];int n=src.solution.size();std::vector<int>w;
  for(auto it=src.solution.rbegin();it!=src.solution.rend();++it)w.push_back(*it^8);
  S goal=src.x;for(int m:src.solution)goal=mul(goal,mv[m]);
  std::vector<S> prefix(n+1),suffix(n+1);prefix[0]=goal;suffix[n]=id;
  for(int j=0;j<n;j++)prefix[j+1]=mul(prefix[j],mv[w[j]]);
  for(int j=n-1;j>=0;j--)suffix[j]=mul(mv[w[j]],suffix[j+1]);
  ck(prefix[n]==src.x);
  for(int j=0;j<n;j++){
   S old=id;
   for(int width=1;width<=limit&&j+width<=n;width++){
    old=mul(old,mv[w[j+width-1]]);S mid=prefix[j+width];
    auto it=alternatives.find(edge(old));windows++;
    if(it==alternatives.end())continue;
    for(auto &alt:it->second){
     if(n-width+alt.n>23)continue;candidates++;
     S y=mul(prefix[j],alt.p);
     if(!std::equal(y.begin()+24,y.end(),mid.begin()+24))continue;
     bodymatches++;
#ifndef SPLICE_ALTERNATES
     if(std::equal(y.begin(),y.begin()+24,mid.begin()))continue;
#endif
     S target=mul(y,suffix[j+width]);
     ck(std::equal(target.begin()+24,target.end(),src.x.begin()+24));
#ifdef SPLICE_ALTERNATES
     if(!known.count(target))continue;
#else
     if(known.count(target))continue;
#endif
     valid++;
     std::vector<int> nw(w.begin(),w.begin()+j);
     for(int i=0;i<alt.n;i++)nw.push_back(alt.w[i]);
     nw.insert(nw.end(),w.begin()+j+width,w.end());
     std::string sol;for(auto k=nw.rbegin();k!=nw.rend();++k)sol+=hexmove(*k^8);
     auto found=added.find(target);
     if(found==added.end()||std::make_pair(sol.size(),sol)<
        std::make_pair(found->second.solution.size(),found->second.solution))
      added[target]={sol,r,j,width};
    }
   }
  }
 }
 std::ofstream out(argv[4]);ck(bool(out));
 for(auto &[p,v]:added)out<<hex(p)<<" "<<(v.solution.empty()?"-":v.solution)
   <<" "<<v.src<<" "<<v.pos<<" "<<v.width<<"\n";
 ck(bool(out));std::cout<<"sources "<<sources<<" windows "<<windows<<" candidates "<<candidates
  <<" body_matches "<<bodymatches<<" novel_occurrences "<<valid<<" unique "<<added.size()<<"\n";
 return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
