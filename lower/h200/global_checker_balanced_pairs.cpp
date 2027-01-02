// Count matching edge half-path pairs through depth eight. Store depth <=7
// explicitly and aggregate the depth-eight layer by even edge permutation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr uint64_t id=0xba9876543210ULL;
constexpr int N=239500800;
uint64_t moves[16];int allow[16][16];
vector<uint64_t> shortpaths;
vector<uint32_t> layer8(N,0);
uint64_t image(uint64_t x,uint64_t p) {
    uint64_t y=0;for(int i=0;i<12;i++)y|=((x>>(4*((p>>(4*i))&15)))&15)<<(4*i);
    return y;
}
int rank10(uint64_t p) {
    int used=0,r=0;
    for(int i=0;i<10;i++){
        int x=(p>>(4*i))&15;
        r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));
        used|=1<<x;
    }
    return r;
}
void walk(uint64_t e,int d,int last){
    if(d==8){layer8[rank10(e)]++;return;}
    shortpaths.push_back(e|(uint64_t(d)<<48));
    for(int m=0;m<16;m++)if(last==16||allow[last][m])
        walk(image(e,moves[m]),d+1,m);
}
int main(){
    for(auto& m:moves)if(!(cin>>m))return 2;
    for(auto& row:allow)for(int& x:row)if(!(cin>>x))return 2;
    shortpaths.reserve(82000000);walk(id,0,16);
    constexpr uint64_t mask=(1ULL<<48)-1;
    sort(shortpaths.begin(),shortpaths.end(),[](uint64_t a,uint64_t b){
        return (a&mask)<(b&mask);
    });
    array<uint64_t,17> hist{};
    uint64_t buckets=0,depth8=0;
    for(size_t i=0;i<shortpaths.size();){
        uint64_t key=shortpaths[i]&mask;size_t j=i;array<uint64_t,8> n{};
        while(j<shortpaths.size() && (shortpaths[j]&mask)==key)
            n[shortpaths[j++]>>48]++;
        uint64_t n8=layer8[rank10(key)];
        for(int r=0;r<=15;r++){
            int a=(r+1)/2,b=r/2;
            uint64_t na=a==8?n8:n[a],nb=b==8?n8:n[b];
            hist[r]+=na*nb;
        }

        buckets++;i=j;
    }
    for(uint64_t n:layer8){depth8+=n;hist[16]+=n*n;}
    cout<<"{\"short_halves\":"<<shortpaths.size()<<",\"short_buckets\":"<<buckets
        <<",\"depth8_paths\":"<<depth8<<",\"balanced_pair_hist\":[";
    for(int i=0;i<=16;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
