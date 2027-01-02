// Read non-secret native rows through export.py. Use assertions, C++17 and __uint128_t.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>
using namespace std;
using U=__uint128_t;
using P=array<uint8_t,60>;
using X=array<uint8_t,12>;
using Face=array<uint8_t,4>;
template<class T> void readrow(T& a){for(auto &i:a){int v=-1;cin>>v;assert(v>=0 && v<60);i=v;}}
template<class T> T act(const T& p,const T& q){T r;for(int i=0;i<(int)p.size();i++) r[i]=p[q[i]];return r;}
template<class T> T inv(const T& p){T r{};for(int i=0;i<(int)p.size();i++)r[p[i]]=i;return r;}
template<class T> bool perm(const T&p){T t=p;sort(t.begin(),t.end());for(int i=0;i<(int)p.size();i++) if(t[i]!=i)return false;return true;}
string dec(U u){return u?dec(u/10)+char('0'+u%10):"";}

P mv[16],goal[12],id;
Face faces[2];
X sites,chosen[24]; int rslot[60],color[60];
int opposite[8],fg[8];
X proj(const P&p){X x;for(int i=0;i<12;i++){int j=rslot[p[sites[i]]];assert(j>=0);x[i]=j;}return x;}
X colors(const P&p){X x;for(int i=0;i<12;i++)x[i]=p[sites[i]];return x;}
struct Sym {P p,c; array<int,8> im;};
vector<Sym> group;
int code(const X&x){int a=0;for(auto v:x){assert(color[v]>=0);a=4*a+color[v];}return a;}
constexpr int N=1396,D=21,K=14;
struct Entry{int16_t orbit=-1,gi=-1;};
vector<Entry> by(1<<24); // indexed by base-four palette
vector<X> reps;
int sz[N];
Entry lookup(const X&x){auto v=by[code(x)];assert(v.orbit>=0);return v;}
void init(){
 for(auto &p:mv){readrow(p);assert(perm(p));}
 for(auto &p:goal)readrow(p);
 for(int j=0;j<60;j++){id[j]=j;rslot[j]=color[j]=-1;}
 for(int t:{0,1}){readrow(faces[t]);for(int i=0;i<4;i++){int f=faces[t][i];fg[f]=t;}}
 for(int i=0;i<16;i++){assert(inv(mv[i])==mv[i^8] && act(mv[i],mv[i])==mv[i^8]);}
 for(int i=0;i<8;i++){int n=0;for(int j=0;j<8;j++)if(fg[i]!=fg[j] && act(mv[i],mv[j])==act(mv[j],mv[i])){n++;opposite[i]=j;}assert(n==1);}
 readrow(sites);
 for(int j=0;j<12;j++)rslot[sites[j]]=j;
 X x=colors(goal[0]);sort(x.begin(),x.end());
 for(int j=0;j<12;j++)color[x[j]]=j/3;
 for(auto &p:mv)assert(perm(proj(p)));
 set<pair<P,P>> all;
 for(int j=0;j<576;j++){
  Sym g;readrow(g.p);readrow(g.c);assert(perm(g.p)&&perm(g.c));all.emplace(g.p,g.c);
  if(rslot[g.p[sites[0]]]<0) continue;
  assert(perm(proj(g.p)));
  for(auto &s:goal){P y=act(g.c,act(s,g.p));assert(find(goal,goal+12,y)!=goal+12);}
  for(int f=0;f<8;f++){
   P u=act(inv(g.p),act(mv[f],g.p));
   int i=find(mv,mv+16,u)-mv; assert(i<16 && fg[i%8]==fg[f]);g.im[f]=i%8;
  }
  group.push_back(g);
 }
 assert(group.size()==288 && all.size()==576);
 for(auto &a:group)for(auto &b:group)assert(all.count({act(a.p,b.p),act(b.c,a.c)}));
 for(auto &t:chosen)readrow(t);
 do{
  if(by[code(x)].orbit>=0)continue;
  int r=reps.size();assert(r<N);reps.push_back(x);
  for(int j=0;j<(int)group.size();j++){
   auto &g=group[j];X y=act(x,proj(g.p));for(auto &c:y)c=g.c[c];
   Entry &e=by[code(y)];assert(e.orbit<0||e.orbit==r);
   if(e.orbit<0){sz[r]++;e={(int16_t)r,(int16_t)j};}
  }
 }while(next_permutation(x.begin(),x.end()));
 assert(reps.size()==N);int sum=0;for(int n:sz)sum+=n;assert(sum==369600);
 set<int> uniq;for(auto &a:chosen){int r=lookup(a).orbit;assert(sz[r]==288 && uniq.insert(r).second);}
}
struct Hash{size_t operator()(const P&p)const{return hash<string_view>()(string_view((const char*)p.data(),p.size()));}};
struct Hist{int n[5][12]={};};
using Table=map<X,Hist>;
const int h[]={1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32};
Table makehist(int t){
 struct Node{P p;int d,mask;};
 vector<Node> q;q.reserve(933120);q.push_back({id,0,0});
 unordered_map<P,int,Hash> rank;rank.reserve(1000000);rank[id]=0;
 int counts[12]={};
 Table tab;
 for(int i=0;i<(int)q.size();i++){
  Node u=q[i];assert(u.d<12);counts[u.d]++;
  if(u.d>=2){
   auto &a=tab[proj(u.p)];
   for(int f=0;f<=4;f++)if(!(u.mask>>f&1))a.n[f][u.d]++;
  }
  for(int b=0;b<4;b++)for(int sign:{0,8}){
   int f=faces[t][b];P v=act(u.p,mv[f+sign]);int mask=u.d?u.mask:1<<b;
   auto [it,ok]=rank.emplace(v,q.size());
   if(ok)q.push_back({v,u.d+1,mask});
   else if(q[it->second].d==u.d+1)q[it->second].mask|=mask;
  }
 }
 assert(q.size()==933120 && equal(h,h+12,counts));
 // Check every first-face mask independently by deleting a possible first move.
 for(auto &u:q){
  int mask=0;
  for(int b=0;b<4;b++)for(int sign:{0,8}){
   auto v=act(mv[faces[t][b]+sign],u.p);
   if(q[rank.at(v)].d==u.d-1)mask|=1<<b;
  }
  assert(mask==u.mask);
 }
 cerr<<"Side "<<t<<" has "<<tab.size()<<" palette actions for runs of length >=2\n";
 return tab;
}
struct Cost{int dest;uint32_t w[5][10];}; // grouped transitions of cost 2..11
vector<Cost> trans[2][N];
void build(int t,const Table& tab){
 vector<Cost> row(N);
 long n=0;
 for(int a=0;a<N;a++){
  for(auto &[p,hist]:tab){
   int b=lookup(act(reps[a],p)).orbit;
   for(int j=0;j<5;j++)for(int d=2;d<=11;d++)row[b].w[j][d-2]+=hist.n[j][d];
  }
  for(int b=0;b<N;b++){
   bool any=false;for(auto v:row[b].w[4])any|=v>0;
   if(any){row[b].dest=b;trans[t][a].push_back(row[b]);row[b]={};n++;}
  }
 }
 cerr<<"Grouped transitions "<<n<<"\n";
}
struct Bucket{U v[5][D+1]={};};

