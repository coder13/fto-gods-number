// Count distinct projected colored states in a bounded solved-state ball.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <vector>
using S=std::array<unsigned char,60>;
static S moves[16],home;
static unsigned char comm[8][8];
static int path[6],depth;
struct Row { S s; std::uint32_t d; };
static std::vector<Row> rows;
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
static void walk(const S& s,int n) {
    rows.push_back({s,std::uint32_t(n)});
    if(n==depth)return;
    for(int k=0;k<16;k++){
        int m=k/2+8*(k%2);
        if(!allowed(n,m))continue;
        S next;for(int j=0;j<60;j++)next[j]=s[moves[m][j]];
        path[n]=m;walk(next,n+1);
    }
}
static int cmp(const S&a,const S&b,int mode) {
    // corners [0,24), edges [24,36), centres [36,60)
    static const int starts[]={0,24,0,0,36,24};
    static const int ends[]={60,60,36,24,60,36};
    if(mode!=3&&mode!=5&&mode!=4&&mode!=2) // full or body
        return std::memcmp(a.data()+starts[mode],b.data()+starts[mode],ends[mode]-starts[mode]);
    if(mode==2)return std::memcmp(a.data(),b.data(),36); // corners + edges
    if(mode==3)return std::memcmp(a.data(),b.data(),24); // corners
    if(mode==4)return std::memcmp(a.data()+36,b.data()+36,24); // centres
    return std::memcmp(a.data()+24,b.data()+24,12); // edges
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;depth=std::stoi(argv[2]);if(depth<1||depth>6)return 2;
    std::ifstream in(argv[1],std::ios::binary);
    in.read(reinterpret_cast<char*>(moves),sizeof(moves));
    in.read(reinterpret_cast<char*>(&home),sizeof(home));
    in.read(reinterpret_cast<char*>(comm),sizeof(comm));if(!in)return 3;
    const unsigned sizes[]={1,17,225,2913,37665,486945,6295329};
    rows.reserve(sizes[depth]);walk(home,0);
    for(int mode=0;mode<6;mode++){
        std::sort(rows.begin(),rows.end(),[mode](const Row&a,const Row&b){
            int c=cmp(a.s,b.s,mode);return c<0||(c==0&&a.d<b.d);
        });
        std::uint64_t hist[7]={},pairs=0,largest=0,groups=0;
        for(std::size_t i=0;i<rows.size();){
            std::size_t j=i+1;
            while(j<rows.size()&&cmp(rows[i].s,rows[j].s,mode)==0)j++;
            hist[rows[i].d]++;
            std::uint64_t n=j-i;
            pairs+=n*(n-1)/2;largest=std::max(largest,n);groups++;
            i=j;
        }
        std::cout<<mode;
        for(int d=0;d<=depth;d++)std::cout<<' '<<hist[d];
        std::cout<<' '<<pairs<<' '<<largest<<' '<<groups<<'\n';
    }
}
