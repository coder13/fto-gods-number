// Projected word-prefix counts times exact two-endpoint prices.
// All input records are little-endian. Accumulators are 128-bit.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using W=unsigned __int128;
constexpr int N=369600,C=11520,D=14;
uint32_t pack(const uint8_t *x) {uint32_t k=0;for(int i=0;i<12;i++)k|=uint32_t(x[i])<<(2*i);return k;}
uint32_t perm(uint32_t x,const uint8_t *p) {
    uint32_t y=0;for(int i=0;i<12;i++)y|=((x>>(2*p[i]))&3u)<<(2*i);return y;
}
string dec(W x) {if(!x)return "0";string s;while(x){s+=char('0'+x%10);x/=10;}reverse(s.begin(),s.end());return s;}
int main(int argc,char**argv) {
    if(argc!=3)return 1;
    ifstream cfg(argv[1],ios::binary),raw(argv[2],ios::binary);
    uint8_t frame[12][4],target[24][12],ac[C][12],bt[81][12];
    vector<uint8_t> ad(C*81),bd(C*81);
    cfg.read((char*)frame,sizeof(frame));cfg.read((char*)target,sizeof(target));
    cfg.read((char*)ac,sizeof(ac));cfg.read((char*)bt,sizeof(bt));
    cfg.read((char*)ad.data(),ad.size());cfg.read((char*)bd.data(),bd.size());
    if(!cfg)return 2;
    vector<uint32_t> keys(N);
    using Row=array<array<U,D+1>,2>;
    vector<Row> counts(N),source(N);
    unordered_map<uint32_t,int> ix;ix.reserve(N*2);
    for(int i=0;i<N;i++) {
        raw.read((char*)&keys[i],4);
        for(int side=0;side<2;side++)for(int d=0;d<=D;d++) {
            U v;raw.read((char*)&v,8);source[i][side][d]=v;
        }
        ix.emplace(keys[i],i);
    }
    if(!raw||ix.size()!=N)return 3;
    for(int i=0;i<N;i++)for(auto &f:frame) {
        uint32_t k=0;
        for(int j=0;j<12;j++)k|=uint32_t(f[(keys[i]>>(2*j))&3])<<(2*j);
        int dst=ix.at(k);
        for(int side=0;side<2;side++)for(int d=0;d<=D;d++)
            counts[dst][side][d]+=source[i][side][d];
    }
    // Number of labelled endpoint pairs at each exact price, then cumulative.
    vector<array<uint32_t,24>> conv(C*81);
    int ah[C][12]={},bh[81][12]={};
    for(int c=0;c<C;c++)for(int t=0;t<81;t++) {
        int a=ad[81*c+t],b=bd[81*c+t];if(a>11||b>11)return 4;
        ah[c][a]++;bh[t][b]++;
    }
    for(int c=0;c<C;c++)for(int t=0;t<81;t++) {
        auto &v=conv[81*c+t];
        for(int i=0;i<12;i++)for(int j=0;j<12;j++)v[i+j]+=ah[c][i]*bh[t][j];
        for(int j=1;j<24;j++)v[j]+=v[j-1];
    }
    // Invert x . A_core . B_trit = target in each order.
    for(int s=0;s<24;s++) {
        uint32_t z=pack(target[s]);
        uint32_t ca[ C ],tb[81];
        for(int c=0;c<C;c++)ca[c]=perm(z,ac[c]);
        for(int t=0;t<81;t++)tb[t]=perm(z,bt[t]);
        W out[2][2][D+1]={};
        for(int c=0;c<C;c++)for(int t=0;t<81;t++) {
            int k0=ix.at(perm(tb[t],ac[c])); // A then B
            int k1=ix.at(perm(ca[c],bt[t])); // B then A
            const auto &v=conv[81*c+t];
            for(int d=0;d<=D;d++)for(int b=0;b<2;b++) {
                int price=(b?23:21)-d;
                out[0][b][d]+=W(counts[k0][0][d])*v[price];
                out[1][b][d]+=W(counts[k1][1][d])*v[price];
            }
        }
        for(int o=0;o<2;o++)for(int b=0;b<2;b++) {
            cout<<s<<" "<<o<<" "<<(b?23:21);
            W cumulative=0;
            for(int d=0;d<=D;d++){cumulative+=out[o][b][d];cout<<" "<<dec(cumulative);}
            cout<<"\n";
        }
    }
}
