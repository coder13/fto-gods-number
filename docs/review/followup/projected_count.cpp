// For each edge coset and final relative corner, count the image union on the remaining 12 center colors.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <string>
using namespace std;
using U=uint64_t;
using X=array<unsigned char,12>;
struct Row{X v;int len;};
int main(){
 int n;cin>>n;assert(n>0);
 vector<pair<X,int>> parts(n);
 int ns=0;
 for(auto& [z,m]:parts){cin>>m;ns+=m;for(auto &b:z){int i;cin>>i;assert(i>=0&&i<=3);b=i;}}
 assert(ns==11520);
 vector<int> used(1<<24,-1);
 int stamp=0;U total[11]={};U old=~U(0);vector<Row> rows;long long cnt=0;
 auto flush=[&](){
   if(!rows.size())return;
   sort(rows.begin(),rows.end(),[](const Row&a,const Row&b){return a.len<b.len;});
   if(rows.size()==1){total[rows.front().len]+=ns;return;}
   for(auto &[z,m]:parts){
     ++stamp;assert(stamp>0);
     for(auto& r:rows){
       int key=0;
       for(int j:r.v)key=(key<<2)|z[j];
       if(used[key]!=stamp){used[key]=stamp;total[r.len]+=m;}
     }
   }
 };
 U k,p;string w;
 while(cin>>hex>>k>>p>>w){
    if(old!=k){flush();old=k;rows.clear();}
    Row r;r.len=w.size();assert(r.len<=10&&r.len>=5);
    for(int i=11;i>=0;i--){r.v[i]=p&15;assert(r.v[i]<12);p>>=4;}
    rows.push_back(r);cnt++;
 }
 flush();
 assert(cnt==236023);
 U running=0;
 for(int i=5;i<=10;i++){
    running+=total[i]*81;
    cout<<i<<" "<<total[i]*81<<" "<<running<<"\n";
 }
}
