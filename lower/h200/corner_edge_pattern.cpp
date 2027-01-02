// Exact distance on three named edges and the full corner projection.
// Input is generated from the checked native move tables by the Python driver.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

int main(int argc,char **argv) {
    if(argc!=2) return 2;
    int src[16][12];
    for(auto &r:src) for(int &x:r) std::cin>>x;
    int n; std::cin>>n;
    if(n!=11520) return 3;
    std::vector<std::array<uint16_t,16>> ct(n);
    for(auto &r:ct) for(auto &x:r) {
        int v; std::cin>>v;
        if(v<0||v>=n) return 4;
        x=v;
    }
    int rank[12][12][12], pos[1320][3], count=0;
    for(int a=0;a<12;++a) for(int b=0;b<12;++b) for(int c=0;c<12;++c)
        if(a!=b&&a!=c&&b!=c) {
            rank[a][b][c]=count;
            pos[count][0]=a;pos[count][1]=b;pos[count][2]=c;++count;
        }
    if(count!=1320) return 5;
    int inv[16][12], et[1320][16];
    for(int m=0;m<16;++m) for(int j=0;j<12;++j) inv[m][src[m][j]]=j;
    for(int i=0;i<count;++i) for(int m=0;m<16;++m)
        et[i][m]=rank[inv[m][pos[i][0]]][inv[m][pos[i][1]]][inv[m][pos[i][2]]];
    std::vector<uint8_t> dist(n*count,255);
    std::vector<uint32_t> queue;
    queue.reserve(n*count);
    int goals;std::cin>>goals;
    if(goals!=12) return 6;
    for(int i=0;i<goals;++i) {
        int k,a,b,c;std::cin>>k>>a>>b>>c;
        if(k<0||k>=n||a<0||a>=12||b<0||b>=12||c<0||c>=12||
           a==b||a==c||b==c) return 7;
        uint32_t v=k*count+rank[a][b][c];
        if(dist[v]==255) {dist[v]=0;queue.push_back(v);}
    }
    if(!std::cin) return 8;
    int diameter=0;
    for(size_t head=0;head<queue.size();++head) {
        uint32_t v=queue[head];int k=v/count,e=v%count,d=dist[v];
        diameter=std::max(diameter,d);
        for(int m=0;m<16;++m) {
            uint32_t u=ct[k][m]*count+et[e][m];
            if(dist[u]==255) {dist[u]=d+1;queue.push_back(u);}
        }
    }
    std::ofstream out(argv[1],std::ios::binary);
    out.write(reinterpret_cast<const char*>(dist.data()),dist.size());
    if(!out) return 9;
    std::cerr<<"visited "<<queue.size()<<"/"<<dist.size()<<" diameter "<<diameter<<"\n";
    return queue.size()==dist.size()?0:10;
}
