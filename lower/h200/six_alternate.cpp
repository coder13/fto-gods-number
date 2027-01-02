#include <map>
// Enumerate macros whose full site permutation commutes with p.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using R=array<unsigned char,60>;
using U=unsigned;
using L=uint64_t;
R read(){
 R r;for(auto& x:r){int i;cin>>i;if(!cin||i<0||i>=60)abort();x=i;}return r;
}
R mul(const R& a,const R& b){ R r;for(int i=0;i<60;i++)r[i]=a[b[i]];return r; }
R inv(const R& a){ R r;for(int i=0;i<60;i++)r[a[i]]=i;return r; }
R id,m[16],p;
int ok[16][16];
struct Item{L h;U w,next;};
constexpr U N=1<<23;
U first[N];
vector<Item> rows; map<R,string> best;
string digits="0123456789abcdef";
string path(U v){string s;while(v!=1){s+=digits[v&15];v>>=4;}reverse(s.begin(),s.end());return s;}
R replay(U v){auto x=id;for(char c:path(v))x=mul(x,m[digits.find(c)]);return x;}
void visit(const R& x,U w,int n){
 auto y=mul(inv(x),mul(p,x));
 L h=0;for(int i=0;i<60;i++)h=h*31+y[i];
 auto& head=first[(h*0x9e3779b97f4a7c15ULL)>>41];
 for(U k=head;k;k=rows[k-1].next){
  auto& a=rows[k-1];
  if(a.h!=h||w==1||a.w==1||(w&7)==(a.w&7))continue;
  auto z=mul(x,inv(replay(a.w)));
  if(z==id||mul(z,p)!=mul(p,z))continue;
  string s=path(w);
  for(U i=a.w;i>1;i>>=4)s+=digits[(i&15)^8];
  if(!best.count(z)||best[z].size()>s.size())best[z]=s;
 }
 rows.push_back({h,w,head});head=rows.size();
 if(n)for(int i=0;i<16;i++)if(w==1||ok[w&15][i])visit(mul(x,m[i]),w*16+i,n-1);
}

#include <unordered_map>
struct Target{int i,g;};
struct Hash{size_t operator()(const R& x)const{
 L h=0;
 for(int i=0;i<60;i++)h=h*31+x[i];
 return h^(h>>29);
}};
int main(){
 id=read();for(auto& a:m)a=read();for(auto& a:ok)for(int& b:a)cin>>b;p=read();
 auto solved=read();
 R pos[576],col[576];for(int i=0;i<576;i++){pos[i]=read();col[i]=read();}
 unordered_map<R,Target,Hash> target;
 for(int i=0;i<11876;i++){
  R x=read();
  for(int j=0;j<576;j++)target.emplace(mul(col[j],mul(x,pos[j])),Target{i,j});
 }
 rows.reserve(6500000);
 visit(id,1,6);
 for(int i:{2,3,10,11})best[m[i]]=string(1,digits[i]);
 best[id]="";
 auto copy=best;
 for(auto& [x,v]:copy){
  string s;
  for(auto c:v)s=digits[digits.find(c)^8]+s;
  auto y=inv(x);
  if(!best.count(y)||best[y].size()>s.size())best[y]=s;
 }
 map<int,pair<int,string>> hits;
 vector<pair<R,string>> words(best.begin(),best.end());
 sort(words.begin(),words.end(),[](const auto& a,const auto& b){return a.second.size()<b.second.size();});
 L n=0;
 for(auto& [x,u]:words){
  auto prefix=mul(solved,x);
  for(auto& [y,v]:words){
   if(u.size()+v.size()>23)break;
   ++n;
   auto it=target.find(mul(prefix,y));
   if(it==target.end())continue;
   auto t=it->second;
   if(!hits.count(t.i)||hits[t.i].second.size()>u.size()+v.size())hits[t.i]={t.g,u+v};
  }
 }
 cerr<<"macros "<<best.size()<<" pairs "<<n<<" hits "<<hits.size()<<endl;
 for(auto& [i,a]:hits)cout<<i<<" "<<a.first<<" "<<a.second<<endl;
}
