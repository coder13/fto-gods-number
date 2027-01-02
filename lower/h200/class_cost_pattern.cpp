// Two-edge/centre distances with 0/1 costs for alternating face classes.
// All twelve solved frames are goal sources.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using C=std::array<int,12>;
constexpr int NC=369600, NE=132;
int edge_src[16][12], center_src[16][12];
int encode(const C &c) {
    int x=0; for(int i=0;i<12;++i) x|=c[i]<<(2*i); return x;
}
int erank(int a,int b) {
    if(a==b||a<0||b<0||a>=12||b>=12) throw std::runtime_error("edge");
    return a*11+b-(b>a);
}
int main(int argc,char **argv) {
    if(argc!=2) return 2;
    for(auto &row:edge_src) for(int &x:row) std::cin>>x;
    for(auto &row:center_src) for(int &x:row) std::cin>>x;
    int goals; std::cin>>goals;
    struct Goal {int a,b; C c;};
    std::vector<Goal> g(goals);
    for(auto &x:g) {std::cin>>x.a>>x.b;for(int &v:x.c) std::cin>>v;}
    if(!std::cin||goals!=12) return 2;
    int et[NE][16];
    for(int a=0;a<12;++a) for(int b=0;b<12;++b) if(a!=b)
        for(int m=0;m<16;++m) {
            int aa=-1,bb=-1;
            for(int j=0;j<12;++j) {
                if(edge_src[m][j]==a) aa=j;
                if(edge_src[m][j]==b) bb=j;
            }
            et[erank(a,b)][m]=erank(aa,bb);
        }
    std::vector<int> rank(1<<24,-1);
    std::vector<C> centers;
    C c={0,0,0,1,1,1,2,2,2,3,3,3};
    do {rank[encode(c)]=centers.size();centers.push_back(c);}
    while(std::next_permutation(c.begin(),c.end()));
    if(centers.size()!=NC) return 3;
    std::vector<std::array<int,16>> ct(NC);
    for(int i=0;i<NC;++i) for(int m=0;m<16;++m) {
        C y;
        for(int j=0;j<12;++j) y[j]=centers[i][center_src[m][j]];
        int r=rank[encode(y)]; if(r<0) return 4;
        ct[i][m]=r;
    }
    // The face adjacency graph has classes {0,1,2,5} and {3,4,6,7}.
    const int cls[8]={0,0,0,1,1,0,1,1};
    for(int side=0;side<2;++side) {
        std::vector<uint8_t> dist(NE*NC,255);
        std::deque<uint32_t> queue;
        for(auto &x:g) {
            int cr=rank[encode(x.c)];
            if(cr<0) return 5;
            uint32_t v=erank(x.a,x.b)*NC+cr;
            if(dist[v]==255) {dist[v]=0;queue.push_back(v);}
        }
        while(!queue.empty()) {
            uint32_t v=queue.front(); queue.pop_front();
            int e=v/NC,cid=v%NC,d=dist[v];
            for(int m=0;m<16;++m) {
                int cost=(cls[m%8]==side);
                uint32_t u=et[e][m]*NC+ct[cid][m];
                if(d+cost<dist[u]) {
                    dist[u]=d+cost;
                    if(cost) queue.push_back(u); else queue.push_front(u);
                }
            }
        }
        size_t visited=0; int diameter=0;
        for(auto d:dist) if(d!=255) {++visited;diameter=std::max(diameter,int(d));}
        std::string path=std::string(argv[1])+(side?".B":".A");
        std::ofstream out(path,std::ios::binary);
        out.write(reinterpret_cast<const char*>(dist.data()),dist.size());
        if(!out) return 6;
        std::cerr<<"class "<<side<<" visited "<<visited<<"/"<<dist.size()
                 <<" max cost "<<diameter<<"\n";
    }
}
