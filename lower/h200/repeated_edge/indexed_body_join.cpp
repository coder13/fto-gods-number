// Bounded projected-body meet-in-the-middle. Hash matches are replayed by Python.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <vector>
using U=std::uint64_t;
using B=std::array<unsigned char,36>;
static std::array<B,16> moves;
static B sites[576],colors[576];
static unsigned char comm[8][8];
static int path[10],fd,rd;
static U forward_nodes=0,reverse_nodes=0,matches=0,match_limit;
struct Record { U hash, payload; };
static std::vector<Record> table;
static constexpr unsigned bits=1u<<28;
static std::vector<unsigned char> bloom(bits/8);
static U mix(U x) {
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;
    x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);
}
static U hashbody(const B& b) {
    U x=0,y=0,z=0,t=0;std::uint32_t q=0;
    std::memcpy(&x,b.data(),8);std::memcpy(&y,b.data()+8,8);
    std::memcpy(&z,b.data()+16,8);std::memcpy(&t,b.data()+24,8);
    std::memcpy(&q,b.data()+32,4);
    return mix(x ^ mix(y) ^ mix(z+0x9e3779b97f4a7c15ULL) ^ mix(t) ^ q);
}
static void mark(U h) {
    unsigned a=h&(bits-1),b=(h>>32)&(bits-1);
    bloom[a>>3]|=1u<<(a&7);bloom[b>>3]|=1u<<(b&7);
}
static bool maybe(U h) {
    unsigned a=h&(bits-1),b=(h>>32)&(bits-1);
    return (bloom[a>>3]&(1u<<(a&7))) && (bloom[b>>3]&(1u<<(b&7)));
}
static bool allowed(int n,int m) {
    int f=m%8;
    for(int j=n-1;j>=0;j--) {
        int g=path[j]%8;
        if(g==f)return false;
        if(!comm[f][g])break;
        if(g>f)return false;
    }
    return true;
}
static B movebody(const B& b,int m) {
    B out;for(int j=0;j<36;j++)out[j]=b[moves[m][j]];return out;
}
static U code(int n) {
    U k=0;for(int j=0;j<n;j++)k|=U(path[j])<<(4*j);return k;
}
static void forward(const B& b,int n) {
    forward_nodes++;
    U p=code(n)|(U(n)<<20);
    for(int g=0;g<576;g++) {
        B y;for(int j=0;j<36;j++)y[j]=colors[g][b[sites[g][j]]-24];
        U h=hashbody(y);
        table.push_back({h,p|(U(g)<<23)});mark(h);
    }
    if(n==fd)return;
    for(int m=0;m<16;m++)if(allowed(n,m)) {
        path[n]=m;forward(movebody(b,m),n+1);
    }
}
static bool reverse(const B& b,int n,int r) {
    reverse_nodes++;
    U h=hashbody(b);
    if(maybe(h)) {
        auto it=std::lower_bound(table.begin(),table.end(),h,
            [](const Record& x,U y){return x.hash<y;});
        for(;it!=table.end()&&it->hash==h;++it) {
            if(++matches>match_limit)return false;
            U p=it->payload;
            std::cout<<r<<' '<<(p&0xfffff)<<' '<<((p>>20)&7)<<' '
                     <<(p>>23)<<' '<<code(n)<<' '<<n<<'\n';
        }
    }
    if(n==rd)return true;
    for(int m=0;m<16;m++)if(allowed(n,m)) {
        path[n]=m;if(!reverse(movebody(b,m),n+1,r))return false;
    }
    return true;
}
int main(int argc,char**argv) {
    if(argc!=5)return 2;
    fd=std::stoi(argv[2]);rd=std::stoi(argv[3]);match_limit=std::stoull(argv[4]);
    if(fd<0||fd>4||rd<0||rd>5)return 2;
    std::ifstream in(argv[1],std::ios::binary);
    in.read(reinterpret_cast<char*>(moves.data()),sizeof(moves));
    in.read(reinterpret_cast<char*>(comm),sizeof(comm));
    in.read(reinterpret_cast<char*>(sites),sizeof(sites));
    in.read(reinterpret_cast<char*>(colors),sizeof(colors));
    B root;in.read(reinterpret_cast<char*>(root.data()),36);
    std::uint32_t count=0;in.read(reinterpret_cast<char*>(&count),4);
    std::vector<B> roots(count);
    in.read(reinterpret_cast<char*>(roots.data()),36*count);
    if(!in)return 3;
    const U counts[]={1,17,225,2913,37665};
    table.reserve(counts[fd]*576);
    forward(root,0);
    std::sort(table.begin(),table.end(),[](auto&a,auto&b){return a.hash<b.hash;});
    for(unsigned r=0;r<count;r++)if(!reverse(roots[r],0,r))return 4;
    std::cerr<<forward_nodes<<' '<<reverse_nodes<<' '<<table.size()<<' '<<matches<<'\n';
}
