// Exact full-site permutation enumeration through six turns.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <vector>
using P=std::array<unsigned char,60>;
static P moves[16];
static unsigned char comm[8][8];
struct Record { P p;std::uint32_t word; };
static std::vector<Record> rows;
static int path[6],depth;
static bool allowed(int n,int m) {
    int f=m%8;
    for(int j=n-1;j>=0;j--){
        int g=path[j]%8;
        if(g==f)return false;
        if(!comm[f][g])break;
        if(g>f)return false;
    }
    return true;
}
static void walk(const P& p,int n,std::uint32_t w) {
    rows.push_back({p,(std::uint32_t(n)<<24)|w});
    if(n==depth)return;
    for(int k=0;k<16;k++){
        int m=(k/2)+8*(k%2); // face-first lexicographic order
        if(!allowed(n,m))continue;
        P q;for(int j=0;j<60;j++)q[j]=p[moves[m][j]];
        path[n]=m;walk(q,n+1,(w<<4)|k);
    }
}
static void printword(std::uint32_t w){
    int n=w>>24;const char* h="0123456789abcdef";
    for(int j=n-1;j>=0;j--){
        int k=(w>>(4*j))&15;
        std::cout<<h[(k/2)+8*(k%2)];
    }
    if(!n)std::cout<<"-";
}
int main(int argc,char**argv){
    if(argc!=3)return 2;depth=std::stoi(argv[2]);if(depth<1||depth>6)return 2;
    std::ifstream in(argv[1],std::ios::binary);
    in.read(reinterpret_cast<char*>(moves),sizeof(moves));
    in.read(reinterpret_cast<char*>(comm),sizeof(comm));if(!in)return 3;
    const unsigned sizes[]={1,17,225,2913,37665,486945,6295329};
    rows.reserve(sizes[depth]);
    P id;for(int j=0;j<60;j++)id[j]=j;
    walk(id,0,0);
    std::sort(rows.begin(),rows.end(),[](const Record&a,const Record&b){
        int c=std::memcmp(a.p.data(),b.p.data(),60);
        return c<0||(c==0&&a.word<b.word);
    });
    std::uint64_t duplicates=0;
    for(std::size_t i=0;i<rows.size();){
        std::size_t j=i+1;
        while(j<rows.size()&&!std::memcmp(rows[i].p.data(),rows[j].p.data(),60))j++;
        for(std::size_t k=i+1;k<j;k++){
            duplicates++;printword(rows[k].word);std::cout<<' ';
            printword(rows[i].word);std::cout<<'\n';
        }
        i=j;
    }
    std::cerr<<rows.size()<<' '<<duplicates<<'\n';
}
