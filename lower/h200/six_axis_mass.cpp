// Count many middle words without expanding 11520 colors at each.
// Used as a separate executable so the direct construction remains independent.
#define main directVolume
#include "six_axis_volume.cpp"
#undef main
#include <unordered_map>
namespace mass {
E product(E a,E b){
 E v;for(int i=0;i<12;i++)v[i]=a[b[i]];return v;
}
E inverse(E a){
 E v;for(int i=0;i<12;i++)v[a[i]]=i;return v;
}
L pack(E a){
 L v=0;for(auto x:a)v=(v<<4)|(x&15);return v;
}
E unit={0,1,2,3,4,5,6,7,8,9,10,11};
struct Hash {
 size_t operator()(L x)const{
  return (x*0x9e3779b97f4a7c15ULL)>>13;
 }
};
template<class T>using Table=unordered_map<L,T,Hash>;
Table<U> edges;
vector<E> representatives;
vector<P> rightInv;
struct Elem {E v;B d;E original;};
struct Orbit {vector<E> stab;};
struct Color {int index;E h;};
vector<Orbit> orbits;
Table<Color> orbitOf;
Table<U> fixed;
vector<E> onA,onB;
L total[8]={},repeated[8]={},retained[8]={},lost[8]={},tests=0;
int maxd;
bool reduce;
map<U,U> multiplicities;
L raw[8]={};
void initialize(){
 edges.reserve(2956800);orbitOf.reserve(369600);fixed.reserve(650000);
 for(auto r:rightSide)rightInv.push_back(inv(r));
 for(auto r:rot){
  P y=prod(sol,r),c=id;
  for(int i=0;i<60;i++)c[y[i]]=sol[i];
  ck(prod(c,y)==sol,"simultaneous action");
  auto perm=c;sort(perm.begin(),perm.end());ck(perm==id,"color permutation");
  P z=inv(r);
  for(int g:{0,1})for(int m:F[g]){
   P w=prod(prod(z,mv[m]),r);
   bool ok=false;for(int j:F[g])if(w==mv[j]||w==mv[j+8])ok=true;
   ck(ok,"face classes");
  }
  for(auto a:H[0].trits){
   P w=prod(prod(z,a),r);
   ck(find(H[0].trits.begin(),H[0].trits.end(),w)!=H[0].trits.end(),"trit image");
  }
 }
 for(auto block:{A,Bset}){
  auto even=[&](P p){
   auto u=restrictTo(p,block);
   int odd=0;
   for(int i=0;i<12;i++)for(int j=0;j<i;j++)odd^=u[j]>u[i];
   ck(!odd,"odd component");
  };
  for(auto r:rot)even(r);
  for(auto m:mv)even(m);
 }
 map<E,U> partitions;
 for(P c:H[0].core){
  onA.push_back(restrictTo(lift(c),A));
  onB.push_back(restrictTo(c,Bset));
  // Canonicalize the unlabeled B partition.
  auto row=colors(prod(sol,c),Bset);
  B rename[4]={},s=0;
  for(B& x:row){if(!rename[x])rename[x]=++s;x=rename[x]-1;}
  partitions[row]++;
 }
 for(auto pair:partitions){
  E row=pair.first;U n=pair.second;
  E perm=unit;
  auto enumerate=[&](auto&& self,int f)->void{
   if(f==4){
    int parity=0;for(int i=0;i<12;i++)for(int j=0;j<i;j++)parity^=perm[j]>perm[i];
    if(!parity)fixed[pack(perm)]+=n;
    return;
   }
   int ids[3],cnt=0;for(int i=0;i<12;i++)if(row[i]==f)ids[cnt++]=i;
   ck(cnt==3,"partition");
   array<int,3> values={ids[0],ids[1],ids[2]};
   do{
    for(int i=0;i<3;i++)perm[ids[i]]=values[i];
    self(self,f+1);
   }while(next_permutation(values.begin(),values.end()));
  };
  enumerate(enumerate,0);
 }
 ck(fixed.at(pack(unit))==11520,"identity fixes all");
 L sum=0;for(auto& [p,n]:fixed)sum+=n;
 ck(sum==11520*648,"stabilizer size");
 cout<<"partitions "<<partitions.size()<<" stabilizer permutations "<<fixed.size()<<endl;
 for(int d=0;d<=maxd;d++)
  for(int i=0;i<=11;i++)for(int j=0;j<=11&&d+i+j<=23;j++)
    raw[d]+=L(H[0].total[i])*H[1].total[j];
}
Color locate(E a){
 auto key=pack(a);
 if(auto it=orbitOf.find(key);it!=orbitOf.end())return it->second;
 int j=orbits.size();
 orbits.push_back({});
 size_t prev=orbitOf.size();
 for(int i=0;i<11520;i++){
  auto v=product(a,onA[i]);
  orbitOf.emplace(pack(v),Color{j,onB[i]});
  if(v==a)orbits.back().stab.push_back(onB[i]);
 }
 ck((orbitOf.size()-prev)*orbits.back().stab.size()==11520,"orbit size");
 return orbitOf.at(key);
}
// Return edge class and shift k with canonical edge = leftmin(x * rightInv[k]).
U address(E x){
 L key=pack(leftmin(x));
 if(auto it=edges.find(key);it!=edges.end())return it->second;
 E best;best.fill(99);
 int n=0;
 for(auto& r:rightSide){
  E e;for(int i=0;i<12;i++)e[i]=x[r[24+i]-24];
  e=leftmin(e);
  if(e<best){best=e;n=1;}else if(e==best)n++;
 }
 U idx=representatives.size()+1;
 if(n==1)representatives.push_back(best);
 for(U j=0;j<rightSide.size();j++){
  E e;for(int i=0;i<12;i++)e[i]=best[rightSide[j][24+i]-24];
  auto [it,add]=edges.emplace(pack(leftmin(e)),n==1?idx*1024+j:0);
  ck(add||(n>1&&it->second==0),"edge decomposition");
 }
 return edges.at(key);
}
U multiplier(U e){
 if(!reduce)return 1;
 if(auto it=multiplicities.find(e);it!=multiplicities.end())return it->second;
 set<U> orbit;
 E key=representatives.at(e);
 for(auto r:rot){
  E y;
  P ri=inv(r);
  for(int j=0;j<12;j++)y[j]=ri[key[r[j+24]-24]];
  U addr=address(y);
  ck(addr!=0,"rotation broke free class");
  orbit.insert(addr/1024-1);
 }
 ck(orbit.count(e)&&12%orbit.size()==0,"rotation orbit");
 U rep=*min_element(orbit.begin(),orbit.end(),[](U i,U j){return representatives[i]<representatives[j];});
 for(U k:orbit)ck(multiplicities.emplace(k,k==rep?orbit.size():0).second,"rotation overlap");
 return multiplicities.at(e);
}
#include "six_axis_body_mass.hpp"
struct Midpoint {U group;B d;E v,original,shape;};
vector<Midpoint> all;
void emit(P p,int d){
 U addr=address(edge(p));
 if(!addr){skipped[d]++;return;}
 auto e=addr/1024-1;
 U mult=multiplier(e);
 if(!mult)return;
 accepted[d]+=mult;
 P m=prod(p,rightInv[addr%1024]);
 ck(leftmin(edge(m))==representatives.at(e),"edge key");
 auto key=middle(m);
 auto [o,h]=locate(key.a);
 E v=product(h,key.b);
 E best=v;
 for(auto s:orbits[o].stab)best=min(best,product(s,v));
 ck(o<256,"orbit code");
 all.push_back({U(e*256+o),B(d),best,key.b,key.a});
}
void dfs(P p,int last,int d){
 if(!d||find(F[0].begin(),F[0].end(),last%8)!=F[0].end())emit(p,d);
 if(d==maxd)return;
 for(int i=0;i<16;i++){
  if(!d&&find(F[1].begin(),F[1].end(),i%8)==F[1].end())continue;
  if(last%8==i%8)continue;
  if(last%8>i%8&&prod(mv[last],mv[i])==prod(mv[i],mv[last]))continue;
  dfs(prod(p,mv[i]),i,d+1);
 }
}
// Check the relative-permutation formula by expanding all 11520
// corner choices of selected middle pairs in their original coordinates.
int pairChecks=0,positiveChecks=0;
void verifyPair(const Midpoint& x,const Midpoint& y,const vector<E>& stab){
 L predicted=0;
 auto rel=product(y.v,inverse(x.v));
 for(auto s:stab){
  auto it=fixed.find(pack(product(s,rel)));
  if(it!=fixed.end())predicted+=it->second;
 }
 if(predicted?positiveChecks>=12:pairChecks-positiveChecks>=12)return;
 if(predicted)positiveChecks++;
 ++pairChecks;
 Table<int> counts;
 L common=0;
 map<E,int> shapes;
 Key key1{x.shape,x.original},key2{y.shape,y.original};
 for(int c=0;c<11520;c++){
  auto ca=inverse(onA[c]);auto cb=colors(prod(sol,H[0].core[c]),Bset);
  counts[key1.packed(ca,cb)]++;
  shapes[product(x.shape,ca)]++;
 }
 for(auto [v,n]:shapes)ck(n==stab.size(),"body multiplicity");
 for(int c=0;c<11520;c++){
  auto ca=inverse(onA[c]);auto cb=colors(prod(sol,H[0].core[c]),Bset);
  auto it=counts.find(key2.packed(ca,cb));
  if(it!=counts.end())common+=it->second;
 }
 ck(common==predicted,"relative match count");
}
void count(){
 sort(all.begin(),all.end(),[](auto& x,auto& y){
  return x.group!=y.group?x.group<y.group:x.v!=y.v?x.v<y.v:x.d!=y.d?x.d<y.d:x.original<y.original;
 });
 size_t largest=0;
 for(size_t start=0;start<all.size();){
  size_t end=start;
  auto& st=orbits[all[start].group%256].stab;
  U mult=multiplier(all[start].group/256);
  ck(mult>0,"absent representative");
  vector<Elem> distinct;
  while(end<all.size()&&all[start].group==all[end].group){
   auto& m=all[end];
   if(end==start||m.v!=all[end-1].v)distinct.push_back({m.v,m.d,m.original});
   else repeated[m.d]+=mult;
   if(pairChecks<24&&end>start&&m.v!=all[start].v)
    verifyPair(all[start],m,st);
   end++;
  }
  stable_sort(distinct.begin(),distinct.end(),[](auto& a,auto& b){return a.d<b.d;});
  largest=max(largest,distinct.size());
  family.enter(mult);
  for(int i=0;i<distinct.size();i++){
   auto [v,d,original]=distinct[i];
   family.add(original,d,st.size(),mult);
   auto invV=inverse(v);
   L collisions=0;
   for(int j=0;j<=i;j++){
    E rel=product(distinct[j].v,invV);
    for(auto s:st){
     if(i==j&&s==unit)continue;
     ++tests;
     E r=product(s,rel);
     auto it=fixed.find(pack(r));
     if(it!=fixed.end())collisions+=it->second;
    }
   }
   L cost=min(raw[d],L(collisions)*81*933120);
   lost[d]+=mult*cost;total[d]+=mult*(raw[d]-cost);
   retained[d]+=mult;
  }
  start=end;
 }
 cout<<"pair checks "<<pairChecks<<" nonempty "<<positiveChecks<<endl;
 cout<<"largest distinct "<<largest<<" comparisons "<<tests<<endl;
 L sum=0;
 for(int d=0;d<=maxd;d++){
  sum+=total[d];
  ck(accepted[d]==repeated[d]+retained[d],"account");
  cout<<"depth "<<d<<" free "<<accepted[d]<<" skipped "<<skipped[d]<<" retained "<<retained[d]<<" lost "<<lost[d]<<" added "<<total[d]<<" cumulative "<<sum<<endl;
 }
}
}
#ifndef SIX_AXIS_MASS_LIBRARY
int main(int argc,char** argv){
 using namespace mass;
 ck(argc==3,"depth and rotation");maxd=stoi(argv[1]);mass::reduce=stoi(argv[2]);ck(maxd>=0&&maxd<=(mass::reduce?7:6),"small run");
 setup();
 walk(id,-1,0,2);
 controls();
 fill_n(accepted,9,0);fill_n(skipped,9,0);buckets.clear();
 initialize();family.setup();
 dfs(id,-1,0);
 cout<<"free classes "<<representatives.size()<<" color orbits "<<orbits.size()<<" edge addresses "<<edges.size()<<" words "<<all.size()<<endl;
 count();family.report();
}
#endif
