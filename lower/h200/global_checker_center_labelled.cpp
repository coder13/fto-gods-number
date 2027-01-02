// Exact BFS on both named centre palettes modulo palette-preserving
// move symmetries. IDs use a sparse canonical-pair grid.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint32_t;
using S=uint16_t;
using Row=array<int,12>;
using Col=array<int,4>;
constexpr int N=369600,G=288;
struct Action {Row a,b;Col ca,cb;};
Action moves[16],sym[G];
vector<int> codes,rankcode,canon,repidx,reps;
vector<vector<S>> maps;
vector<array<U,16>> am,bm;
vector<vector<U>> bs;
int encode(const Row& r){int x=0;for(int i=0;i<12;i++)x|=r[i]<<(2*i);return x;}
void row(Row& r){for(int& x:r){cin>>x;if(!cin||x<0||x>=12)throw runtime_error("site");}
 auto q=r;sort(q.begin(),q.end());for(int i=0;i<12;i++)if(q[i]!=i)throw runtime_error("site permutation");}
void col(Col& c){for(int& x:c){cin>>x;if(!cin||x<0||x>=4)throw runtime_error("colour");}
 auto q=c;sort(q.begin(),q.end());if(q!=Col{0,1,2,3})throw runtime_error("colour permutation");}
int main(){
 for(auto& m:moves){row(m.a);row(m.b);m.ca=m.cb={0,1,2,3};}
 for(auto& g:sym){row(g.a);row(g.b);col(g.ca);col(g.cb);}
 rankcode.assign(1<<24,-1);Row r={0,0,0,1,1,1,2,2,2,3,3,3};
 do{int c=encode(r);rankcode[c]=codes.size();codes.push_back(c);}
 while(next_permutation(r.begin(),r.end()));
 if(codes.size()!=N)throw runtime_error("size");
 using Lut=array<array<U,256>,3>;
 auto lut=[](const Row& p,const Col& c){
   Lut t{};
   for(int k=0;k<3;k++)for(int v=0;v<256;v++){
     U out=0;
     for(int j=0;j<12;j++)if(p[j]/4==k)
       out|=U(c[(v>>(2*(p[j]%4)))&3])<<(2*j);
     t[k][v]=out;
   }return t;
 };
 auto apply=[](int code,const Lut& t){
   return t[0][code&255]|t[1][(code>>8)&255]|t[2][code>>16];
 };
 am.resize(N);bm.resize(N);
 for(int m=0;m<16;m++){
   auto a=lut(moves[m].a,moves[m].ca),b=lut(moves[m].b,moves[m].cb);
   for(int i=0;i<N;i++){
     int x=rankcode[apply(codes[i],a)],y=rankcode[apply(codes[i],b)];
     if(x<0||y<0)throw runtime_error("move");
     am[i][m]=x;bm[i][m]=y;
   }
 }
 for(int i=0;i<N;i++)for(int m=0;m<16;m++)
   if(am[am[i][m]][m^8]!=i||bm[bm[i][m]][m^8]!=i)throw runtime_error("inverse");
 canon.assign(N,-1);maps.resize(N);bs.assign(G,vector<U>(N));
 vector<Lut> al(G);
 uint64_t fixedSum=0;
 vector<U> fixA(G),fixB(G);
 for(int g=0;g<G;g++){
   al[g]=lut(sym[g].a,sym[g].ca);
   auto bl=lut(sym[g].b,sym[g].cb);
   for(int i=0;i<N;i++){
     int a=rankcode[apply(codes[i],al[g])],b=rankcode[apply(codes[i],bl)];
     if(a<0||b<0)throw runtime_error("symmetry");
     fixA[g]+=a==i;fixB[g]+=b==i;bs[g][i]=b;
   }
   fixedSum+=uint64_t(fixA[g])*fixB[g];
 }
 if(fixedSum%G)throw runtime_error("Burnside");
 for(int i=0;i<N;i++){
   U best=numeric_limits<U>::max();
   for(int g=0;g<G;g++){
     U v=apply(codes[i],al[g]);
     if(v<best){best=v;maps[i].clear();}
     if(v==best)maps[i].push_back(g);
   }
   canon[i]=rankcode[best];if(canon[i]<0)throw runtime_error("canonical");
 }
 repidx.assign(N,-1);
 for(int i=0;i<N;i++){
   if(canon[canon[i]]!=canon[i])throw runtime_error("idempotence");
   if(canon[i]==i){repidx[i]=reps.size();reps.push_back(i);}
 }
 uint64_t capacity=uint64_t(reps.size())*N;
 if(capacity>numeric_limits<U>::max())throw runtime_error("id size");
 auto id=[&](int a,int b){
   U best=N;
   for(S g:maps[a])best=min(best,bs[g][b]);
   return U(repidx[canon[a]])*N+best;
 };
 vector<uint8_t> d(capacity,255);
 vector<U> q;q.reserve(fixedSum/G);
 int ng;cin>>ng;if(!cin||ng!=12)throw runtime_error("goals");
 for(int i=0;i<ng;i++){
   int ac,bc;cin>>ac>>bc;
   if(!cin||ac<0||bc<0||ac>=int(rankcode.size())||bc>=int(rankcode.size())||
      rankcode[ac]<0||rankcode[bc]<0)throw runtime_error("goal rank");
   U v=id(rankcode[ac],rankcode[bc]);if(d[v]){d[v]=0;q.push_back(v);}
 }
 for(size_t h=0;h<q.size();h++){
   U u=q[h];int a=reps[u/N],b=u%N;
   for(int m=0;m<16;m++){
     U v=id(am[a][m],bm[b][m]);
     if(d[v]==255){d[v]=d[u]+1;q.push_back(v);}
   }
 }
 if(q.size()!=fixedSum/G)throw runtime_error("Burnside coverage");
 vector<uint64_t> hist;U far=0;
 for(U u:q){
   int a=reps[u/N],b=u%N,du=d[u];
   if(du>=int(hist.size()))hist.resize(du+1);hist[du]++;
   if(du>d[far])far=u;
   bool down=du==0;
   for(int m=0;m<16;m++){
     int v=d[id(am[a][m],bm[b][m])];
     if(v>du+1)throw runtime_error("potential");
     down|=v==du-1;
   }
   if(!down)throw runtime_error("descent");
 }
 int a=reps[far/N],b=far%N;
 cout<<"{\"quotient_states\":"<<q.size()<<",\"a_representatives\":"<<reps.size()
     <<",\"maximum\":"<<hist.size()-1<<",\"farthest_a_code\":"<<codes[a]
     <<",\"farthest_b_code\":"<<codes[b]<<",\"histogram\":[";
 for(size_t i=0;i<hist.size();i++){if(i)cout<<",";cout<<hist[i];}
 cout<<"],\"descent\":[";
 bool first=true;
 while(d[id(a,b)]){
   int du=d[id(a,b)],m=0;
   for(;m<16;m++)if(d[id(am[a][m],bm[b][m])]==du-1)break;
   if(m==16)throw runtime_error("raw descent");
   if(!first)cout<<",";first=false;cout<<m;
   a=am[a][m];b=bm[b][m];
 }
 cout<<"],\"goal_a_code\":"<<codes[a]<<",\"goal_b_code\":"<<codes[b]<<"}\n";
}
