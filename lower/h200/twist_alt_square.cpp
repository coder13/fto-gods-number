// Positive-only two-block test X P X P^-1 via the square root of T frame P^2.
#include <arm_neon.h>
#include <unordered_map>
#include <array>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=array<unsigned char,60>;
using U=unsigned;
Row s,T,moveP[16],goals[12],P;
int ok[16][16],renameMove[16];
string digits="0123456789abcdef";
Row read(){
    Row r;
    for(auto& x:r){int a;if(!(cin>>a)||a<0||a>=60)abort();x=a;}
    return r;
}
Row mul(const Row& a,const Row& b){
    Row r;
    for(int i=0;i<60;i++)r[i]=a[b[i]];
    return r;
}
Row inverse(const Row& x){
    Row r;
    for(int i=0;i<60;i++)r[x[i]]=i;
    return r;
}
string word(U w){
    string a;
    while(w>1){a.push_back(digits[w&15]);w>>=4;}
    reverse(a.begin(),a.end());
    return a;
}
U key(const Row& x){
    U k=0;
    for(int i=0;i<24;i+=4)k=k*24+x[i];
    return k;
}
uint8x16_t edge(const Row& x){
    auto v=vsubq_u8(vld1q_u8(&x[24]),vdupq_n_u8(24));
    return vreinterpretq_u8_u32(vsetq_lane_u32(0xffffffff,vreinterpretq_u32_u8(v),3));
}
struct Block{
    vector<uint8x16_t> edges;
    vector<U> words;
};
unordered_map<U,Block> blocks;
struct Root {Row x;int frame;};
vector<Root> roots;
uint64_t tests=0,joins=0;
template<bool left>void visit(const Row& x,int rem,U path){
    if(rem){
        for(int m=0;m<16;++m)if(path==1||ok[path&15][m])
            visit<left>(mul(x,moveP[m]),rem-1,path*16+m);
        return;
    }
    if(!left){
        auto& block=blocks[key(x)];
        block.edges.push_back(edge(x));
        block.words.push_back(path);
        return;
    }
    Row a=inverse(x);
    auto pa=edge(mul(P,x));
    for(auto& root:roots){
        U k=0;
        for(int i=0;i<24;i+=4)k=k*24+a[root.x[i]];
        auto it=blocks.find(k);
        if(it==blocks.end())continue;
        auto& block=it->second;
        auto& g=goals[root.frame];
        // P A B squared is P (A B P)^2 inv(P).
        auto target=edge(mul(P,mul(g,inverse(P))));
        tests+=block.edges.size();
        for(size_t i=0;i<block.edges.size();i++){
            auto perm=vqtbl1q_u8(pa,block.edges[i]);
            auto square=vqtbl1q_u8(perm,perm);
            // The high four padding bytes turn to zero after the first lookup.
            if(vmaxvq_u8(veorq_u8(vreinterpretq_u8_u32(vsetq_lane_u32(0xffffffff,vreinterpretq_u32_u8(square),3)),target)))continue;
            ++joins;
            auto w=word(path)+word(block.words[i]);
            string z=w;
            for(char c:w)z+=digits[renameMove[digits.find(c)]];
            Row end=T;
            for(char c:z)end=mul(end,moveP[digits.find(c)]);
            if(end==mul(s,mul(g,inverse(mul(P,P))))){cout<<z<<endl;exit(0);}
        }
    }
}
int main(){
    s=read();T=read();
    for(auto& r:moveP)r=read();
    for(auto& r:goals)r=read();
    for(auto& a:ok)for(int& b:a)cin>>b;
    visit<false>(goals[0],6,1);
    int n;cin>>n;
    for(int i=0;i<n;++i){
        P=read();
        for(int& m:renameMove)cin>>m;
        int count;cin>>count;
        roots.resize(count);for(auto& r:roots){r.x=read();cin>>r.frame;}
        tests=joins=0;
        visit<true>(moveP[0],4,16);
        cerr<<i<<" roots "<<count<<" tests "<<tests<<" joins "<<joins<<endl;
    }
    return 0;
}
