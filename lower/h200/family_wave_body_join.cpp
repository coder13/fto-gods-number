// Two-sided, four-turn bridge between verified full-state prefix/suffix cuts.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint8_t;using S=std::array<U,60>;using B=std::array<U,36>;using C=std::array<U,24>;
template<class T>struct Hash{size_t operator()(const T&a)const{
 uint64_t h=1469598103934665603ULL;for(U x:a){h^=x;h*=1099511628211ULL;}return h;
}};
void ck(bool b){if(!b)throw std::runtime_error("join4 invariant");}
int nib(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;throw std::runtime_error("hex");}
S parse(std::string s){ck(s.size()==120);S p;for(int i=0;i<60;i++)p[i]=16*nib(s[2*i])+nib(s[2*i+1]);return p;}
std::string hex(const C&c){const char*h="0123456789abcdef";std::string s;for(U x:c){s+=h[x>>4];s+=h[x&15];}return s;}
B body(const S&s){B b;std::copy_n(s.begin()+24,36,b.begin());return b;}
C corner(const S&s){C c;std::copy_n(s.begin(),24,c.begin());return c;}
S mul(const S&a,const S&b){S c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
S mv[16],id;
struct Root{S x,goal;std::vector<int> f;};
struct Prefix{S x;int root,cut;};
struct Entry{B b;uint32_t prefix;uint16_t moves;};
struct Proof{int length,root,cut,left,right,suffix,split;};
bool better(const Proof&a,const Proof&b){
 return std::tie(a.length,a.root,a.cut,a.left,a.right,a.suffix,a.split)<
        std::tie(b.length,b.root,b.cut,b.left,b.right,b.suffix,b.split);
}
int main(int argc,char**argv)try{
 ck(argc==6);int rd=std::stoi(argv[4]);ck(rd==2||rd==3);
 uint64_t cap=std::stoull(argv[5]);ck(cap>0);bool truncated=false;
 for(int i=0;i<60;i++)id[i]=i;
 std::ifstream in(argv[1]);std::string s;
 for(auto&m:mv){ck(bool(in>>s));m=parse(s);}
 int n;ck(bool(in>>n)&&n>0);std::vector<Root> roots;
 for(int i=0;i<n;i++){
  std::string x,g,w;ck(bool(in>>x>>g>>w));Root r{parse(x),parse(g),{}};
  if(w!="-")for(char c:w)r.f.push_back(nib(c));
  S y=r.goal;for(int m:r.f)y=mul(y,mv[m]);ck(y==r.x&&r.f.size()<=23);roots.push_back(r);
 }
 B goalbody=body(roots[0].x);
 std::unordered_set<C,Hash<C>> known;
 for(auto&r:roots){ck(body(r.x)==goalbody);known.insert(corner(r.x));}
 std::unordered_map<S,Prefix,Hash<S>> unique;
 for(int i=0;i<n;i++){
  S x=roots[i].goal;
  for(int j=0;j<=int(roots[i].f.size());j++){
   if(j<=21-rd){
    auto it=unique.find(x);
    if(it==unique.end()||std::make_pair(j,i)<std::make_pair(it->second.cut,it->second.root))
     unique[x]={x,i,j};
   }
   if(j<int(roots[i].f.size()))x=mul(x,mv[roots[i].f[j]]);
  }
 }
 std::vector<Prefix> prefixes;for(auto &it:unique)prefixes.push_back(it.second);
 std::sort(prefixes.begin(),prefixes.end(),[](const Prefix&a,const Prefix&b){
  return std::tie(a.cut,a.root,a.x)<std::tie(b.cut,b.root,b.x);});
 unique.clear();unique.rehash(0);
 std::vector<Entry> index;index.reserve(prefixes.size()*256);
 for(uint32_t i=0;i<prefixes.size();i++)for(int a=0;a<16;a++){
  S x=mul(prefixes[i].x,mv[a]);
  for(int b=0;b<16;b++)index.push_back({body(mul(x,mv[b])),i,uint16_t(16*a+b)});
 }
 std::sort(index.begin(),index.end(),[](const Entry&a,const Entry&b){return a.b<b.b;});
 std::unordered_map<C,Proof,Hash<C>> found;
 uint64_t probes=0,pairs=0;
 S leftperm[256];for(int a=0;a<16;a++)for(int b=0;b<16;b++)
  leftperm[16*a+b]=mul(mv[a],mv[b]);
 for(int si=0;si<n;si++){
  auto&r=roots[si];S x=r.goal;
  std::vector<S> suffix(r.f.size()+1);suffix.back()=id;
  for(int j=int(r.f.size())-1;j>=0;j--)suffix[j]=mul(mv[r.f[j]],suffix[j+1]);
  for(int cut=0;cut<=int(r.f.size());cut++){
   int rem=int(r.f.size())-cut;
   if(rem<=21-rd){
    for(int code=0;code<(1<<(4*rd));code++){
     int right[3];for(int j=0;j<rd;j++)right[j]=(code>>(4*(rd-1-j)))&15;
     S z=x;for(int j=rd-1;j>=0;j--)z=mul(z,mv[right[j]^8]);
     B key=body(z);probes++;
     auto it=std::lower_bound(index.begin(),index.end(),key,
       [](const Entry&e,const B&b){return e.b<b;});
     S tail;bool ready=false;
     for(;it!=index.end()&&it->b==key;++it){
      auto &p=prefixes[it->prefix];int len=p.cut+2+rd+rem;
      if(len>23)continue;
      if(pairs==cap){truncated=true;goto finish;}pairs++;
      if(!ready){tail=suffix[cut];for(int j=rd-1;j>=0;j--)tail=mul(mv[right[j]],tail);ready=true;}
      int l=it->moves;C c;
      for(int j=0;j<24;j++)c[j]=p.x[leftperm[l][tail[j]]];
      if(known.count(c))continue;
      Proof proof{len,p.root,p.cut,l,code,si,cut};
      auto old=found.find(c);if(old==found.end()||better(proof,old->second))found[c]=proof;
     }
    }
   }
   if(cut<int(r.f.size()))x=mul(x,mv[r.f[cut]]);
  }
 }
 finish:
 std::ofstream out(argv[2]);ck(bool(out));
 for(auto &[c,p]:found)out<<hex(c)<<" "<<p.root<<" "<<p.cut<<" "<<p.left<<" "<<p.right
  <<" "<<p.suffix<<" "<<p.split<<"\n";
 std::ofstream stats(argv[3]);ck(bool(stats));
 stats<<prefixes.size()<<" "<<index.size()<<" "<<probes<<" "<<pairs<<" "<<found.size()
  <<" "<<truncated<<"\n";
 return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
