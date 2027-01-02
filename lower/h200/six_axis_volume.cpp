// Two checkerboard subgroups sandwich a mixed word. No input archives.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
#include <set>
#include <unordered_set>
#include <numeric>
#include <chrono>
using namespace std;
using B=unsigned char;
using U=uint32_t;
using L=uint64_t;
using P=array<B,60>;
using E=array<B,12>;
using C=array<B,24>;
P id,sol,mv[16],rot[12];
const E A={36,37,38,39,40,41,42,43,44,51,52,53},Bset={45,46,47,48,49,50,54,55,56,57,58,59};
const array<B,4> F[2]={{0,1,2,5},{3,4,6,7}};
void ck(bool ok,const char* why){if(!ok)throw runtime_error(why);}
P prod(P a,P b){P z;for(int i=0;i<60;i++)z[i]=a[b[i]];return z;}
P inv(P a){P z;for(int i=0;i<60;i++)z[a[i]]=i;return z;}
C corner(P p){C c;copy_n(p.begin(),24,c.begin());return c;}
E edge(P p){E e;copy_n(p.begin()+24,12,e.begin());return e;}
struct Group{
 vector<P> core,trits;
 map<C,int> index;
 vector<array<int,8>> arcs;
 vector<array<int,12>> hist;
 array<int,12> total{};
 void build(int g){
  trits={id};
  for(int m:F[g]){
   int n=trits.size();
   for(int z:{m,m+8})for(int i=0;i<n;i++){
    auto p=prod(trits[i],mv[z]);
    for(int j=0;j<24;j++)p[j]=j;
    for(int k:g?A:Bset)p[k]=k;
    trits.push_back(p);
   }
  }
  set<E> edges;
  for(P p:trits)edges.insert(edge(p));
  ck(edges.size()==81,"trits");
  core={id};index[corner(id)]=0;
  for(int i=0;i<core.size();i++){
   array<int,8> row;
   for(int j=0;j<8;j++){
    int m=F[g][j%4]+8*(j/4);
    auto p=prod(core[i],mv[m]);
    for(int k=24;k<36;k++)p[k]=k;
    for(int k:g?Bset:A)p[k]=k;
    auto [it,added]=index.emplace(corner(p),core.size());
    if(added)core.push_back(p);
    else ck(core[it->second]==p,"coupling");
    row[j]=it->second;
    ck(prod(p,trits[(j/4+1)*array<int,4>{1,3,9,27}[j%4]])==prod(core[i],mv[m]),"generator action");
   }
   arcs.push_back(row);
  }
  ck(core.size()==11520,"corner group");
  set<C> physical;
  for(P p:core)physical.insert(corner(prod(sol,p)));
  ck(physical.size()==11520,"corner display");
  vector<int> q{0},d(core.size()*81,-1);
  d[0]=0;hist.resize(core.size());
  for(int i=0;i<q.size();i++){
   int v=q[i],c=v/81,a=v%81;
   ck(d[v]<=11,"diameter");++hist[c][d[v]];++total[d[v]];
   for(int j=0;j<8;j++){
    int f=array<int,4>{1,3,9,27}[j%4],dig=(a/f)%3;
    int w=81*arcs[c][j]+a+((dig+1+j/4)%3-dig)*f;
    if(d[w]<0){q.push_back(w);d[w]=d[v]+1;}
   }
  }
  ck(q.size()==933120,"group size");
  cout<<"group "<<g;for(int n:total)cout<<" "<<n;cout<<endl;
 }
} H[2];
vector<P> rightSide;
B offsets[36][36];
void setup(){
 iota(id.begin(),id.end(),0);
 cin.read((char*)&sol,60);cin.read((char*)mv,sizeof mv);cin.read((char*)rot,sizeof rot);ck(bool(cin),"model");
 for(int m=0;m<16;m++)ck(prod(mv[m],mv[m^8])==id&&prod(mv[m],mv[m])==mv[m^8],"order");
 for(int g:{0,1})H[g].build(g);
 for(auto& [c,i]:H[0].index)ck(H[1].index.count(c),"same corner group");
 set<E> all;
 for(P r:rot){
  auto z=inv(r);
  ck(H[1].index.count(corner(r)),"rotation corner");
  for(int m:F[1]){
   P v=prod(prod(z,mv[m]),r);
   bool ok=false;for(int j:F[1])if(v==mv[j]||v==mv[j+8])ok=true;
   ck(ok,"rotation normalizes B");
  }
  for(P b:H[1].trits){
   P p=prod(b,r);
   rightSide.push_back(p);
   ck(all.insert(edge(p)).second,"edge B rotation");
  }
 }
 for(int i=24;i<36;i++)for(int j=24;j<36;j++){
  int best=36;
  for(P a:H[0].trits)best=min(best,int(a[i]));
  offsets[i][j]=36;
  for(P a:H[0].trits)if(a[i]==best){
   if(offsets[i][j]==36)offsets[i][j]=a[j];
   else if(offsets[i][j]!=a[j])offsets[i][j]=37;
  }
 }
}
E leftmin(E e){
 B tr[36]={};
 for(B& x:e){
  if(!tr[x]){
   for(int j=24;j<36;j++)if(offsets[x][j]<36)tr[j]=offsets[x][j];
  }
  x=tr[x];
 }
 return e;
}
struct Mid {P original,body;int d;};
map<E,vector<Mid>> buckets;
L skipped[9],accepted[9];
void push(P p,int d){
 E best;best.fill(99);
 int count=0;
 P shift{};
 for(auto& r:rightSide){
  E e;for(int i=0;i<12;i++)e[i]=p[r[i+24]];
  e=leftmin(e);
  if(e<best){best=e;count=1;shift=r;}
  else if(e==best)count++;
 }
 if(count!=1){++skipped[d];return;}
 ++accepted[d];
 buckets[best].push_back({p,prod(p,shift),d});
}
void walk(P p,int prev,int d,int maxd){
 if(!d||find(F[0].begin(),F[0].end(),prev%8)!=F[0].end())push(p,d);
 if(d>=maxd)return;
 for(int m=0;m<16;m++){
  if(d==0&&find(F[1].begin(),F[1].end(),m%8)==F[1].end())continue;
  if(prev%8==m%8)continue;
  if(prev%8>m%8&&prod(mv[prev],mv[m])==prod(mv[m],mv[prev]))continue;
  walk(prod(p,mv[m]),m,d+1,maxd);
 }
}
struct Key {
 E a,b;
 L packed(const E& invC,const E& src)const{
  L v=0;
  for(int i=0;i<12;i++)v=(v<<2)|a[invC[i]];
  for(int i=0;i<12;i++)v=(v<<2)|src[b[i]];
  return v;
 }
};
E restrictTo(P p,E block){
 E v;
 for(int i=0;i<12;i++){
  int k=find(block.begin(),block.end(),p[block[i]])-block.begin();
  ck(k<12,"wrong block");v[i]=k;
 }
 return v;
}
E colors(P p,E block){
 E v;
 for(int i=0;i<12;i++){
  int k;
  for(k=0;k<4;k++)if(sol[block[3*k]]==p[block[i]])break;ck(k<4,"color encoding");v[i]=k;
 }
 return v;
}
P lift(P p){return H[1].core.at(H[1].index.at(corner(p)));}
Key middle(P p){
 return {colors(prod(prod(sol,p),inv(lift(p))),A),restrictTo(p,Bset)};
}
struct Seen {
 vector<L> vals;
 size_t shift;
 void clear(size_t n){
  size_t cap=16;shift=60;
  while(cap<n*2){cap*=2;--shift;}
  vals.assign(cap,~L(0));
 }
 bool add(L key){
  size_t i=(key*0x9e3779b97f4a7c15ULL)>>shift;
  while(vals[i]!=~L(0)){
   if(vals[i]==key)return false;
   i=(i+1)&(vals.size()-1);
  }
  vals[i]=key;return true;
 }
};
#include "six_axis_volume_test.hpp"
int main(int argc,char** argv){
 ck(argc==2,"depth");int md=stoi(argv[1]);ck(md>=0&&md<=5,"small run");
 setup();
 walk(id,-1,0,md);
 controls();
 cout<<"free edge classes "<<buckets.size()<<endl;
 vector<E> ca,cb;
 vector<array<L,6>> weight(11520);
 L raw[6]={},keys[6]={},vol[6]={};
 for(int c=0;c<11520;c++){
  P p=H[0].core[c];
  ca.push_back(restrictTo(inv(lift(p)),A));
  cb.push_back(colors(prod(sol,p),Bset));
  for(int d=0;d<=md;d++){
   for(int i=0;i<=11;i++)for(int j=0;i+j+d<=23&&j<=11;j++)
    weight[c][d]+=L(H[0].hist[c][i])*H[1].total[j];
   raw[d]+=weight[c][d];
  }
 }
 size_t largest=0;for(auto& b:buckets)largest=max(largest,b.second.size());
 cout<<"largest "<<largest<<endl;
 Seen seen;
 for(auto& [e,words]:buckets){
  ck(words.size()<=1200,"bucket size");
  seen.clear(words.size()*11520);
  stable_sort(words.begin(),words.end(),[](auto& x,auto& y){return x.d<y.d;});
  for(auto& m:words){
   Key k=middle(m.body);
   for(int c=0;c<11520;c++){
    L v=k.packed(ca[c],cb[c]);
    if(seen.add(v)){keys[m.d]++;vol[m.d]+=weight[c][m.d];}
   }
  }
 }
 L sum=0;
 for(int d=0;d<=md;d++){
  sum+=vol[d];
  cout<<"depth "<<d<<" free "<<accepted[d]<<" skipped "<<skipped[d]<<" each "<<raw[d]<<" keys "<<keys[d]<<" added "<<vol[d]<<" cumulative "<<sum<<endl;
 }
 return 0;
}
