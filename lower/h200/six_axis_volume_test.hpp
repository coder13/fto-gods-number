// Called after generating the middle list. Each control works on the 60 sites.
#include <random>
void controls(){
 for(int g:{0,1}){
  auto& h=H[g];
  for(int a=0;a<81;a++)for(int v:{1,3,9,27}){
   int next=a+((a/v)%3==2?-2:1)*v;
   ck(prod(h.trits[a],h.trits[v])==h.trits[next],"trit law");
  }
  for(auto p:h.core)for(int v:{1,3,9,27})
   ck(prod(p,h.trits[v])==prod(h.trits[v],p),"independent factors");
  for(auto t:h.trits)for(int i=36;i<60;i++)ck(sol[t[i]]==sol[i],"trit home colors");
 }
 set<P> rs(rot,rot+12),bs(H[1].trits.begin(),H[1].trits.end());
 for(auto r:rs){
  for(auto s:rs)ck(rs.count(prod(s,r)),"frame group");
  for(auto b:bs)ck(bs.count(prod(prod(inv(r),b),r)),"normal trits");
 }
 for(auto r:rightSide){
  for(int m:F[1]){
   auto p=prod(prod(inv(r),H[1].core.at(H[1].index.at(corner(mv[m])))),r);
   ck(lift(p)==p,"normal corner subgroup");
  }
 }
 for(auto m:mv)ck(H[1].index.count(corner(m)),"outer move");
 // Directly count site states for retained keys at distances <=2 per part.
 vector<P> small[2];
 for(int g:{0,1}){
  small[g].push_back(id);
  for(int f:F[g])for(int i:{f,f+8}){
   small[g].push_back(mv[i]);
   for(int f2:F[g])if(f2!=f)for(int j:{f2,f2+8})small[g].push_back(prod(mv[i],mv[j]));
  }
  ck(small[g].size()==57,"small shell");
 }
 map<C,P> cones;
 for(P p:H[1].core)cones.emplace(corner(prod(sol,p)),p);
 vector<P> actual;
 L predicted=0;
 mt19937 rng(3722);
 int tests=0,brute=0;
 for(auto& [e,words]:buckets){
  set<L> used;
  for(auto& w:words){
   Key k=middle(w.body);
   if(w.d<=2){
    map<C,bool> paid;
    for(auto a:small[0]){
     auto c=corner(a);
     if(!paid.count(c)){
      P p=H[0].core.at(H[0].index.at(c));
      L key=k.packed(restrictTo(inv(lift(p)),A),colors(prod(sol,p),Bset));
      paid[c]=used.insert(key).second;
      if(paid[c]){
       auto& h=H[0].hist.at(H[0].index.at(c));
       predicted+=L(h[0]+h[1]+h[2])*57;
      }
     }
     if(paid[c])for(P b:small[1]){
      P x=prod(prod(prod(sol,a),w.original),b);
      P best=x;
      for(auto r:rot)best=min(best,prod(x,r));
      actual.push_back(best);
     }
    }
   }
   if(w.d>2&&rng()%50)continue;
   ++tests;
   // Move an arbitrary physical state into the chosen edge frame.
   P p=H[0].core[rng()%11520];
   P a=prod(p,H[0].trits[rng()%81]);
   P b=prod(H[1].core[rng()%11520],H[1].trits[rng()%81]);
   P x=prod(prod(prod(prod(sol,a),w.original),b),rot[rng()%12]);
   E least;least.fill(99);
   P visible{};int n=0;
   for(P r:rightSide){
    auto v=prod(x,r);
    auto y=leftmin(edge(v));
    if(tests<=5){
     E bruteMin;bruteMin.fill(99);
     for(auto a:H[0].trits)bruteMin=min(bruteMin,edge(prod(a,v)));
     ck(y==bruteMin,"direct left trit minimum");
     ++brute;
    }
    if(y<least){least=y;n=1;visible=v;}else if(y==least)n++;
   }
   ck(least==e&&n==1,"edge alignment");
   P undo=inv(cones.at(corner(visible)));
   auto norm=prod(visible,undo);
   E colorA=colors(norm,A),colorB=colors(norm,Bset);
   L observed=0;for(auto digit:colorA)observed=4*observed+digit;
   for(auto digit:colorB)observed=4*observed+digit;
   ck(observed==k.packed(restrictTo(inv(lift(p)),A),colors(prod(sol,p),Bset)),"key drift");
  }
 }
 sort(actual.begin(),actual.end());
 ck(actual.size()==predicted&&adjacent_find(actual.begin(),actual.end())==actual.end(),"collision in small control");
 cout<<"direct distinct "<<actual.size()<<" key controls "<<tests<<" left minima "<<brute<<endl;
}
