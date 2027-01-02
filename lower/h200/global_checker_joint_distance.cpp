// Exact BFS on the joint corner and named-edge projection.
// Input: nc ne, corner arcs, edge arcs (uint16 text), then paired goals.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using Arcs=array<uint16_t,16>;
int main(){
    int nc,ne,ng;
    cin>>nc>>ne>>ng;
    if(!cin || nc!=11520 || ne>11880 || ne<1 || ng!=12)
        throw runtime_error("dimensions");
    vector<Arcs> c(nc),e(ne);
    for(auto* graph:{&c,&e}) {
        for(auto& row:*graph) for(auto& v:row) {
            int x;cin>>x;
            if(!cin || x<0 || x>=int(graph->size()))throw runtime_error("arc");
            v=x;
        }
        for(int u=0;u<int(graph->size());u++)for(int m=0;m<16;m++)
            if((*graph)[(*graph)[u][m]][m^8]!=u)throw runtime_error("inverse");
    }
    const uint32_t n=uint32_t(nc)*ne;
    vector<uint8_t> d(n,255);
    vector<uint32_t> q;
    for(int i=0;i<ng;i++){
        int a,b;cin>>a>>b;
        if(!cin || a<0 || a>=nc || b<0 || b>=ne)throw runtime_error("goal");
        uint32_t id=uint32_t(a)*ne+b;
        if(d[id]){d[id]=0;q.push_back(id);}
    }
    for(size_t head=0;head<q.size();head++){
        uint32_t u=q[head], a=u/ne,b=u%ne;
        uint8_t next=d[u]+1;
        for(int m=0;m<16;m++){
            uint32_t v=uint32_t(c[a][m])*ne+e[b][m];
            if(d[v]==255){d[v]=next;q.push_back(v);}
        }
    }
    if(q.size()!=n)throw runtime_error("unreachable product");
    vector<uint64_t> hist;
    for(uint32_t u=0;u<n;u++){
        int du=d[u],a=u/ne,b=u%ne;
        if(du>=int(hist.size()))hist.resize(du+1);
        hist[du]++;
        bool descent=!du;
        for(int m=0;m<16;m++){
            int dv=d[uint32_t(c[a][m])*ne+e[b][m]];
            if(dv>du+1)throw runtime_error("potential");
            if(dv==du-1)descent=true;
        }
        if(!descent)throw runtime_error("descent");
    }
    cout<<"{\"states\":"<<n<<",\"maximum\":"<<hist.size()-1<<",\"histogram\":[";
    for(size_t i=0;i<hist.size();i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"]}\n";
}
