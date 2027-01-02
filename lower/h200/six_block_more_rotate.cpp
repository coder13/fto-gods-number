#define main oldmain
#include "six_alternate.cpp"
#undef main
#include <cstring>
struct Key{size_t operator()(const R& x)const{L h=0;for(int j=0;j<56;j+=8){L v;memcpy(&v,&x[j],8);h=(h^v)*0x9e3779b97f4a7c15ULL;}return h^(h>>31);}};
R S,c;
struct Hit{int i,g;string w;};
unordered_map<R,Hit,Key> wanted;
vector<pair<R,string>> variants;
vector<array<int,16>> ren;
L checked=0;
void checkword(const R& z,const string& s){
 for(auto& a:ren){
  auto y=S;string w;
  for(auto ch:s){int i=a[digits.find(ch)];y=mul(y,m[i]);w+=digits[i];}
  auto it=wanted.find(y);if(it==wanted.end())continue;
  auto& h=it->second;if(h.w.size()+w.size()<=23)cout<<h.i<<" "<<h.g<<" "<<w+h.w<<endl;
 }
}
void scan(const R& x,U w,int n,bool store){
 R z;
 // x^-1 p x
 for(int j=0;j<36;j++)z[x[j]]=j;
 L h=0;for(int j=0;j<36;j++)h=h*31+z[p[x[j]]];
 auto& head=first[(h*0x9e3779b97f4a7c15ULL)>>41];
 if(store){rows.push_back({h,w,head});head=rows.size();}
 else for(U k=head;k;k=rows[k-1].next){
  auto a=rows[k-1];if(a.h!=h||(a.w&7)==(w&7))continue;
  auto q=mul(replay(a.w),inv(x));auto y=mul(S,q);
  ++checked;
  if(y!=mul(c,mul(y,p)))continue;
  auto s=path(a.w);for(U i=w;i>1;i>>=4)s+=digits[(i&15)^8];
  checkword(q,s);
 }
 if(n)for(int i=0;i<16;i++)if(ok[w&15][i])scan(mul(x,m[i]),w*16+i,n-1,store);
}
int main(){
 id=read();S=read();for(auto& a:m)a=read();for(auto& a:ok)for(auto& b:a)cin>>b;
 p=read();c=read();int n;cin>>n;ren.resize(n);for(auto& a:ren)for(int& i:a)cin>>i;
 rows.reserve(6500000);
 visit(id,1,6);best[id]="";
 for(int i:{2,3,10,11})best[m[i]]=string(1,digits[i]);
 for(auto& [y,s]:best)if(s.size()<=12)variants.push_back({inv(y),s});
 cerr<<"suffixes "<<variants.size()<<endl;
 cin>>n;while(n--){int i,g;cin>>i>>g;auto t=read();
  for(auto& [y,s]:variants){auto z=mul(t,y);auto it=wanted.find(z);if(it==wanted.end()||it->second.w.size()>s.size())wanted[z]={i,g,s};}
 }
 rows.clear();memset(first,0,sizeof first);
 scan(m[0],16,6,true);cerr<<"stored "<<rows.size()<<" wanted "<<wanted.size()<<endl;
 for(int i=0;i<16;i++){
  scan(m[i],16+i,6,false);
  cerr<<"first "<<i<<" matches "<<checked<<endl;
 }
}
