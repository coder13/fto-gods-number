// Native palette join for the checkerboard-B orbit at the frame-3 projected head.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
#include <string>
using namespace std;
using U=uint64_t;using P=array<unsigned char,60>;using X=array<unsigned char,12>;
using Key=pair<U,U>;
P id,m[16],frame;X named,other,target;
int opp[8];bool isB[8];
P mul(const P &a,const P &b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(const P &a){P b;for(int i=0;i<60;i++)b[a[i]]=i;return b;}
U pack(const P &a,const X &ix){
 U k=0;for(int i:ix){auto j=find(ix.begin(),ix.end(),a[i]);assert(j!=ix.end());k=(k<<4)|(j-ix.begin());}return k;
}
template<class A>void readrow(A& x){for(auto &v:x){int z;assert(cin>>z);v=z;}}
U color(const P &a){U u=0;for(int j:named)u=(u<<4)|(a[j]-36);return u;}
using K=array<unsigned char,24>;
K corner(const P& p){K k;copy_n(p.begin(),24,k.begin());return k;}
map<K,P> core;
vector<P> trits;
X edge;
struct Half{P perm;string word;};
map<U,vector<Half>> lefts;
map<Key,string> groups;
const string symbols="0123456789abcdef";
long long found[11]={},mass[11]={},work=0;
bool valid(int a,int b){
 if(a<0)return true;
 return a!=b && !(a>b&&opp[a]==b);
}
void first(P p,string w,int last){
 if(w.size()==5){lefts[color(mul(frame,p))].push_back({p,w});return;}
 for(int i=0;i<16;i++){
   int f=i%8;if((w.empty()&&isB[f])||(w.size()==1&&opp[last]==f)||!valid(last,f))continue;
   first(mul(p,m[i]),w+symbols[i],f);
 }
}
void second(P r,P b,string w,int front){
 auto it=lefts.find(color(b));
 if(it!=lefts.end())for(auto &l:it->second){
   if(!w.empty()&&!valid(symbols.find(l.word[4])%8,front))continue;
   assert(++work<6000000);
   P h=mul(l.perm,r);
   P z=mul(frame,h);for(int j=0;j<12;j++)assert(z[named[j]]==target[j]);
   int n=5+w.size();found[n]++;
   auto a=core.at(corner(inv(h)));
   P v=mul(a,h);assert(corner(v)==corner(id));
   U p=pack(v,other);
   U e=~U(0);
   for(auto &t:trits){
      U g=0;for(int j:edge)g=(g<<4)|(t[h[j]]-24);
      e=min(e,g);
   }
   Key k{e,p};auto u=groups.find(k);
   if(u==groups.end())groups.emplace(k,l.word+w);
   else if(u->second.size()>n)u->second=l.word+w;
 }
 if(w.size()==5)return;
 for(int i=0;i<16;i++){
   int f=i%8;
   if(!w.empty()&&!valid(f,front))continue;
   second(mul(m[i],r),mul(b,m[i^8]),symbols[i]+w,f);
 }
}
int main(){
 for(int i=0;i<60;i++)id[i]=i;
 for(auto &p:m)readrow(p);
 readrow(frame);readrow(named);readrow(other);readrow(target);
 for(int i=0;i<12;i++)edge[i]=i+24;
 int faces[4];readrow(faces);for(int i:faces)isB[i]=true;
 for(int i=0;i<8;i++){
   int n=0;for(int j=0;j<8;j++)if(i!=j&&mul(m[i],m[j])==mul(m[j],m[i])){n++;opp[i]=j;}
   assert(n==1&&isB[i]!=isB[opp[i]]&&inv(m[i])==m[i+8]);
 }
 for(int k:{0,1}){
   vector<P> list={id};map<P,int> seen{{id,0}};
   for(int j=0;j<(int)list.size();j++)for(int f:faces){
     P t=id;
     for(int i=0;i<60;i++){
        auto tr=[](int i){return (i>=24&&i<36)||find(named.begin(),named.end(),i)!=named.end();};
        assert(tr(i)==tr(m[f][i]));
        if(tr(i)==k)t[i]=m[f][i];
     }
     P u=mul(list[j],t);
     if(seen.emplace(u,1).second)list.push_back(u);
   }
   if(k==1)trits=list;
   else for(auto &p:list)core.emplace(corner(p),p);
   assert(k?list.size()==81:core.size()==11520&&list.size()==11520);
 }
 for(int f:faces)for(int j:named)assert(frame[j]==frame[m[f][j]]);
 P t=frame;for(int j=0;j<12;j++)t[named[j]]=target[j];
 first(id,"",-1);second(id,t,"",-1);
 U old=~U(0);long long edges=0;map<int,int> hist;
 for(auto &[key,w]:groups){
   mass[w.size()]++;if(key.first!=old){old=key.first;edges++;}
   cout<<hex<<key.first<<' '<<key.second<<' '<<w<<'\n';
 }
 for(int j=5;j<=10;j++)cerr<<"length "<<j<<" normalized matches "<<found[j]<<" signatures "<<mass[j]<<'\n';
 cerr<<"keys "<<groups.size()<<" distinct edge cosets "<<edges<<" guaranteed literal states "<<edges*933120LL<<'\n';
}
