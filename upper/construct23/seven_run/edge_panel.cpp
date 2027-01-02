// Generate legal random-walk completions conditioned on three edge orbits.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <unordered_map>
#include <vector>
using namespace std;
using Edge=array<unsigned char,12>;
using Key=uint64_t;
Key pack(const Edge& e){Key k=0;for(int i=0;i<12;i++)k|=Key(e[i])<<(4*i);return k;}
int main(){
 Edge moves[16],id;for(int i=0;i<12;i++)id[i]=i;
 for(auto& m:moves)for(auto& x:m){int a;cin>>a;x=a;}
 int n;cin>>n;unordered_map<Key,int> wanted;
 for(int i=0;i<n;i++){int cls;Edge e;cin>>cls;for(auto& x:e){int a;cin>>a;x=a;}assert(wanted.emplace(pack(e),cls).second);}
 assert(cin);mt19937_64 rng(20270101);int counts[3]={};uint64_t steps=0;
 while(steps<300000000){
  Edge e=id;vector<int>w;
  for(int d=0;d<50;d++){
   int m;do{m=rng()%16;}while(!w.empty()&&m%8==w.back()%8);
   w.push_back(m);Edge q;for(int i=0;i<12;i++)q[i]=e[moves[m][i]];e=q;++steps;
   if(d<29)continue;
   auto it=wanted.find(pack(e));
   if(it==wanted.end()||counts[it->second]>=4)continue;
   int c=it->second;++counts[c];cout<<c<<" ";
   for(int a:w)cout<<"0123456789abcdef"[a];cout<<"\n"<<flush;
   break;
  }
  if(counts[0]==4&&counts[1]==4&&counts[2]==4)break;
 }
 cerr<<"steps "<<steps<<" counts "<<counts[0]<<" "<<counts[1]<<" "<<counts[2]<<"\n";
}
