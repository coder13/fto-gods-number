// Exact right gradients d(g a) and left gradients d(a^-1 g) in both checkerboards.
// Tabulate joint distributions by length and by incoming/outgoing opposite-face pair.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
#include <numeric>
using namespace std;
using P=array<uint8_t,60>;
struct Hash { size_t operator()(P const& a) const {
    size_t u=0;for(auto v:a)u=u*131+v;return u;
} };
P mul(P const& a,P const& b){P c; for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
P inv(P const& a){P b;for(int i=0;i<60;i++)b[a[i]]=i;return b;}
int main(){
    P id; iota(id.begin(),id.end(),0);
    array<P,16> m;
    for(auto &p:m)for(auto &x:p){int y; if(!(cin>>y)||y<0||y>=60)return 1;x=y;}
    for(int i=0;i<16;i++)assert(inv(m[i])==m[i^8]);
    array<array<int,4>,2> faces={{{0,1,2,5},{3,4,6,7}}};
    for(int side=0;side<2;side++){
        auto f=faces[side];auto op=faces[1-side];
        for(int j=0;j<4;j++){
            int count=0;
            for(int k:faces[1-side])if(mul(m[f[j]],m[k])==mul(m[k],m[f[j]]))op[j]=k,count++;
            assert(count==1);
        }
        unordered_map<P,int,Hash> ix;ix.reserve(960000);
        vector<P> g{id};ix.emplace(id,0);vector<int>d{0};
        vector<array<int,8>> adj;
        for(int i=0;i<int(g.size());i++){
            array<int,8> row;
            for(int j=0;j<8;j++){
                P q=mul(g[i],m[f[j/2]+8*(j%2)]);
                auto [it,ok]=ix.emplace(q,g.size());
                if(ok){d.push_back(d[i]+1);g.push_back(q);}
                row[j]=it->second;
            }
            adj.push_back(row);
        }
        assert(g.size()==933120 && d.back()==11);
        int h[12][4][4][9][16]={};
        for(int i=1;i<int(g.size());i++){
            int ii=ix.at(inv(g[i]));assert(d[i]==d[ii]);
            for(int j=0;j<4;j++){
                // d(a^-1 g)=d(g^-1 a). Base 3 codes 0,1,2 mean -1,0,+1.
                int left=0;
                for(int z=0;z<2;z++)left=3*left+1+d[adj[ii][2*j+z]]-d[i];
                for(int k=0;k<4;k++){
                    // Base 4 values: -1, tie smaller right product ID, tie larger ID, +1.
                    int right=0;
                    for(int z=0;z<2;z++){
                        int t=adj[i][2*k+z];
                        right=4*right+(d[t]<d[i]?0:d[t]>d[i]?3:t<i?1:2);
                    }
                    h[d[i]][j][k][left][right]++;
                }
            }
        }
        for(int p=1;p<=11;p++)for(int j=0;j<4;j++)for(int k=0;k<4;k++)for(int l=0;l<9;l++)for(int r=0;r<16;r++)
            if(h[p][j][k][l][r])cout<<side<<" "<<p<<" "<<op[j]<<" "<<f[k]<<" "<<l<<" "<<r<<" "<<h[p][j][k][l][r]<<"\n";
    }
}
