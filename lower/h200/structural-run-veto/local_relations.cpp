// A local full-site relation bound for words with bounded checkerboard runs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
using U=__uint128_t;
P mv[16],id;
int side[8];
P act(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
string dec(U x){return x?dec(x/10)+char('0'+x%10):"";}
string num(U x){return x?dec(x):"0";}
template<class T>void readrow(T&v){for(auto &x:v){int n;cin>>n;assert(n>=0&&n<60);x=n;}}
constexpr int L=5;
vector<uint8_t> bad[L+1];
struct Rec{P p;uint32_t code,score;uint8_t len,runs,first,last;};
struct Hash{size_t operator()(const P&p)const{return hash<string_view>()(string_view((const char*)p.data(),60));}};
vector<Rec> rec;
void enumerate(P p,uint32_t code,int len,int runs,int first,int last){
 if(len){
  uint32_t score=0;int prev=-1,part=0;
  for(int i=len-1;i>=0;i--){int t=side[((code>>(4*i))&15)%8];
   if(t!=prev&&part){score=(score<<4)|part;part=0;}prev=t;part++;}
  score=(score<<4)|part;for(int i=runs;i<L;i++)score<<=4;
  rec.push_back({p,code,score,(uint8_t)len,(uint8_t)runs,(uint8_t)first,(uint8_t)side[last%8]});
 }
 if(len==L)return;
 for(int m=0;m<16;m++)if(last<0||m%8!=last%8)
  enumerate(act(p,mv[m]),(code<<4)|m,len+1,runs+(last<0||side[m%8]!=side[last%8]),
    last<0?side[m%8]:first,m);
}
bool allowed(uint32_t code,int len){
 for(int n=1;n<=min(len,L);n++){
  uint32_t mask=(1u<<(4*n))-1;
  if(bad[n][code&mask])return false;
 }
 return true;
}
void relations(){
 for(int n=0;n<=L;n++)bad[n].resize(1u<<(4*n));
 // Adjacent turns on the same face can always be replaced by at most one.
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)if(a%8==b%8)bad[2][16*a+b]=1;
 enumerate(id,0,0,0,0,-1);
 sort(rec.begin(),rec.end(),[](const Rec&a,const Rec&b){
  if(a.p!=b.p)return a.p<b.p;
  if(a.first!=b.first)return a.first<b.first;
  if(a.last!=b.last)return a.last<b.last;
  if(a.len!=b.len)return a.len<b.len;
  if(a.runs!=b.runs)return a.runs<b.runs;
  if(a.score!=b.score)return a.score>b.score;
  return a.code<b.code;
 });
 P prev{};int first=-1,last=-1,best=0;
 for(auto &r:rec){
  if(r.p==id){bad[r.len][r.code]=1;continue;}
  if(r.p!=prev||r.first!=first||r.last!=last){
   prev=r.p;first=r.first;last=r.last;best=L+1;
  }
  if(best<=r.runs)bad[r.len][r.code]=1;
  best=min(best,int(r.runs));
 }
 vector<Rec>().swap(rec);
}
int off[L+1];
int nextstate(int state,int m){
 int len=0;while(len<L-1 && state>=off[len+1])len++;
 uint32_t code=state-off[len];
 uint32_t full=(code<<4)|m;
 if(!allowed(full,len+1))return -1;
 int n=min(len+1,L-1);
 return off[n]+(full&((1u<<(4*n))-1));
}
struct Short{int len=99,runs=99;uint32_t code=0,score=0;};
void shallow(P p,int len,int runs,int last,uint32_t code,unordered_map<P,array<Short,5>,Hash>&best){
 auto &v=best[p];
 for(int k=max(0,runs);k<=4;k++){
  auto &b=v[k];
  uint32_t score=0;int prev=-1,part=0;
  for(int i=len-1;i>=0;i--){int t=side[((code>>(4*i))&15)%8];
   if(t!=prev&&part){score=(score<<4)|part;part=0;}prev=t;part++;}
  if(part)score=(score<<4)|part;for(int i=runs;i<L;i++)score<<=4;
  if(len<b.len||(len==b.len&&(runs<b.runs||(runs==b.runs&&
    (score>b.score||(score==b.score&&code<b.code))))))b={len,runs,code,score};
 }
 if(len==4)return;
 for(int m=0;m<16;m++)shallow(act(p,mv[m]),len+1,runs+(last<0||side[m%8]!=side[last%8]),m,(code<<4)|m,best);
}
bool whole_allowed(uint32_t code,int len){
 int state=0;
 for(int i=len-1;i>=0;i--){state=nextstate(state,(code>>(4*i))&15);if(state<0)return false;}
 return true;
}
int main(){
 for(int i=0;i<60;i++)id[i]=i;
 for(auto &p:mv)readrow(p);
 P goal;for(int i=0;i<12;i++)readrow(goal);
 array<int,4> a,b;for(auto &x:a)cin>>x;for(auto &x:b)cin>>x;
 for(int x:a)side[x]=0;for(int x:b)side[x]=1;
 for(int m=0;m<16;m++){assert(act(mv[m],mv[m])==mv[m^8]);assert(act(mv[m],mv[m^8])==id);}
 relations();
 // An interior singleton can move its commuting successor to the left.
 // This increases the earlier run or reduces the number of runs.
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)
  if(side[a%8]!=side[b%8]&&side[a%8]==side[c%8]&&
     act(mv[b],mv[c])==act(mv[c],mv[b]))bad[3][(a<<8)|(b<<4)|c]=1;
 off[0]=0;for(int n=1;n<L;n++)off[n]=off[n-1]+(1u<<(4*(n-1)));
 int states=off[L-1]+(1u<<(4*(L-1)));
 vector<array<int,16>> nxt(states);
 for(int s=0;s<states;s++)for(int m=0;m<16;m++)nxt[s][m]=nextstate(s,m);
 unordered_map<P,array<Short,5>,Hash> best;
 shallow(id,0,0,-1,0,best);
 U truth[5]={};
 for(auto &[p,rows]:best)for(int k=0;k<=4;k++)if(rows[k].len!=99){
  auto b=rows[k];assert(whole_allowed(b.code,b.len));truth[k]++;
 }
 cerr<<"Shallow canonical representatives checked "<<best.size()<<" actions\n";
 best.clear();
 using Row=array<U,22>;
 vector<Row> cur(states),out(states);
 cur[0][0]=1;
 U cum[22];fill(cum,cum+22,U(1));
 for(int d=1;d<=21;d++){
  fill(out.begin(),out.end(),Row{});
  for(int s=0;s<states;s++){
   int len=0;while(len<L-1&&s>=off[len+1])len++;
   int last=len?((s-off[len])&15):-1;
   for(int m=0;m<16;m++){
    int ns=nxt[s][m];if(ns<0)continue;
    int add=last<0||side[last%8]!=side[m%8];
    for(int k=0;k<d;k++)if(cur[s][k])out[ns][k+add]+=cur[s][k];
   }
  }
  cur.swap(out);
  U exact[22]={};for(auto &row:cur)for(int k=0;k<=d;k++)exact[k]+=row[k];
  U n=0;for(int k=0;k<=21;k++){n+=exact[k];cum[k]+=n;}
  if(d==4)for(int k=0;k<=4;k++)assert(cum[k]>=truth[k]);
 }
 U vol=U(11520)*239500800*369600*369600;
 cout<<"runs,word_upper,goal_frames,global_numerator,universe\n";
 for(int k=0;k<=21;k++)cout<<k<<","<<num(cum[k])<<",12,"<<num(cum[k]*12)<<","<<num(vol)<<"\n";
}
