// Minimize selected assignments plus assignments with <2 entrance actions.
#include <vector>
#include <iostream>
#include <array>
#include <random>
#include <algorithm>
#include <cmath>
#include <cassert>
using namespace std;
constexpr int N=698,M=15400;
struct Arc{int j,n,tag;};
int K,w[N],sizes[225],mirror[225],bins[225],tag[225],ct[N],xid[N],u=0,f=M,g=0;
bool selected[N];
vector<Arc> rev[N];
void count(int j,int z){
 if(!ct[j])f+=w[j]*z;
 else if(ct[j]==1 && xid[j]){g+=w[j]*z;bins[tag[xid[j]]]+=w[j]*z;}
}
void update(int i,int z){
 selected[i]=(z==1);u+=w[i]*z;
 for(auto [j,n,t]:rev[i]){
    count(j,-1);ct[j]+=z*n;xid[j]^=t;count(j,1);
 }
}
int value(){
 int both=0;
 for(int a=1;a<K;a++){assert(bins[a]%sizes[a]==0);both+=bins[a]/sizes[a]*bins[mirror[a]];}
 return u*(2*M-u)+f*f+2*f*g+both;
}
int main(){
 cin>>K;
 for(int a=0;a<K;a++)cin>>sizes[a];
 for(int a=0;a<K;a++)cin>>mirror[a];
 for(int j=0;j<N;j++){
    cin>>w[j];int c[N]={},t[N]={};
    for(int k=0;k<225;k++){int r;cin>>r;c[r]++;t[r]^=k;}
    for(int i=0;i<N;i++)if(c[i])rev[i].push_back({j,c[i],t[i]});
 }
 for(int &a:tag)cin>>a;
 mt19937 rng(91258);
 for(int k=9;k<=17;k++){
    vector<int> best;int bv=M*M;
    for(int r=0;r<18;r++){
        vector<int> now;
        while(now.size()<k){
            int x;
            do x=rng()%N;while(selected[x]||x==689||x==663);
            update(x,1);now.push_back(x);
        }
        double temp=800000;
        for(int t=0;t<16000;t++){
            int i=rng()%k,old=now[i],x=rng()%N;
            if(selected[x]||x==689||x==663)continue;
            int prev=value();
            update(old,-1);update(x,1);int cost=value();
            if(cost<=prev||double(rng())/rng.max()<exp((prev-cost)/temp))now[i]=x;
            else {update(x,-1);update(old,1);}
            temp*=.99950;
            if(value()<bv){bv=value();best=now;}
        }
        for(int x:now)update(x,-1);
    }
    sort(best.begin(),best.end());
    cout<<bv;
    for(int j:best)cout<<" "<<j;
    cout<<endl;
 }
}
