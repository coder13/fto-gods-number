// Enumerate distinct labelled 60-site permutations up to radius six.
// Input: sixteen move permutations, followed by the safe local allow matrix.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
struct Row{P p;uint8_t d;};
P moves[16];uint8_t allow[256];uint64_t generated[7]{};
vector<Row> rows;
void visit(const P& p,int d,int last){
 rows.push_back({p,uint8_t(d)});generated[d]++;
 if(d==6)return;
 for(int m=0;m<16;m++)if(last<0||allow[16*last+m]){
  P q;for(int i=0;i<60;i++)q[i]=p[moves[m][i]];
  visit(q,d+1,m);
 }
}
int main(){
 for(auto& m:moves)for(auto& x:m){int v;if(!(cin>>v))return 2;x=v;}
 for(auto& x:allow){int v;if(!(cin>>v))return 2;x=v;}
 P id;for(int i=0;i<60;i++)id[i]=i;
 rows.reserve(6500000);visit(id,0,-1);
 sort(rows.begin(),rows.end(),[](const Row& a,const Row& b){
  return a.p!=b.p?a.p<b.p:a.d<b.d;});
 uint64_t unique[7]{};P prev{};bool first=true;
 for(auto& r:rows)if(first||r.p!=prev){unique[r.d]++;prev=r.p;first=false;}
 cout<<"{\"trace_words\":[";
 for(int i=0;i<=6;i++){if(i)cout<<",";cout<<generated[i];}
 cout<<"],\"distinct_actions_by_distance\":[";
 for(int i=0;i<=6;i++){if(i)cout<<",";cout<<unique[i];}
 cout<<"]}\n";
}
