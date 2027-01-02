#define main oldmain
#include "six_alternate.cpp"
#undef main
struct Goal{R x;int i,g;};
struct Entry{int k;string u,v;int next;};
vector<Goal> goals;
R S,P[48],T[48];
int ren[48][16],heads[1<<21];
vector<Entry> tab;
U edge(const R& x){U h=0;for(int i=24;i<36;i++)h=h*31+x[i];return (h*2654435761U)>>11;}
vector<pair<R,string>> variants;
void init(){
 variants.push_back({id,""});
 for(int a=0;a<16;a++){
  variants.push_back({m[a],string(1,digits[a])});
  for(int b=0;b<16;b++)if(ok[a][b])variants.push_back({mul(m[a],m[b]),string(1,digits[a])+digits[b]});
 }
 for(int k=0;k<goals.size();k++)for(auto& [a,u]:variants)for(auto& [b,v]:variants){
  if(u.size()+v.size()>2)continue;
  auto e=edge(mul(inv(a),mul(goals[k].x,inv(b))));
  tab.push_back({k,u,v,heads[e]});heads[e]=tab.size();
 }
}
int power,lim;
void dfs(const R& x,U w,int d){
 if(d==lim){
 for(int l=0;l<48;l++){
  auto& p=P[l];auto& t=T[l];R y{};
  auto site=[&](int i){int j=t[i];for(int z=0;z<power;z++)j=x[p[j]];return j;};
  for(int i=24;i<36;i++)y[i]=site(i);
  int e=heads[edge(y)];if(!e)continue;
  for(int i=0;i<60;i++)y[i]=site(i);
  while(e){
   auto& a=tab[e-1];auto& g=goals[a.k];
   if(d*power+a.u.size()+a.v.size()<=23){
    auto z=S;
    for(char b:a.u)z=mul(z,m[digits.find(b)]);
    z=mul(z,y);for(char b:a.v)z=mul(z,m[digits.find(b)]);
    if(z==g.x){
     string v=path(w);cout<<g.i<<" "<<g.g<<" "<<a.u;
     for(int i=0;i<power;i++){cout<<v;for(char& c:v)c=digits[ren[l][digits.find(c)]];}
     cout<<a.v<<endl;
    }
   }
   e=a.next;
  }
 }return;}
 for(int j=0;j<16;j++)if(ok[w&15][j]){
  if(d==1){bool skip=false;for(auto& a:ren)if(a[0]==0&&a[j]<j)skip=true;if(skip)continue;}
  dfs(mul(x,m[j]),w*16+j,d+1);
 }
}
int main(){
 id=read();S=read();for(auto& r:m)r=read();for(auto& r:ok)for(int& i:r)cin>>i;
 for(int i=0;i<48;i++){P[i]=read();for(int& j:ren[i])cin>>j;}
 int n;cin>>n;while(n--){int a,b;cin>>a>>b;goals.push_back({read(),a,b});}
 init();cerr<<"table "<<tab.size()<<endl;
 for(power=7;power>=3;power--){
  lim=23/power;
  for(int i=0;i<48;i++){T[i]=id;for(int j=0;j<power;j++)T[i]=mul(T[i],inv(P[i]));}
  dfs(m[0],16,1);cerr<<"power "<<power<<endl;
 }
}
