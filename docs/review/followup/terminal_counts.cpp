// Count arbitrary axis-normal heads followed by a final checkerboard action.
// For priced bounds use the maximum number of heads landing on any palette.
// Input is the frozen 60-site model exported in upper-here. Compile with assertions.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#include <numeric>
using namespace std;
using Z=__int128_t;using V=vector<Z>;
const int N=369600,H=933120;
using X=array<int,12>;using P=array<int,60>;
template<class A>void rd(A& x){for(auto& v:x)assert(cin>>v);}
string dec(Z a){assert(a>=0);return a>9?dec(a/10)+char(48+a%10):string(1,char(48+a));}
int key(X a){int k=0;for(int v:a)k=4*k+v;return k;}
#include "terminal_prices.hpp"
int main(int argc,char**argv){
 assert(argc==2||argc==3);bool prices=argc==3;int nframes=stoi(argv[1]);assert(nframes==1||nframes==12);
 P mv[16],goal[12];for(auto& p:mv)rd(p);for(auto& p:goal)rd(p);
 int faces[2][4];for(auto& r:faces)rd(r);
 X sites;rd(sites);array<int,120> sym;
 int board[8]={};for(int i:faces[1])board[i]=1;
 for(int i=0;i<576;i++){
   rd(sym);P rev{};for(int j=0;j<60;j++)rev[sym[j]]=j;
   int swap=-1;
   for(int j=0;j<16;j++){
     P u{};for(int k=0;k<60;k++)u[k]=rev[mv[j][sym[k]]];
     int h=find(mv,mv+16,u)-mv;assert(h<16);
     int flip=board[j%8]^board[h%8];if(swap<0)swap=flip;assert(swap==flip);}
   for(auto& a:goal){P b{};for(int j=0;j<60;j++)b[j]=sym[60+a[sym[j]]];
     assert(find(goal,goal+12,b)!=goal+12);}
 }
 X targets[24];for(auto& r:targets)rd(r);
 X color; for(int j=0;j<12;j++)color[j]=goal[0][sites[j]];sort(color.begin(),color.end());
 auto encode=[&](X x){for(int& i:x){auto v=find(color.begin(),color.end(),i);assert(v!=color.end());i=(v-color.begin())/3;}return x;};
 X loc[16];for(int m=0;m<16;m++)for(int j=0;j<12;j++){
    loc[m][j]=find(sites.begin(),sites.end(),mv[m][sites[j]])-sites.begin();
    assert(loc[m][j]<12);}
 for(int m=0;m<16;m++)for(int j=0;j<12;j++)
    assert(loc[m][loc[m][j]]==loc[m^8][j] && loc[m][loc[m^8][j]]==j);
 vector<int> rank(1<<24,-1);vector<X> all;X x=encode(color);
 do{rank[key(x)]=all.size();all.push_back(x);}while(next_permutation(x.begin(),x.end()));
 assert(all.size()==N);
 vector<array<int,16>> adj(N);
 for(int i=0;i<N;i++)for(int m=0;m<16;m++){
   for(int j=0;j<12;j++)x[j]=all[i][loc[m][j]];
   adj[i][m]=rank[key(x)];assert(adj[i][m]>=0);}
 vector<vector<int>> orbs;int split=0;
 for(auto& ff:faces){
    vector<int> seen(N);int n=0;
    for(int i=0;i<N;i++)if(!seen[i]){
        vector<int> q={i};seen[i]=1;
        for(size_t a=0;a<q.size();a++)for(int m:ff){
            int v=adj[q[a]][m];if(!seen[v]){seen[v]=1;q.push_back(v);}}
        assert(H%q.size()==0);orbs.push_back(std::move(q));n++;}
    if(!split)split=orbs.size();cerr<<"orbit count "<<n<<"\n";}
 V start(N);
 for(int g=0;g<nframes;g++){
   for(int j=0;j<12;j++)x[j]=goal[g][sites[j]];
   int i=rank[key(encode(x))];assert(i>=0);start[i]++;
 }
 int ids[24];for(int j=0;j<24;j++){ids[j]=rank[key(encode(targets[j]))];assert(ids[j]>=0);}
 vector<TerminalPrices> price;
 if(prices)for(auto& f:faces)price.emplace_back(mv,f,sites);
 if(prices)cout<<"tail,head_cost,tail_cost";else cout<<"tail,head_cap,max_heads_exact_cost,all_palette_max";for(int j=0;j<24;j++)cout<<",slice"<<j;cout<<"\n";
 // Each axis consists of one face from each board. A syllable uses either one or both.
 int opposite[4];
 for(int m=0;m<8;m++)for(int k=0;k<60;k++)
    assert(mv[m][mv[m][k]]==mv[m+8][k] && mv[m][mv[m+8][k]]==k);
 for(int a=0;a<4;a++){
   int x=faces[0][a],n=0;
   for(int y:faces[1]){
     bool commute=true;for(int k=0;k<60;k++)if(mv[x][mv[y][k]]!=mv[y][mv[x][k]])commute=false;
     if(commute){opposite[a]=y;n++;}}
   assert(n==1);}
 for(int a=0;a<4;a++)for(int b=0;b<a;b++)assert(opposite[a]!=opposite[b]);
 auto applyBoard=[&](int h,V& v){
    for(int j=h?split:0;j<(h?(int)orbs.size():split);j++){
      auto& q=orbs[j];Z t=0;for(int i:q)t+=v[i];t*=H/q.size();for(int i:q)v[i]=t;}
 };
 V prev=start,old(N),tally[2]={V(N),V(N)};
 vector<V> last(4,V(N)),prior(4,V(N));
 Z regular[18]={1,16,208},adjacent[18]={1,8};
 for(int n=2;n<=17;n++){if(n>2)regular[n]=12*(regular[n-1]+regular[n-2]);adjacent[n]=6*regular[n-1];}
 for(int n=0;n<=17;n++){
   V edge[2]={V(N),V(N)};
   if(n==0)edge[0]=edge[1]=start;
   else{
     V next(N);
     for(int a=0;a<4;a++){
       int x=faces[0][a],y=opposite[a];V now(N);
       for(int i=0;i<N;i++){
         auto& r=adj[i];
         auto single=[&](int j){return prev[j]-last[a][j];};
         Z xx=single(r[x])+single(r[x+8]),yy=single(r[y])+single(r[y+8]);
         edge[1][i]+=xx;edge[0][i]+=yy;
         Z count=xx+yy;
         for(int j:{r[x],r[x+8]})for(int k:{adj[j][y],adj[j][y+8]})count+=old[k]-prior[a][k];
         assert(count>=0);now[i]=count;next[i]+=count;
       }
       prior[a].swap(last[a]);last[a].swap(now);
     }
     old.swap(prev);prev.swap(next);
   }
   assert(accumulate(prev.begin(),prev.end(),Z(0))==nframes*regular[n]);
   for(int h=0;h<2;h++){
     assert(accumulate(edge[h].begin(),edge[h].end(),Z(0))==nframes*adjacent[n]);
     Z peak=*max_element(edge[h].begin(),edge[h].end());
     array<array<Z,12>,24> weights;
     if(prices)for(int i=0;i<24;i++)weights[i]=price[h].count(all[ids[i]],edge[h],rank);
     applyBoard(h,edge[h]);
     if(prices){
       for(int i=0;i<24;i++)assert(accumulate(weights[i].begin(),weights[i].end(),Z(0))==edge[h][ids[i]]);
       for(int d=0;d<=11;d++){
         cout<<(h?"B":"A")<<","<<n<<","<<d;
         for(int i=0;i<24;i++)cout<<","<<dec(weights[i][d]);cout<<"\n";
       }
       continue;
     }
     assert(accumulate(edge[h].begin(),edge[h].end(),Z(0))==nframes*adjacent[n]*H);
     for(int i=0;i<N;i++)tally[h][i]+=edge[h][i];
     cout<<(h?"B":"A")<<","<<n<<","<<dec(peak)<<","<<dec(*max_element(tally[h].begin(),tally[h].end()));
     for(int i:ids)cout<<","<<dec(tally[h][i]);cout<<"\n";
   }
 }
}
