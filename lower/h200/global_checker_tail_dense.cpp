// Independent dense key for T\A12. Four disjoint triples, cyclic order
// on each triple. No hash equality, and no normalization of stored paths.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using E=array<uint8_t,12>;
int main(int argc,char**){
    E move[16],triple{},phase{};
    for(auto &m:move)for(auto &x:m){int i;if(!(cin>>i)||i<0||i>=12)return 1;x=i;}
    int g=0;
    for(int f:{3,4,6,7}){
        int x=0;while(x<12&&move[f][x]==x)++x;
        assert(x<12);
        for(int j=0;j<3;j++){triple[x]=g;phase[x]=j;x=move[f][x];}
        ++g;
    }
    // Base-4 digits count consumed labels. Rank the triple sequence
    // lexicographically by counting all completions of smaller choices.
    int ways[256]={},skip[256][4]={};
    ways[255]=1;
    for(int s=254;s>=0;--s)for(int t=0;t<4;t++){
        skip[s][t]=ways[s];
        if(((s>>(2*t))&3)<3)ways[s]+=ways[s+(1<<(2*t))];
    }
    assert(ways[0]==369600);
    auto rank=[&](const E &e){
        int s=0,r=0,bits=0,first[4]={};
        for(int x:e){
            int t=triple[x],n=(s>>(2*t))&3;
            r+=skip[s][t];s+=1<<(2*t);
            if(!n)first[t]=phase[x];
            if(n==1 && (phase[x]+3-first[t])%3==1)bits|=1<<t;
        }
        return 16*r+bits;
    };
    // Optional per-depth prices for the 24 paired first-two-turn cosets.
    bool paired=argc>1;
    int bit[256]={},price[24][11]={};
    if(paired)for(int i=0;i<24;i++){
        int b;cin>>b;assert(cin && b>=0 && b<256 && !bit[b]);
        bit[b]=1<<i;
        for(int &x:price[i]){cin>>x;assert(cin && x>=0);}
    }
    int extra[16][11]={};
    if(argc>2)for(auto &line:extra)for(int &x:line){cin>>x;assert(cin && x>=0);}
    struct Row{E e;int key;};
    vector<Row> cur,next;
    vector<uint8_t> dist(16*ways[0],255);
    vector<uint32_t> paths(dist.size());
    vector<uint32_t> masks(paired?dist.size():0);
    vector<uint8_t> first(paired?dist.size():0);
    E id={0,1,2,3,4,5,6,7,8,9,10,11};
    cur.push_back({id,rank(id)});dist[rank(id)]=0;paths[rank(id)]=1;
    int total=0;
    for(int d=0;!cur.empty();++d){
        map<uint32_t,int> hist;
        for(auto &row:cur)hist[paths[row.key]]++;
        for(auto [n,f]:hist)cout<<d<<"\t"<<n<<"\t"<<f<<"\n";
        if(paired && d>=2 && d<=10){
            int fixed=0,flex=0;
            long long fixedGain=0,bestGain=0;
            for(auto &row:cur){
                unsigned mask=masks[row.key],chosen=bit[first[row.key]];
                assert((mask&chosen)==chosen);
                if(chosen){fixed++;fixedGain+=price[__builtin_ctz(chosen)][d];}
                if(mask)flex++;
                int best=0;
                while(mask){
                    best=max(best,price[__builtin_ctz(mask)][d]);
                    mask&=mask-1;
                }
                bestGain+=best;
            }
            cerr<<d<<" "<<fixed<<" "<<fixedGain<<" "<<flex<<" "<<bestGain<<"\n";
        }
        if(argc>2 && d>=1 && d<=8){
            long long gain=0;
            int recovered=0;
            for(auto &row:cur)if(!masks[row.key]){
                int i=d==1?first[row.key]:first[row.key]/16;
                if(extra[i][d]>0)recovered++;
                gain+=extra[i][d];
            }
            cerr<<"extra "<<d<<" "<<recovered<<" "<<gain<<"\n";
        }
        total+=cur.size();
        if(total==2956800)break;
        next.clear();
        for(auto &row:cur)for(auto &m:move){
            E e;for(int j=0;j<12;j++)e[j]=row.e[m[j]];
            int k=rank(e);
            if(dist[k]==255){dist[k]=d+1;next.push_back({e,k});
                if(paired){
                    int i=int(&m-move);
                    first[k]=d==0?i:(d==1?16*first[row.key]+i:first[row.key]);
                }}
            if(dist[k]==d+1){
                assert(UINT32_MAX-paths[k]>=paths[row.key]);
                paths[k]+=paths[row.key];
                if(paired && d>=1)
                    masks[k]|=d==1?bit[first[k]]:masks[row.key];
            }
        }
        cur.swap(next);
    }
    assert(total==2956800);
}
