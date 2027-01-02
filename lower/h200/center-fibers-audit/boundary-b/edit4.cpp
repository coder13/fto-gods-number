// Meet at the last changed turn. Input and independent replay are in edit4.py.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Hash{size_t operator()(const P& x)const{
 uint64_t h=1469598103934665603ULL;
 for(auto v:x)h=(h^v)*1099511628211ULL;
 return h;
}};
P mv[16],root;
P act(const P&x,const P&p){P y;for(int i=0;i<60;i++)y[i]=x[p[i]];return y;}
void read(P&x){for(auto&v:x){int n;cin>>n;assert(n>=0&&n<60);v=n;}}
struct Target{P x;int id,g;};
struct Match{int id,g,m;};
vector<Target> targets;
array<int,21> orig,word;
bool found[6]={};
int remainingTargets=0;
using Table=unordered_map<P,vector<Match>,Hash>;
void walk(int i,int last,int changed,const P&state,const Table&table){
 if(remainingTargets==0)return;
 if(i==last){
  auto it=table.find(state);if(it==table.end())return;
  for(auto m:it->second)if(!found[m.id]){
   found[m.id]=true;remainingTargets--;word[last]=m.m;
   for(int j=last+1;j<21;j++)word[j]=orig[j];
   cout<<m.id<<" "<<m.g<<" ";
   for(auto v:word)cout<<"0123456789abcdef"[v];
   cout<<endl;
  }
  return;
 }
 word[i]=orig[i];walk(i+1,last,changed,act(state,mv[orig[i]]),table);
 if(changed<3)for(int m=0;m<16;m++)if(m!=orig[i]){
  word[i]=m;walk(i+1,last,changed+1,act(state,mv[m]),table);
 }
}
int main(){
 for(auto &m:mv)read(m);read(root);
 for(auto &m:orig){cin>>m;assert(m>=0&&m<16);}
 int n;cin>>n;assert(n>=0&&n<=6*576);
 for(int i=0;i<n;i++){Target t;cin>>t.id>>t.g;assert(t.id>=0&&t.id<6);read(t.x);targets.push_back(t);}
 for(int i=0;i<6;i++){bool any=false;for(auto&t:targets)any|=t.id==i;if(any)remainingTargets++;}
 for(int last=0;last<21&&remainingTargets;last++){
  Table tab;tab.reserve(targets.size()*16);
  for(auto&t:targets)if(!found[t.id]){
   P y=t.x;
   for(int j=20;j>last;j--)y=act(y,mv[orig[j]^8]);
   for(int m=0;m<16;m++)if(m!=orig[last])tab[act(y,mv[m^8])].push_back({t.id,t.g,m});
  }
  walk(0,last,0,root,tab);
 }
}
