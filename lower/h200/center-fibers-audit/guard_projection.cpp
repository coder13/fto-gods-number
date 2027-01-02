// Exact multi-source BFS on 4 labelled edges and one 3-centre colour.
// Input moves are source-to-destination maps on edges and all 24 centres.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
int main() {
    constexpr int E=11880,C=2024,BASE=12*12*12*12;
    array<array<int,12>,16> em{};
    array<array<int,24>,16> cm{};
    for(int m=0;m<16;m++) {
        for(auto &v:em[m]) cin>>v;
        for(auto &v:cm[m]) cin>>v;
    }
    vector<int> erank(BASE,-1);
    vector<array<int,4>> ep;
    auto encode=[](array<int,4> x) {
        int k=0; for(int v:x) k=k*12+v; return k;
    };
    for(int a=0;a<12;a++) for(int b=0;b<12;b++) if(b!=a)
    for(int c=0;c<12;c++) if(c!=a&&c!=b)
    for(int d=0;d<12;d++) if(d!=a&&d!=b&&d!=c) {
        array<int,4> e={a,b,c,d};
        erank[encode(e)]=ep.size(); ep.push_back(e);
    }
    assert((int)ep.size()==E);
    vector<array<int,3>> cp;
    for(int c=0;c<24;c++) for(int b=0;b<c;b++)
    for(int a=0;a<b;a++) cp.push_back({a,b,c});
    auto rank=[](array<int,3> x) {
        if(x[0]>x[1]) swap(x[0],x[1]);
        if(x[1]>x[2]) swap(x[1],x[2]);
        if(x[0]>x[1]) swap(x[0],x[1]);
        return x[2]*(x[2]-1)*(x[2]-2)/6+x[1]*(x[1]-1)/2+x[0];
    };
    assert((int)cp.size()==C);
    for(int i=0;i<C;i++) assert(rank(cp[i])==i);
    vector<array<int,16>> et(E),ct(C);
    for(int i=0;i<E;i++) for(int m=0;m<16;m++) {
        auto v=ep[i]; for(int &x:v) x=em[m][x];
        et[i][m]=erank[encode(v)]; assert(et[i][m]>=0);
    }
    for(int i=0;i<C;i++) for(int m=0;m<16;m++) {
        auto v=cp[i]; for(int &x:v) x=cm[m][x];
        ct[i][m]=rank(v); assert(ct[i][m]>=0&&ct[i][m]<C);
    }
    auto index=[&]() {
        array<int,4> e; array<int,3> c;
        for(int &x:e) cin>>x;
        for(int &x:c) cin>>x;
        int a=erank[encode(e)],b=rank(c); assert(a>=0&&b>=0);
        return a*C+b;
    };
    vector<uint8_t> dist(E*C,255);
    vector<uint32_t> q; q.reserve(E*C);
    int ng; cin>>ng;
    for(int i=0;i<ng;i++) {
        int x=index(); if(dist[x]==255) {dist[x]=0; q.push_back(x);}
    }
    for(size_t head=0;head<q.size();head++) {
        uint32_t x=q[head]; int e=x/C,c=x%C, next=dist[x]+1;
        for(int m=0;m<16;m++) {
            int y=et[e][m]*C+ct[c][m];
            if(dist[y]==255) {dist[y]=next; q.push_back(y);}
        }
    }
    int diameter=0; for(auto d:dist) if(d!=255) diameter=max(diameter,(int)d);
    cout<<q.size()<<" "<<diameter<<"\n";
    int n; cin>>n;
    for(int i=0;i<n;i++) {int x=index(); cout<<(int)dist[x]<<"\n";}
}
