// Rebuild fixed-edge distances and choose the least-index descending move.
// Input: 16 inverse edge maps, then fixed-frame physical edge permutations
// in separate binary file (12 bytes each). Output: u from solved, packed
// low nibble first, plus length for each input row.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using E=array<int,10>;
constexpr int N=239500800;
int rank10(const E& e){
    int used=0,r=0;
    for(int i=0;i<10;i++){
        int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));
        used|=1<<x;
    }
    return r;
}
E decode10(int r){
    E e;int digits[10];
    for(int i=9;i>=0;i--){digits[i]=r%(12-i);r/=12-i;}
    int bits=4095;
    for(int i=0;i<10;i++){
        int b=bits;for(int j=0;j<digits[i];j++)b&=b-1;
        int x=__builtin_ctz(unsigned(b));e[i]=x;bits^=1<<x;
    }
    return e;
}
int next_rank(const E& e,const int* m) {
    E f;for(int j=0;j<10;j++)f[j]=m[e[j]];return rank10(f);
}
int main(int argc,char**argv){
    if(argc!=3 && argc!=4)return 2;
    int tr[16][12];for(auto& row:tr)for(int& x:row)if(!(cin>>x))return 3;
    E goal;for(int i=0;i<10;i++)goal[i]=i;
    vector<uint8_t> dist(N,255);vector<uint32_t> queue;queue.reserve(N);
    dist[rank10(goal)]=0;queue.push_back(rank10(goal));
    for(size_t h=0;h<queue.size();h++){
        int r=queue[h];E e=decode10(r);int d=dist[r]+1;
        for(auto& m:tr){
            int t=next_rank(e,m);
            if(dist[t]==255){dist[t]=d;queue.push_back(t);}
        }
    }
    if(queue.size()!=N)throw runtime_error("disconnected");
    if(argc==4) {
        ofstream cache(argv[3],ios::binary);
        cache.write((char*)dist.data(),dist.size());
        if(!cache)throw runtime_error("cache");
    }
    ifstream in(argv[1],ios::binary);ofstream out(argv[2],ios::binary);
    array<uint8_t,12> p;
    uint64_t rows=0;
    while(in.read((char*)p.data(),12)){
        array<int,12> inverse;
        int used=0;for(int i=0;i<12;i++){
            if(p[i]>=12||(used&(1<<p[i])))throw runtime_error("permutation");
            used|=1<<p[i];inverse[p[i]]=i;
        }
        E e;copy_n(inverse.begin(),10,e.begin());
        int path[32],len=0,r=rank10(e);
        while(dist[r]){
            bool found=false;
            for(int m=0;m<16;m++){
                int t=next_rank(e,tr[m]);
                if(dist[t]+1!=dist[r])continue;
                if(len>=32)throw runtime_error("length");
                path[len++]=m;r=t;e=decode10(r);found=true;break;
            }
            if(!found)throw runtime_error("descent");
        }
        // Reverse and invert the descent to obtain a path from solved.
        uint64_t word=0;for(int j=0;j<len;j++)word|=uint64_t(path[len-1-j]^8)<<(4*j);
        out.write((char*)&word,8);uint8_t l=len;out.write((char*)&l,1);rows++;
    }
    if(!in.eof()||!out)throw runtime_error("io");
    cout<<rows<<"\n";
}
