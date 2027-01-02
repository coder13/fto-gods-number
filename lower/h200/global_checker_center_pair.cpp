// Multi-goal exact BFS on two independently unlabelled centre partitions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using Arcs=array<uint16_t,16>;
int main(){
    constexpr uint32_t k=15400,n=k*k;
    int size,ng;cin>>size>>ng;
    if(size!=k || ng<1 || ng>12)throw runtime_error("dimensions");
    vector<Arcs> a(k),b(k);
    for(auto* table:{&a,&b}){
        for(auto& row:*table)for(auto& v:row){
            int x;cin>>x;if(!cin||x<0||x>=k)throw runtime_error("arc");v=x;
        }
        for(int i=0;i<k;i++)for(int m=0;m<16;m++)
            if((*table)[(*table)[i][m]][m^8]!=i)throw runtime_error("inverse");
    }
    vector<uint8_t> d(n,255);
    vector<uint32_t> queue;queue.reserve(n);
    for(int i=0;i<ng;i++){
        int x,y;cin>>x>>y;
        if(!cin||x<0||x>=k||y<0||y>=k)throw runtime_error("goal");
        uint32_t z=x*k+y;
        if(d[z]){d[z]=0;queue.push_back(z);}
    }
    for(size_t h=0;h<queue.size();h++){
        uint32_t u=queue[h],x=u/k,y=u%k;
        uint8_t nd=d[u]+1;
        for(int m=0;m<16;m++){
            uint32_t v=uint32_t(a[x][m])*k+b[y][m];
            if(d[v]==255){d[v]=nd;queue.push_back(v);}
        }
    }
    if(queue.size()!=n)throw runtime_error("disconnected product");
    vector<uint64_t> hist;
    uint32_t far=0;
    for(uint32_t u=0;u<n;u++){
        int du=d[u],x=u/k,y=u%k;
        if(du>=int(hist.size()))hist.resize(du+1);
        hist[du]++;
        if(du>d[far])far=u;
        bool descent=du==0;
        for(int m=0;m<16;m++){
            int dv=d[uint32_t(a[x][m])*k+b[y][m]];
            if(dv>du+1)throw runtime_error("potential");
            if(dv==du-1)descent=true;
        }
        if(!descent)throw runtime_error("descent");
    }
    cout<<"{\"states\":"<<n<<",\"maximum\":"<<hist.size()-1
        <<",\"farthest\":["<<far/k<<","<<far%k<<"],\"histogram\":[";
    for(size_t i=0;i<hist.size();i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"],\"descent\":[";
    bool first=true;
    uint32_t u=far;
    while(d[u]){
        int x=u/k,y=u%k,m=0;
        for(;m<16;m++)if(d[uint32_t(a[x][m])*k+b[y][m]]==d[u]-1)break;
        if(m==16)throw runtime_error("path");
        if(!first)cout<<",";first=false;cout<<m;
        u=uint32_t(a[x][m])*k+b[y][m];
    }
    cout<<"],\"goal\":["<<u/k<<","<<u%k<<"]}\n";
}
