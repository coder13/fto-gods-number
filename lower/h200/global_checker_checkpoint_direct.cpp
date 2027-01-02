// Independent full-route control for the half-route join, through depth 8.
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
using namespace std;
using U=uint64_t;
using P=array<uint8_t,36>;
array<P,16> m;
array<P,12> r;
array<U,12> goalframe;
array<array<int,24>,16> cp;
array<array<int,16>,16> ok;
array<array<array<U,256>,6>,16> lut;
array<int,8> path_;
array<uint8_t,1<<24> low{};
set<P> short_,long_;
U advance_(U s,int m){
 U t=0;for(int j=0;j<6;j++)t|=lut[m][j][(s>>(8*j))&255];return t;
}
P mul(const P&a,const P&b){
 P p{};for(int i=0;i<36;i++)p[i]=a[b[i]];return p;
}
void visit(U c,int d,int last){
 if(low[c&((1<<24)-1)]){
  for(int j=0;j<12;j++)if(c==goalframe[j]){
   P p{};for(int i=0;i<36;i++)p[i]=i;
   for(int i=0;i<d;i++)p=mul(p,m[path_[i]]);
   p=mul(p,r[j]);long_.insert(p);if(d<8)short_.insert(p);
  }
 }
 if(d==8)return;
 for(int i=0;i<16;i++)if(last==16||ok[last][i]){
  path_[d]=i;visit(advance_(c,i),d+1,i);
 }
}
int main(){
 int a,b,n,t;cin>>a>>b>>n>>t;if(!cin||n!=12||t!=8)throw runtime_error("control");
 auto readp=[](P&p){for(auto &x:p){int v;cin>>v;if(!cin||v<0||v>=36)
  throw runtime_error("perm");x=v;}};
 for(auto &p:m)readp(p);
 for(auto &p:cp)for(int &x:p)cin>>x;
 for(auto &p:ok)for(int &x:p)cin>>x;
 for(int j=0;j<12;j++){
  cin>>goalframe[j];readp(r[j]);low[goalframe[j]&((1<<24)-1)]=1;
 }
 U goal;cin>>goal;if(!cin)throw runtime_error("input");
 for(int i=0;i<16;i++)for(int j=0;j<6;j++)for(int v=0;v<256;v++){
  U out=0;for(int k=0;k<24;k++)if(cp[i][k]/4==j)
   out|=U((v>>(2*(cp[i][k]%4)))&3)<<(2*k);
  lut[i][j][v]=out;
 }
 visit(goal,0,16);
 auto fp=[](const set<P>&s){
  U sum=0,x=0;for(auto p:s){U h=1469598103934665603ULL;
   for(auto b:p){h^=b;h*=1099511628211ULL;}sum+=h;x^=h;}
  return pair<U,U>{sum,x};
 };
 auto x=fp(short_),y=fp(long_);
 cout<<"{\"short\":"<<short_.size()<<",\"long\":"<<long_.size()
  <<",\"fingerprints\":[\""<<x.first<<"\",\""<<x.second
  <<"\",\""<<y.first<<"\",\""<<y.second<<"\"]}\n";
}
