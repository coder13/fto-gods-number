// Count words with one arbitrary checkerboard action inserted at any split.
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
int main(){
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
 vector<vector<int>> orbs;
 for(auto& ff:faces){
    vector<int> seen(N);int n=0;
    for(int i=0;i<N;i++)if(!seen[i]){
        vector<int> q={i};seen[i]=1;
        for(size_t a=0;a<q.size();a++)for(int m:ff){
            int v=adj[q[a]][m];if(!seen[v]){seen[v]=1;q.push_back(v);}}
        assert(H%q.size()==0);orbs.push_back(std::move(q));n++;}
    cerr<<"orbit count "<<n<<"\n";}
 auto S=[&](const V& v){
    V res(N);for(auto& q:orbs){Z t=0;for(int i:q)t+=v[i];t*=H/q.size();for(int i:q)res[i]+=t;}return res;};
 auto M=[&](const V& v){
    V res(N);for(int i=0;i<N;i++){Z a=0;for(int j:adj[i])a+=v[j];res[i]=a;}return res;};
 V start(N);for(auto& g:goal){for(int j=0;j<12;j++)x[j]=g[sites[j]];int i=rank[key(encode(x))];assert(i>=0);start[i]++;}
 int ids[24];for(int j=0;j<24;j++){ids[j]=rank[key(encode(targets[j]))];assert(ids[j]>=0);}
 cout<<"model,outer_turns,all_palette_max";for(int j=0;j<24;j++)cout<<",slice"<<j;cout<<"\n";
 vector<V> reference;
 for(int reduce:{0,1}){
   V p=start,r(N),f(N),h(N),t(N),a(N),b(N),total(N);Z count[16]={1};
   for(int n=0;n<=15;n++){
     if(n>0)count[n]=count[n-1]*(n==1||!reduce?16:14);
     if(n>0){
       V u=M(p);if(reduce && n>=2)for(int i=0;i<N;i++)u[i]-=p[i]+(n==2?16:14)*r[i];
       r.swap(p);p.swap(u);}
     V cur=S(p);V y=M(f);
     for(int i=0;i<N;i++){
       if(reduce)y[i]+=-f[i]-14*h[i]+a[i]-2*b[i];
       y[i]+=cur[i];assert(p[i]>=0 && y[i]>=0);total[i]+=y[i];}
     Z terms=0;for(int j=0;j<=n;j++)terms+=count[j]*count[n-j];
     assert(accumulate(y.begin(),y.end(),Z(0))==12*2*H*terms);
     assert(accumulate(p.begin(),p.end(),Z(0))==12*count[n]);
     h.swap(f);f.swap(y);b.swap(a);a.swap(cur);
     if(reduce && n<=12)reference.push_back(total);
     cout<<(reduce?"reduced":"raw")<<","<<n<<","<<dec(*max_element(total.begin(),total.end()));
     for(int i:ids)cout<<","<<dec(total[i]);cout<<"\n";
   }
 }

 // Cross-check every palette through depth 12 with positive integer counts
 // by explicit last-face DP, independent of the compressed word recurrence.
 vector<V> left(8,V(N)),right(8,V(N));
 V a=start, b=S(start), total=b;
 assert(total==reference[0]);
 auto extend=[&](vector<V>& last,const V& counts){
    V sum(N);
    for(int j=0;j<8;j++){
        V tmp(N);
        for(int i=0;i<N;i++){
            auto x=adj[i][j],y=adj[i][j+8];
            tmp[i]=counts[x]-last[j][x]+counts[y]-last[j][y];
            assert(tmp[i]>=0);sum[i]+=tmp[i];
        }
        last[j].swap(tmp);
    }
    return sum;};
 for(int d=1;d<=12;d++){
    a=extend(left,a);
    b=extend(right,b);
    V added=S(a);
    for(int i=0;i<N;i++){b[i]+=added[i];total[i]+=b[i];}
    assert(total==reference[d]);
 }
 cerr<<"PASS explicit last-face DP, both checkerboards and all 369600 assignments through outer cost 12\n";
}
