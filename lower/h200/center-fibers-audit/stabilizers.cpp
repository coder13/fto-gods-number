#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using P=array<int,60>;
P parse(string s){assert(s.size()==120);P p;for(int i=0;i<60;i++)p[i]=stoi(s.substr(2*i,2),nullptr,16);return p;}
struct Choice{uint64_t code;array<int,8> count;};
int main(){
 ifstream model("model.txt");string s;P solved;
 for(int i=0;i<=16;i++){assert(bool(model>>s));if(i==16)solved=parse(s);}
 set<int> A={36,37,38,39,40,41,42,43,44,51,52,53};
 vector<int> colors;for(int i=36;i<60;i++)if(find(colors.begin(),colors.end(),solved[i])==colors.end())colors.push_back(solved[i]);
 sort(colors.begin(),colors.end());assert(colors.size()==8);
 auto allowed=[&](int i,int c){for(int j=36;j<60;j++)if((A.count(i)!=0)==(A.count(j)!=0)&&solved[j]==c)return true;return false;};
 auto digit=[&](int i,int c){int n=0;set<int> cs;for(int j=36;j<60;j++)if((A.count(i)!=0)==(A.count(j)!=0))cs.insert(solved[j]);
  assert(cs.count(c));for(int v:cs){if(v==c)return n;n++;}return -1;};
 vector<uint64_t> states;
 ifstream in("prime.txt");uint64_t expected;string ps,cs;int sub=0;
 while(in>>expected>>ps>>cs){
  P p=parse(ps),c=parse(cs),ci;for(int i=0;i<60;i++)ci[c[i]]=i;
  bool visited[60]={};vector<vector<Choice>> cycles;
  for(int i=36;i<60;i++)if(!visited[i]){
   vector<int> cycle;int j=i;
   do{assert(j>=36&&j<60&&!visited[j]);visited[j]=true;cycle.push_back(j);j=p[j];}while(j!=i);
   vector<Choice> opts;
   for(int color:colors){
    Choice z{};int v=color;bool ok=true;
    for(int k:cycle){
     if(!allowed(k,v)){ok=false;break;}
     int index=find(colors.begin(),colors.end(),v)-colors.begin();
     z.count[index]++;
     z.code|=uint64_t(digit(k,v))<<(2*(k-36));
     v=ci[v];
    }
    if(ok&&v==color&&*max_element(z.count.begin(),z.count.end())<=3)opts.push_back(z);
   }
   cycles.push_back(opts);
  }
  size_t start=states.size();array<int,8> cnt{};
  auto dfs=[&](auto&& self,int i,uint64_t code)->void{
   if(i==cycles.size()){for(int n:cnt)assert(n==3);states.push_back(code);return;}
   for(auto& z:cycles[i]){
    bool ok=true;for(int k=0;k<8;k++)if(cnt[k]+z.count[k]>3)ok=false;
    if(!ok)continue;
    for(int k=0;k<8;k++)cnt[k]+=z.count[k];
    self(self,i+1,code|z.code);
    for(int k=0;k<8;k++)cnt[k]-=z.count[k];
   }
  };
  dfs(dfs,0,0);
  assert(states.size()-start==expected);sub++;
 }
 assert(in.eof()&&sub==143);
 cout<<"prime subgroup fixed incidences "<<states.size()<<endl;
 sort(states.begin(),states.end());
 auto end=unique(states.begin(),states.end());
 uint64_t nonfree=end-states.begin(),total=136604160000ull,free=total-nonfree;
 assert(free%576==0);
 cout<<"nonfree named center pairs "<<nonfree<<endl;
 cout<<"free named center pairs "<<free<<endl;
 cout<<"free center orbits "<<free/576<<endl;
 cout<<"nonfree center orbits "<<237227020-free/576<<endl;
}
