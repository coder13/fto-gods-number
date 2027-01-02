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

constexpr int INF=22;
int pairid[8],mate[8],face[4][2];
struct Option{int dest,from,to,side,cost;};
vector<Option> options[N];
void prepare(){
 int n=0;
 for(int f=0;f<8;f++)if(fg[f]==0){
  int g=opposite[f];assert(fg[g]==1);
  face[n][0]=f;face[n][1]=g;
  pairid[f]=pairid[g]=n;mate[f]=g;mate[g]=f;n++;
 }
 assert(n==4);
 for(int a=0;a<N;a++)for(int j=0;j<4;j++){
  auto add=[&](X x,int side,int cost){
   Entry e=lookup(x);int f=face[j][0],mapped=-1;
   for(int h=0;h<8;h++)if(group[e.gi].im[h]==f)mapped=h;
   assert(mapped>=0);
   options[a].push_back({e.orbit,j,pairid[mapped],side,cost});
  };
  for(int t=0;t<2;t++)for(int sign:{0,8}){
   int f=face[j][t]+sign;
   add(act(reps[a],proj(mv[f])),t,1);
  }
  for(int s:{0,8})for(int t:{0,8}){
   auto p=act(proj(mv[face[j][0]+s]),proj(mv[face[j][1]+t]));
   add(act(reps[a],p),2,2);
  }
 }
 for(int a=0;a<N;a++){int count[4][3]={};for(auto o:options[a])count[o.from][o.cost]++;
  for(int j=0;j<4;j++)assert(count[j][1]==4&&count[j][2]==4);}
}
uint32_t key(int a,int p,int ra,int rb){return a|(p<<11)|(ra<<14)|(rb<<19);}
struct HashP{size_t operator()(const P&p)const{return hash<string_view>()(string_view((const char*)p.data(),60));}};
U hist[22][N]={};
void direct(P p,int d,int k,int last,unordered_map<P,int,HashP>&seen){
 auto [it,ok]=seen.emplace(p,k);if(!ok&&k<it->second)it->second=k;
 if(d==4)return;
 for(int m=0;m<16;m++){
  int f=m%8;direct(act(p,mv[m]),d+1,k+(last<0||fg[f]!=fg[last]),f,seen);
 }
}
int main(){
 init();prepare();
 using Map=unordered_map<uint32_t,U>;
 Map dp[22];
 for(auto &g:goal){int a=lookup(colors(g)).orbit;dp[0][key(a,4,0,0)]++;}
 U total[22]={};
 for(int d=0;d<=21;d++){
  for(auto [packed,n]:dp[d]){
   int a=packed&2047,p=(packed>>11)&7,ra=(packed>>14)&31,rb=(packed>>19)&31;
   int k=min(ra,rb);assert(k<=21);hist[k][a]+=n;total[d]+=n;
   if(d==21)continue;
   for(auto o:options[a]){
    if(o.from==p||d+o.cost>21)continue;
    int x=INF,y=INF;
    if(p==4){if(o.side==0)x=1;else if(o.side==1)y=1;else x=y=2;}
    else if(o.side==0)x=min(INF,min(ra,rb+1));
    else if(o.side==1)y=min(INF,min(rb,ra+1));
    else {x=min(INF,min(rb,ra+1)+1);y=min(INF,min(ra,rb+1)+1);}
    dp[d+o.cost][key(o.dest,o.to,x,y)]+=n;
   }
  }
  if(d>2)assert(total[d]==12*total[d-1]+12*total[d-2]);
  if(d==1)assert(total[d]==12*16);
  if(d==2)assert(total[d]==12*208);
  // Only the next two layers are needed.
  Map().swap(dp[d]);
 }
 // Independent full-state radius-four enumeration checks every orbit and run cap.
 unordered_map<P,int,HashP> seen;
 for(auto &g:goal)direct(g,0,0,-1,seen);
 U truth[5][N]={};
 for(auto &[p,k]:seen){int a=lookup(colors(p)).orbit;for(int j=k;j<=4;j++)truth[j][a]++;}
 for(int j=0;j<=4;j++)for(int a=0;a<N;a++){
  U bound=0;for(int k=0;k<=j;k++)bound+=hist[k][a];
  assert(bound>=truth[j][a]);
 }
 cerr<<"Radius-four full-state domination and trace recurrence passed\n";
 U vol=U(369600)*11520*239500800;
 cout<<"runs,selected_index,upper_tuples,population,ratio\n"<<fixed<<setprecision(10);
 for(int k=0;k<=21;k++){
  U tot=0,sel=0,szsel=0;
  for(int a=0;a<N;a++){if(k)hist[k][a]+=hist[k-1][a];tot+=hist[k][a];}
  auto row=[&](int i,U n,U dn){cout<<k<<","<<i<<","<<(n?dec(n):"0")<<","<<dec(dn)<<","<<((long double)n/(long double)dn)<<"\n";};
  row(-2,tot,vol*369600);
  for(int i=0;i<24;i++){
   int a=lookup(chosen[i]).orbit;U n=hist[k][a];assert(n%sz[a]==0);
   row(i,n,vol*sz[a]);sel+=n;szsel+=sz[a];
  }
  row(-1,sel,vol*szsel);
 }
}
