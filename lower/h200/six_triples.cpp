// Positive-only weighted products of threefold-rotation macros.
#define main unused_pairs_main
#include "six_alternate.cpp"
#undef main
using Word=pair<R,string>;
vector<Word> atoms;
void prepare(){
 rows.reserve(6500000);
 visit(id,1,6);
 rows.clear(); rows.shrink_to_fit();
 for(int i:{2,3,10,11})best[m[i]]=string(1,digits[i]);
 best[id]="";
 auto copy=best;
 for(auto& [x,v]:copy){
  string s;
  for(auto c:v)s=digits[digits.find(c)^8]+s;
  auto y=inv(x);
  if(!best.count(y)||best[y].size()>s.size())best[y]=s;
 }
 // Remove products realizable at the same cost using shorter blocks.
 map<R,string> known;
 known[id]="";
 for(int d=1;d<=12;d++){
  for(auto& [x,v]:best)if(v.size()==d&&!known.count(x)){
    known[x]=v;atoms.push_back({x,v});
  }
  size_t n=known.size();
  for(auto& [x,v]:known)for(auto& [y,w]:atoms){
   int len=v.size()+w.size();
   if(len>d+1)break;
   if(len==d+1)known.emplace(mul(x,y),v+w);
  }
  cerr<<d<<" known "<<n<<" atoms "<<atoms.size()<<endl;
 }
}
#include <cstring>
struct Quick{
 size_t operator()(const R& x) const{
  L h=0;
  for(U i=0;i<56;i+=8){
    L word;memcpy(&word,&x[i],8);
    h=(h^word)*0x9e3779b97f4a7c15ULL;
  }
  return h^(h>>31);
 }
};
unordered_map<R,Target,Quick> targetSet;
unordered_map<R,unsigned char,Quick> seen;
vector<Word> turns;
map<int,pair<int,string>> hits;
L tested=0;
char pathBuffer[32];
void walk(const R& x,int d,bool tail){
 if(d<=18&&!tail){
  auto [it,added]=seen.emplace(x,d);
  if(!added){
   if(it->second<=d)return;
   it->second=d;
  }
 }
 ++tested;
 auto it=targetSet.find(x);
 if(it!=targetSet.end()){
  auto t=it->second;
  if(!hits.count(t.i)||hits[t.i].second.size()>d)hits[t.i]={t.g,string(pathBuffer,d)};
 }
 for(auto& [r,w]:turns){
  int n=d+w.size();
  if(n>23)break;
  if(tail&&w.size()<=2)continue;
  memcpy(pathBuffer+d,w.data(),w.size());
  walk(mul(x,r),n,w.size()<=2);
 }
}
int main(){
 id=read();for(auto& a:m)a=read();for(auto& a:ok)for(int& b:a)cin>>b;p=read();
 R c=read(),solved=read();
 prepare();
 for(auto& [x,w]:atoms)turns.push_back({x,w});
 for(int i:{2,10})for(int j:{3,11})turns.push_back({mul(m[i],m[j]),string(1,digits[i])+digits[j]});
 sort(turns.begin(),turns.end(),[](auto& a,auto& b){return make_pair(a.second.size(),a.second)<make_pair(b.second.size(),b.second);});
 R pos[576],col[576];for(int j=0;j<576;j++){pos[j]=read();col[j]=read();}
 for(int i=0;i<11876;i++){
  auto x=read();
  for(int g=0;g<576;g++){
   auto y=mul(col[g],mul(x,pos[g]));
   bool good=true;
   for(int k=24;k<36;k++)if(c[y[p[k]]]!=y[k]){good=false;break;}
   if(good&&mul(c,mul(y,p))==y)targetSet.emplace(y,Target{i,g});
  }
 }
 cerr<<"target images "<<targetSet.size()<<endl;
 walk(solved,0,false);
 cerr<<"visits "<<tested<<" seen "<<seen.size()<<" hits "<<hits.size()<<endl;
 for(auto& [i,a]:hits)cout<<i<<" "<<a.first<<" "<<a.second<<endl;
}
