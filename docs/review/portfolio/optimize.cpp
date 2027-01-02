// Weighted radius-two maximum coverage over side-partition orbits.
// Search is for good certificates only. No optimality claim.
#include <vector>
#include <iostream>
#include <array>
#include <random>
#include <algorithm>
#include <cmath>
using namespace std;
static const int N=698, M=15400;
int w[N],ct[N],base[12],u=0,f=M;
vector<int> a[N];
bool selected[N];
void add(int i){
    selected[i]=true;u+=w[i];
    for(int j:a[i])if(!ct[j]++) f-=w[j];
}
void drop(int i){
    selected[i]=false;u-=w[i];
    for(int j:a[i])if(!--ct[j]) f+=w[j];
}
int val(int u,int f){return u*(2*M-u)+f*f;}
int main(){
 for(auto &i:base)cin>>i;
 for(int i=0;i<N;i++){int n;cin>>w[i]>>n;a[i].resize(n);for(int &j:a[i])cin>>j;}
 mt19937 rng(555751);
 for(int k=4;k<=12;k++){
    vector<int> best;int bv=M*M,bf=0,bu=0;
    for(int r=0;r<35;r++){
        vector<int> now;
        while(now.size()<k){
            int x;
            do x=(r<4?base[rng()%12]:rng()%N);while(selected[x]);
            add(x);now.push_back(x);
        }
        double temp=1200000;
        for(int t=0;t<14000;t++){
            int i=rng()%k,old=now[i],x=rng()%N;
            if(selected[x])continue;
            int prev=val(u,f);
            drop(old);add(x);
            int cost=val(u,f);
            if(cost<=prev||double(rng())/rng.max()<exp((prev-cost)/temp))now[i]=x;
            else {drop(x);add(old);}
            temp*=.99945;
            if(val(u,f)<bv){bv=val(u,f);best=now;bf=f;bu=u;}
        }
        for(int x:now)drop(x);
    }
    sort(best.begin(),best.end());
    cout<<k<<" "<<bu<<" "<<bf<<" "<<bv<<" "<<100.*bv/(M*M);
    for(int j:best)cout<<" "<<j;
    cout<<endl;
 }
}
