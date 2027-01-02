// Count normalized openings with no movable last letter on the first board.
// Side 0 is A then B (opening frontier contains only B); side 1 is B then A.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int D=14;
int main(int argc,char**) {
    int p[16][12],allow[16][16],start[12];
    for(auto &r:p)for(int &v:r)if(!(cin>>v))return 1;
    for(auto &r:allow)for(int &v:r)if(!(cin>>v))return 1;
    for(int &v:start)if(!(cin>>v))return 1;
    auto pack=[](const int*x){uint32_t v=0;for(int i=0;i<12;i++)v|=uint32_t(x[i])<<(2*i);return v;};
    vector<uint32_t> keys;array<int,12>x={0,0,0,1,1,1,2,2,2,3,3,3};
    do{keys.push_back(pack(x.data()));}while(next_permutation(x.begin(),x.end()));
    constexpr int N=369600;if(keys.size()!=N)return 2;
    unordered_map<uint32_t,int> ix;ix.reserve(2*N);
    for(int i=0;i<N;i++)ix.emplace(keys[i],i);
    vector<array<int,16>> next(N);
    for(int i=0;i<N;i++)for(int m=0;m<16;m++){
        int y[12];for(int j=0;j<12;j++)y[j]=(keys[i]>>(2*p[m][j]))&3;
        next[i][m]=ix.at(pack(y));
    }
    const int opposite[8]={7,6,3,2,5,4,1,0};
    bool isA[8]={true,true,true,false,false,true,false,false};
    vector<array<U,16>> cur(N),nxt(N);
    using Row=array<array<U,D+1>,2>;
    vector<Row> eligible(N);
    int root=ix.at(pack(start));
    eligible[root][0][0]=eligible[root][1][0]=1;
    for(int m=0;m<16;m++){
        int y=next[root][m];cur[y][m]++;
        eligible[y][isA[m%8]?1:0][1]++;
    }
    for(int d=2;d<=(argc>1?3:D);d++){
        fill(nxt.begin(),nxt.end(),array<U,16>{});
        for(int i=0;i<N;i++){
            U all=0;for(U n:cur[i])all+=n;
            if(!all)continue;
            for(int m=0;m<16;m++){
                U ways=all;
                for(int l=0;l<16;l++)if(!allow[l][m])ways-=cur[i][l];
                int y=next[i][m];nxt[y][m]+=ways;
                // A second commuting letter can be moved to the end.
                // Opposite faces are the only distinct commuting faces.
                U blocked=0;int o=opposite[m%8];
                for(int l:{o,o+8})if(allow[l][m])blocked+=cur[i][l];
                if(blocked>ways)return 3;
                eligible[y][isA[m%8]?1:0][d]+=ways-blocked;
            }
        }
        cur.swap(nxt);
    }
    auto put=[](uint64_t v,int n){for(int j=0;j<n;j++)cout.put(char((v>>(8*j))&255));};
    for(int i=0;i<N;i++){
        put(keys[i],4);
        for(auto &side:eligible[i])for(U n:side)put(n,8);
    }
}
