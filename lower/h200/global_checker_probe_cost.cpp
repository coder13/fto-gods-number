// Count joins without expanding any concrete palette products.
#define main full_join_main
#include "global_checker_complete3.cpp"
#undef main
using Hist=vector<pair<int,int>>;
Hist hist[81][5];
void countProbe(int omitted,int i,int lo,int remain,long long ways){
    if(i>last){
        int n=0;
        for(auto [d,k]:hist[t[omitted]][block[omitted]])
            if(d>=lo && d<=remain)n+=k;
        if(n){products+=ways*n;probes+=ways;}
        return;
    }
    if(i==omitted){countProbe(omitted,i+1,lo,remain,ways);return;}
    for(auto [d,k]:hist[t[i]][block[i]]){
        int need=max(lo,d+(i<omitted));
        if(need+d>remain)break;
        countProbe(omitted,i+1,need,remain-d,ways*k);
    }
}
int main(){
    setup();readp(goal);
    for(int i=0;i<81;i++)for(int j=0;j<5;j++){
        auto& h=hist[i][j];
        for(int x:pool[i][j]){
            if(h.empty()||h.back().first!=dist(x))h.emplace_back(dist(x),0);
            h.back().second++;
        }
        check(!h.empty());
    }
    int zero=0,n=0;
    while(cin>>job>>limit>>last){
        check(last>=0&&last<=3);
        block[last]=4;readp(start);
        for(int i=0;i<last;i++)cin>>turn[i];
        for(int i=0;i<last;i++)cin>>block[i];
        int mincost=0;
        for(int i=0;i<=last;i++){cin>>t[i];mincost+=hist[t[i]][block[i]].front().first;}
        n++;if(mincost>limit){zero++;continue;}
        for(int i=0;i<=last;i++)countProbe(i,0,0,limit,1);
    }
    cerr<<products<<" "<<probes<<" 0 "<<n<<" "<<zero<<"\n";
    return 0;
}
