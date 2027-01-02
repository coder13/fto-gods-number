// Optimistic supply to selected partitions. Only the middle is locally
// normalized. Count products with multiplicity, not distinct puzzle states.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using Big=unsigned __int128;
constexpr int N=15400,L=12,D=20,BUD=21;
using Hist=array<U,L>;
using Costs=array<Big,L>;
using Perm=array<int,12>;
using Part=array<int,4>;
U key(Part p){sort(p.begin(),p.end());return U(p[0])|(U(p[1])<<12)|(U(p[2])<<24)|(U(p[3])<<36);}
void printbig(Big x){if(x>=10)printbig(x/10);cout<<char('0'+x%10);}
int main(){
 vector<Part> parts(N);unordered_map<U,int> ix;
 for(int i=0;i<N;i++){for(auto &v:parts[i])cin>>v;if(!ix.emplace(key(parts[i]),i).second)return 2;}
 vector<array<int,16>> go(N);
 for(auto &row:go)for(auto &v:row){cin>>v;if(v<0||v>=N)return 2;}
 int root;cin>>root;
 struct Item{Perm p;Hist h;};
 vector<Item> groups[2];
 for(auto &group:groups){
  int n;cin>>n;group.resize(n);
  for(auto &g:group){for(auto &v:g.p)cin>>v;for(auto &v:g.h)cin>>v;}
 }
 int count;cin>>count;vector<int> targets(count);for(auto &v:targets)cin>>v;
 auto image=[](Part p,const Perm &q){
  for(int &t:p){int z=0;for(int j=0;j<12;j++)if(t>>j&1)z|=1<<q[j];t=z;}
  return p;
 };
 auto inverse=[](const Perm &p){Perm q;for(int i=0;i<12;i++)q[p[i]]=i;return q;};
 // Absorb leading turns from the first subgroup and trailing turns
 // from the last subgroup. Minimize the remaining middle length, then
 // shortlex its spelling. Nonempty middles start outside the first side and
 // end outside the last side. Opposite faces commute. Adjacent
 // equal faces and descending adjacent opposites can be eliminated.
 int opp[8]={7,6,3,2,5,4,1,0};
 int which[8]={0,0,0,1,1,0,1,1};
 vector<Big> increments(D+1);
 const int probes[]={14,15,16,20};
 vector<vector<Big>> individual(D+1,vector<Big>(count));
 for(int side=0;side<2;side++)for(int endside=0;endside<2;endside++){
  vector<Costs> prefix(N);
  for(auto &g:groups[side]){
   int z=ix.at(key(image(parts[root],inverse(g.p))));
   for(int i=0;i<L;i++)prefix[z][i]+=g.h[i];
  }
  vector<Hist> suffix(N);
  for(int target:targets)for(auto &g:groups[endside]){
   int z=ix.at(key(image(parts[target],g.p)));
   for(int i=0;i<L;i++)suffix[z][i]+=g.h[i];
  }
  for(auto &row:suffix)for(int i=1;i<L;i++)row[i]+=row[i-1];
  // Evaluate directly by prefix cost, avoiding any dependence on last face.
  auto value=[&](const vector<Costs>& totals,int d){
   Big v=0;
   for(int z=0;z<N;z++)for(int i=0;i<L;i++){
    int j=BUD-d-i;
    if(j>=0)v+=totals[z][i]*suffix[z][min(j,L-1)];
   }
   return v;
  };
  using Used=array<Big,BUD+1>;
  vector<Used> used(N);
  auto record=[&](const vector<Costs>& a,int d){
   for(int z=0;z<N;z++)for(int i=0;i<L && i+d<=BUD;i++)
    used[z][i+d]+=a[z][i];
  };
  record(prefix,0);
  increments[0]+=value(prefix,0);
  using Last=array<Costs,8>;
  vector<Last> last(N),nxt(N);
  vector<Costs> totals(N),nt(N);
  for(int x=0;x<N;x++)for(int m=0;m<16;m++){
   if(which[m%8]==side)continue;
   int y=go[x][m];
   for(int i=0;i<L;i++){last[y][m%8][i]+=prefix[x][i];totals[y][i]+=prefix[x][i];}
  }
  for(int d=1;d<=D;d++){
   vector<Costs> finished(N);
   for(int x=0;x<N;x++)for(int f=0;f<8;f++)if(which[f]!=endside)
    for(int i=0;i<L;i++)finished[x][i]+=last[x][f][i];
   increments[d]+=value(finished,d);
   record(finished,d);
   bool probe=false;for(int p:probes)if(d==p)probe=true;
   if(probe){
    vector<Used> cumulative=used;
    for(auto &row:cumulative)for(int i=1;i<=BUD;i++)row[i]+=row[i-1];
    for(int t=0;t<count;t++)for(auto &g:groups[endside]){
     int z=ix.at(key(image(parts[targets[t]],g.p)));
     for(int j=0;j<L && j<=BUD;j++)individual[d][t]+=cumulative[z][BUD-j]*g.h[j];
    }
   }
   if(d==D)break;
   fill(nxt.begin(),nxt.end(),Last{});fill(nt.begin(),nt.end(),Costs{});
   for(int x=0;x<N;x++)for(int m=0;m<16;m++){
    int f=m%8,o=opp[f],y=go[x][m];
    for(int i=0;i<L;i++){
     Big v=totals[x][i]-last[x][f][i];
     if(o>f)v-=last[x][o][i];
     nxt[y][f][i]+=v;nt[y][i]+=v;
    }
   }
   last.swap(nxt);totals.swap(nt);
  }

 }
 Big cum=0;
 for(int d=0;d<=D;d++){
  cum+=increments[d];cout<<"D "<<d<<" ";printbig(cum);cout<<"\n";
 }
 for(int d:probes){
  Big check=0;for(int t=0;t<count;t++){
   check+=individual[d][t];cout<<"T "<<d<<" "<<targets[t]<<" ";printbig(individual[d][t]);cout<<"\n";
  }
  Big expected=0;for(int i=0;i<=d;i++)expected+=increments[i];
  if(check!=expected)return 3;
 }
}
