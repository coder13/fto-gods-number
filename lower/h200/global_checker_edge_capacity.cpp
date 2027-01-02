// Count equal-edge half-path pairs by total length without enumerating pairs.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr uint64_t id=0xba9876543210ULL;
uint64_t moves[16];int allow[16][16],depth;
struct Half {uint64_t edge;uint8_t depth;};
vector<Half> halves;
uint64_t image(uint64_t x,uint64_t p) {
    uint64_t y=0;for(int i=0;i<12;i++)y|=((x>>(4*((p>>(4*i))&15)))&15)<<(4*i);
    return y;
}
void walk(uint64_t e,int d,int last){
    halves.push_back({e,uint8_t(d)});
    if(d==depth)return;
    for(int m=0;m<16;m++)if(last==16||allow[last][m])walk(image(e,moves[m]),d+1,m);
}
int main(){
    if(!(cin>>depth) || depth<1 || depth>7)return 2;
    for(auto& m:moves)if(!(cin>>m))return 2;
    for(auto& row:allow)for(int& x:row)if(!(cin>>x))return 2;
    halves.reserve(depth==7?76000000:6500000);walk(id,0,16);
    sort(halves.begin(),halves.end(),[](auto a,auto b){return a.edge<b.edge;});
    array<uint64_t,15> hist{};uint64_t buckets=0;
    for(size_t i=0;i<halves.size();){
        size_t j=i;array<uint64_t,8> n{};
        while(j<halves.size()&&halves[j].edge==halves[i].edge)n[halves[j++].depth]++;
        for(int a=0;a<=depth;a++)for(int b=0;b<=depth;b++)hist[a+b]+=n[a]*n[b];
        buckets++;i=j;
    }
    cout<<"{\"halves\":"<<halves.size()<<",\"buckets\":"<<buckets<<",\"pair_cost_hist\":[";
    for(int i=0;i<=2*depth;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
