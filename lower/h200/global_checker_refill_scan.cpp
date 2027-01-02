// Read a projected join once. Test every eligible product, including screen rejects.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <chrono>
#include <string>
#include <cassert>
using namespace std;
using State=array<unsigned char,60>;
template<class T> void getraw(T &x){cin.read((char*)&x,sizeof x);assert(cin);}
int num(){int x;getraw(x);return x;}
struct Query{State cut;int i,limit,oldA,need;};
struct Alt{State perm;int n,weight;};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 vector<int> row(1<<24,-1);
 for(int i=0;i<369600;i++){int k=num();assert(k>=0&&k<(1<<24));row[k]=i;}
 unordered_map<string_view,int> rank;
 vector<array<char,24>> corners(11520);
 for(int i=0;i<11520;i++){getraw(corners[i]);rank.emplace(string_view(corners[i].data(),24),i);}
 assert(rank.size()==11520);
 vector<uint32_t> off(369601);vector<uint16_t> holes(7766426);
 cin.read((char*)off.data(),4*off.size());cin.read((char*)holes.data(),2*holes.size());
 assert(cin&&off.back()==holes.size());
 const int active[]={36,37,38,39,40,41,42,43,44,51,52,53};
 int groups=num(),depth=num();long long count[2]={},hits[2]={};
 State moves[16];for(auto& m:moves)getraw(m);
 double elapsed=0;
 for(int g=0;g<groups;g++){
   vector<Query> jobs(num());vector<Alt> alts(num());
   for(auto& j:jobs){getraw(j.cut);j.i=num();j.limit=num();j.oldA=num();j.need=num();}
   for(auto& a:alts){
     unsigned char n;getraw(n);assert(n<=depth);a.n=n;a.weight=0;
     for(int k=0;k<60;k++)a.perm[k]=k;
     for(int i=0;i<n;i++){
       unsigned char m;getraw(m);assert(m<16);
       a.weight+=(m%8<3||m%8==5);
       for(auto& k:a.perm)k=moves[m^8][k];
     }
   }
   auto start=chrono::steady_clock::now();
   for(int h=0;h<alts.size();h++){
     auto& a=alts[h];
     for(int l=0;l<jobs.size();l++){
       auto& j=jobs[l];
       if(a.n>j.limit||max(a.n,j.i)<depth||!(j.oldA+a.weight))continue;
       int keep=((j.need&255)<=a.weight && (j.need&(256<<a.n)));count[keep]++;
       int k=0;for(int i:active){int v=j.cut[a.perm[i]]-36;k=4*k+(v==5?3:v);}
       int r=row.at(k);assert(r>=0);
       char c[24];for(int i=0;i<24;i++)c[i]=j.cut[a.perm[i]];
       int id=rank.at(string_view(c,24));
       if(binary_search(holes.begin()+off[r],holes.begin()+off[r+1],id)){
         hits[keep]++;cout<<g<<' '<<h<<' '<<l<<' '<<keep<<'\n';
       }
     }
   }
   elapsed+=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 }
 cerr<<count[0]<<" "<<count[1]<<" "<<hits[0]<<" "<<hits[1]<<" "<<elapsed<<"\n";
}
