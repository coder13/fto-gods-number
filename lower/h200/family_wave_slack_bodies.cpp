// Exact raw-state census of short extensions of a frozen witness bank.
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
using U=uint8_t;
using S=std::array<U,60>;
using B=std::array<U,36>;
using E=std::array<U,12>;
using C=std::array<U,24>;
template<class T>struct Hash{size_t operator()(const T& a)const{
 uint64_t h=1469598103934665603ULL;for(U x:a){h^=x;h*=1099511628211ULL;}return h;
}};
void ck(bool b){if(!b)throw std::runtime_error("slack census invariant");}
int nib(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;throw std::runtime_error("hex");}
S parse(const std::string&s){ck(s.size()==120);S p;for(int i=0;i<60;i++)p[i]=16*nib(s[2*i])+nib(s[2*i+1]);return p;}
std::string hex(const S&p){const char*h="0123456789abcdef";std::string s;for(U x:p){s+=h[x>>4];s+=h[x&15];}return s;}
S moves[16];
#ifdef SLACK_CANONICAL
S site[576],colour[576];
std::vector<C> corners;
struct Choice{std::vector<int> maps;int capacity;};
std::unordered_map<E,std::vector<int>,Hash<E>> edge_maps;
std::unordered_map<B,Choice,Hash<B>> body_maps;
std::map<std::vector<int>,int> capacity_cache;
std::unordered_map<B,int,Hash<B>> capacities;
std::unordered_set<B,Hash<B>> region,region_touched;
uint64_t region_total,region_new;
S transform(const S&x,int g){S y;for(int i=0;i<60;i++)y[i]=colour[g][x[site[g][i]]];return y;}
B body(const S&p);
S canonical(const S&x){
 B b=body(x);auto it=body_maps.find(b);
 if(it==body_maps.end()){
  E e;std::copy_n(x.begin()+24,12,e.begin());auto ei=edge_maps.find(e);
  if(ei==edge_maps.end()){
   E best;best.fill(255);std::vector<int> gs;
   for(int g=0;g<576;g++){
    E v;for(int j=0;j<12;j++)v[j]=colour[g][x[site[g][24+j]]];
    if(v<best){best=v;gs.clear();}if(v==best)gs.push_back(g);
   }
   ei=edge_maps.emplace(e,std::move(gs)).first;
  }
  B best;best.fill(255);std::vector<int> gs;
  for(int g:ei->second){
   B v;for(int j=0;j<36;j++)v[j]=colour[g][x[site[g][24+j]]];
   if(v<best){best=v;gs.clear();}if(v==best)gs.push_back(g);
  }
  ck(!gs.empty());int cap=11520;
  if(gs.size()>1){
   auto ci=capacity_cache.find(gs);
   if(ci==capacity_cache.end()){
    std::unordered_set<C,Hash<C>> images;
    for(auto &c:corners){
     C bestc;bestc.fill(255);
     for(int g:gs){C v;for(int j=0;j<24;j++)v[j]=colour[g][c[site[g][j]]];
      if(v<bestc)bestc=v;}
     images.insert(bestc);
    }
    cap=images.size();ci=capacity_cache.emplace(gs,cap).first;
   }
   cap=ci->second;
  }
  capacities[best]=cap;
  it=body_maps.emplace(b,Choice{std::move(gs),cap}).first;
 }
 S best;best.fill(255);C bc;bc.fill(255);
 for(int g:it->second.maps){
  S y=transform(x,g);C c;std::copy_n(y.begin(),24,c.begin());
  if(c<bc){bc=c;best=y;}
 }
 return best;
}
#else
S canonical(const S&x){return x;}
#endif
S step(const S&p,int m){S q;for(int i=0;i<60;i++)q[i]=p[moves[m][i]];return q;}
B body(const S&p){B b;std::copy_n(p.begin()+24,36,b.begin());return b;}
struct Source{S x;int length;};
std::unordered_set<S,Hash<S>> seen;
std::unordered_map<B,int,Hash<B>> bodies;
uint64_t attempts,novel;
int samples;
std::ofstream sample;
void visit(const S&x,int left,int index,std::string ext){
 if(left){for(int m=0;m<16;m++)visit(step(x,m),left-1,index,ext+"0123456789abcdef"[m]);return;}
 attempts++;
 S key=canonical(x);
 if(!seen.insert(key).second)return;
 novel++;bodies[body(key)]++;
#ifdef SLACK_CANONICAL
 if(region.count(body(key))){region_total++;region_new++;region_touched.insert(body(key));}
#endif
 if(samples++<128){sample<<hex(x)<<" "<<index<<" "<<ext;
#ifdef SLACK_CANONICAL
  sample<<" "<<hex(key);
#endif
  sample<<"\n";}
}
int main(int argc,char**argv)try{
 ck(argc==4);std::ifstream in(argv[1]);std::string s;for(auto&m:moves){ck(bool(in>>s));m=parse(s);}
#ifdef SLACK_CANONICAL
 for(int g=0;g<576;g++){ck(bool(in>>s));site[g]=parse(s);ck(bool(in>>s));colour[g]=parse(s);}
 int nc;ck(bool(in>>nc)&&nc==11520);
 for(int i=0;i<nc;i++){ck(bool(in>>s)&&s.size()==48);C c;for(int j=0;j<24;j++)c[j]=16*nib(s[2*j])+nib(s[2*j+1]);corners.push_back(c);}
 int nr;ck(bool(in>>nr)&&nr>=0);
 for(int i=0;i<nr;i++){ck(bool(in>>s)&&s.size()==72);B b;
  for(int j=0;j<36;j++)b[j]=16*nib(s[2*j])+nib(s[2*j+1]);region.insert(b);}
#endif
 int n;ck(bool(in>>n)&&n>0);std::vector<Source> sources;
 for(int i=0;i<n;i++){std::string x,w;ck(bool(in>>x>>w));S p=parse(x);int len=w=="-"?0:w.size();ck(len<=23);
  sources.push_back({p,len});S key=canonical(p);ck(seen.insert(key).second);bodies[body(key)]++;}
#ifdef SLACK_CANONICAL
 for(auto &it:bodies)if(region.count(it.first)){region_total+=it.second;region_touched.insert(it.first);}
#endif
 sample.open(argv[2]);ck(bool(sample));std::ofstream out(argv[3]);ck(bool(out));
 out<<"depth\tattempts\tnew_raw\ttotal_raw\tbodies\tmax_body\tcomplete_bodies";
#ifdef SLACK_CANONICAL
 out<<"\tregion_new\tregion_total\tregion_bodies";
#endif
 out<<"\n";
 for(int d=1;d<=5;d++){
  attempts=novel=0;samples=0;
#ifdef SLACK_CANONICAL
  region_new=0;
#endif
  for(int i=0;i<n;i++)if(sources[i].length+d<=23)visit(sources[i].x,d,i,"");
  int mx=0,full=0;for(auto &it:bodies){mx=std::max(mx,it.second);
#ifdef SLACK_CANONICAL
   full+=it.second==capacities.at(it.first);
#else
   full+=it.second==11520;
#endif
  }
  out<<d<<"\t"<<attempts<<"\t"<<novel<<"\t"<<seen.size()<<"\t"<<bodies.size()<<"\t"<<mx<<"\t"<<full;
#ifdef SLACK_CANONICAL
  out<<"\t"<<region_new<<"\t"<<region_total<<"\t"<<region_touched.size();
#endif
  out<<"\n";
 }
 ck(bool(out)&&bool(sample));return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