U census[K+1][N]={};
int64_t shortcheck[5][N]={};
// Through length four the subgroup distance histogram equals the raw
// number of words with no adjacent repeated face. All such runs are unique.
// Enumerate directly from each of the twelve goals without quotienting steps.
void brute(X x,int d,int k,int last,int runlen){
 if(d>0)shortcheck[k][lookup(x).orbit]++;
 if(d==4)return;
 for(int m=0;m<16;m++){
  int f=m%8;
  if(f==last)continue;
  bool fresh=d==0||fg[f]!=fg[last];
  if(fresh&&k>=2&&runlen==1&&opposite[last]==f)continue;
  brute(act(x,proj(mv[m])),d+1,k+fresh,f,fresh?1:runlen+1);
 }
}
void solve(int first){
 vector<Bucket> v(N);
 for(auto &g:goal)v[lookup(colors(g)).orbit].v[4][0]++;
 for(int k=1;k<=K;k++){
  int t=first^((k-1)&1);
  vector<Bucket> out(N);
  for(int a=0;a<N;a++){
   for(int j=0;j<5;j++){
    auto &src=v[a].v[j];bool any=false;for(U x:src)any|=x>0;if(!any)continue;
    for(int i=0;i<4;i++)if(i!=j)for(int sign:{0,8}){
     int f=faces[t][i];Entry e=lookup(act(reps[a],proj(mv[f+sign])));
     // Symmetry e.gi maps the next representative to the actual palette.
     int neo=opposite[f],m=0;
     while(m<4&&group[e.gi].im[faces[1-t][m]]!=neo)m++;
     assert(m<4);
     int label=(k==1)?4:m;
     auto &dst=out[e.orbit].v[label];
     for(int d=k-1;d<D;d++)dst[d+1]+=src[d];
    }
    for(auto &c:trans[t][a]){
     auto &dst=out[c.dest].v[4];
     for(int b=2;b<=11;b++)if(auto n=c.w[j][b-2]){
      for(int d=k-1;d+b<=D;d++)dst[d+b]+=src[d]*n;
     }
    }
   }
  }
  v.swap(out);
  for(int i=0;i<N;i++)for(auto &s:v[i].v)for(int d=k;d<=D;d++){
   census[k][i]+=s[d];
   if(d<=4)shortcheck[k][i]-=(int64_t)s[d];
  }
 }
}
int main(){
 init();for(int s:{0,1})build(s,makehist(s));
 for(auto &f:goal)census[0][lookup(colors(f)).orbit]++;
 solve(0);solve(1);
 for(auto &f:goal)brute(colors(f),0,0,-1,0);
 for(auto &row:shortcheck)for(auto n:row)assert(!n);
 cerr<<"Direct shallow comparison passed"<<endl;
 U vol=U(369600)*11520*239500800;
 cout<<"runs,selected_index,upper_tuples,population,ratio\n"<<fixed<<setprecision(10);
 for(int k=1;k<=K;k++){
  U tot=0,sel=0,szsel=0;
  for(int r=0;r<N;r++){census[k][r]+=census[k-1][r];tot+=census[k][r];}
  auto row=[&](int i,U n,U dn){cout<<k<<","<<i<<","<<(n?dec(n):"0")<<","<<dec(dn)<<","<<((long double)n/(long double)dn)<<"\n";};
  row(-2,tot,vol*369600);
  if(k==K){
   int worst=0,best=0,count=0;
   for(int i=0;i<N;i++){
    assert(census[k][i]%sz[i]==0);
    if(census[k][i]*sz[worst]<census[k][worst]*sz[i])worst=i;
    if(census[k][i]*sz[best]>census[k][best]*sz[i])best=i;
    if(census[k][i]>=vol*sz[i])count+=sz[i];
   }
   cerr<<count<<" named palettes have nominal capacity to cover. Min and max per-palette counts "<<dec(census[k][worst]/sz[worst])<<" "<<dec(census[k][best]/sz[best])<<endl;
  }
  for(int i=0;i<24;i++){
   int r=lookup(chosen[i]).orbit;U n=census[k][r];row(i,n,vol*sz[r]);sel+=n;szsel+=sz[r];
  }
  row(-1,sel,vol*szsel);
 }
 return 0;
}
