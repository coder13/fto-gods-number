#pragma once
constexpr B opposite[8]={7,6,3,2,5,4,1,0};
constexpr B axisId[8]={0,1,2,2,3,3,1,0};
template<size_t n> bool ordered(const array<Link,n>& path){
    bool paired=false;
    for(U i=1;i<n;i++){
        Link prev=path[i-1];
        U face=prev.m&7,here=renameMove[prev.g][prev.m]&7,next=path[i].m&7;
        if(here==next)return false;
        if(next==opposite[here]){
            if(paired||face>opposite[face])return false;
            paired=true;
        }else paired=false;
    }
    return true;
}
// Independent recurrence. Separate counts for each final axis and
// allowed second face are enough to count one more canonical move.
struct DP{
    L n=0,axis[4]{},allowed[8]{};
};
void prunedCounts(vector<L>& builds,vector<L>& probes){
    vector<DP> prev(N);
    L base=accumulate(builds.begin(),builds.end(),L(0));
    for(U i=0;i<N;i++)prev[i].n=builds[i];
    constexpr L words[]={1,16,208,2688,34752};
    for(int d=1;d<=4;d++){
        vector<DP> curr(N);L sum=0;
        for(U f=0;f<N;f++){
            auto& b=curr[f];
            for(auto j:incoming[f]){
                auto& a=prev[j.from];
                U m=j.m&7,out=renameMove[j.g][j.m]&7;
                L single=a.n-a.axis[axisId[m]];
                L all=single+a.allowed[m];
                b.n+=all;b.axis[axisId[out]]+=all;
                if(m<opposite[m])b.allowed[opposite[out]]+=single;
            }
            sum+=b.n;
            if(d==3)builds[f]=b.n;
            if(d==4)probes[f]=b.n;
        }
        check(sum==base*words[d],"normal count");
        prev=std::move(curr);
    }
}
