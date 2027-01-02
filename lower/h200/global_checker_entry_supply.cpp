// Count locally normalized words on one balanced 12-site centre palette.
// Input: move permutations, allowed adjacent pairs, initial palette.
// Output: binary (key, cumulative counts through 10, 12, 13, 14, 15).
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
int main(int argc,char**) {
    int p[16][12], allow[16][16], start[12];
    for(auto &r:p) for(int &v:r) if(!(cin>>v)) return 1;
    for(auto &r:allow) for(int &v:r) if(!(cin>>v)) return 1;
    for(int &v:start) if(!(cin>>v)) return 1;
    auto pack=[](const int *x) {uint32_t v=0;for(int i=0;i<12;i++)v|=uint32_t(x[i])<<(2*i);return v;};
    vector<uint32_t> keys;
    array<int,12> x={0,0,0,1,1,1,2,2,2,3,3,3};
    do {keys.push_back(pack(x.data()));} while(next_permutation(x.begin(),x.end()));
    const int N=keys.size();
    if(N!=369600) return 2;
    unordered_map<uint32_t,int> index;
    for(int i=0;i<N;i++) index.emplace(keys[i],i);
    vector<array<int,16>> next(N);
    for(int i=0;i<N;i++) for(int m=0;m<16;m++) {
        int y[12];
        for(int j=0;j<12;j++) y[j]=(keys[i]>>(2*p[m][j]))&3;
        auto it=index.find(pack(y));if(it==index.end())return 3;
        next[i][m]=it->second;
    }
    vector<array<U,16>> cur(N),nxt(N);
    vector<U> total(N,0),c3,c10,c12,c13,c14;
    vector<array<U,16>> bydepth;
    if(argc>1) {bydepth.resize(N);bydepth[0][0]=0;bydepth[index.at(pack(start))][0]=1;}
    int root=index.at(pack(start));
    total[root]=1;
    for(int m=0;m<16;m++) ++cur[next[root][m]][m];
    for(int depth=1;depth<=15;depth++) {
        for(int i=0;i<N;i++) {
            U n=0;for(U v:cur[i])n+=v;
            total[i]+=n;
            if(argc>1)bydepth[i][depth]=n;
        }
        if(depth==3)c3=total;
        if(depth==10)c10=total;
        if(depth==12)c12=total;
        if(depth==13)c13=total;
        if(depth==14)c14=total;
        if(depth==15)break;
        fill(nxt.begin(),nxt.end(),array<U,16>{});
        for(int i=0;i<N;i++) {
            U all=0;for(U v:cur[i])all+=v;
            if(!all)continue;
            for(int m=0;m<16;m++) {
                U ways=all;
                for(int last=0;last<16;last++) if(!allow[last][m]) ways-=cur[i][last];
                nxt[next[i][m]][m]+=ways;
            }
        }
        cur.swap(nxt);
    }
    auto write_le=[](uint64_t v,int n) {
        for(int j=0;j<n;j++)cout.put(char((v>>(8*j))&255));
    };
    for(int i=0;i<N;i++) {
        write_le(keys[i],4);
        if(argc>1)for(U v:bydepth[i])write_le(v,8);
        else for(U v:{c3[i],c10[i],c12[i],c13[i],c14[i],total[i]})write_le(v,8);
    }
}
