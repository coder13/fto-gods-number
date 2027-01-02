// Build weighted tight/near-tight masks on the canonical joint projection graph.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int C=11520,P=369600,G=288,M=16;
template<class T> vector<T> load(string path) {
    ifstream f(path,ios::binary|ios::ate);if(!f)throw runtime_error(path);
    auto n=f.tellg();if(n<0||n%sizeof(T))throw runtime_error("width");
    vector<T> v(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)v.data(),n);
    if(!f)throw runtime_error("read");return v;
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    auto start=chrono::steady_clock::now();
    string dir=argv[1];
    auto cs=load<uint16_t>(dir+"/corner-sym-u16le.bin");
    auto cm=load<uint16_t>(dir+"/corner-moves-u16le.bin");
    auto sp=load<uint8_t>(dir+"/palette-site-u8.bin");
    auto sc=load<uint8_t>(dir+"/palette-colour-u8.bin");
    auto mp=load<uint8_t>(dir+"/palette-moves-u8.bin");
    auto dist=load<uint8_t>(dir+"/weighted-R");
    constexpr int cost[16]={2,2,2,1,1,2,1,1,2,2,2,1,1,2,1,1};
    if(cs.size()!=C*G||cm.size()!=C*M||sp.size()!=G*12||sc.size()!=G*4||mp.size()!=M*12)
        throw runtime_error("dimensions");
    vector<int> rep(C),rid(C,-1);vector<vector<int>> ties(C);vector<int> reps;
    for(int c=0;c<C;c++) {
        auto row=cs.begin()+c*G;rep[c]=*min_element(row,row+G);
        for(int g=0;g<G;g++)if(row[g]==rep[c])ties[c].push_back(g);
        if(rep[c]==c){rid[c]=reps.size();reps.push_back(c);}
    }
    if(dist.size()!=reps.size()*P)throw runtime_error("distance size");
    vector<int> rank(1<<24,-1);
    vector<array<uint8_t,12>> palettes;palettes.reserve(P);
    array<uint8_t,12> v{0,0,0,1,1,1,2,2,2,3,3,3};
    auto code=[](const array<uint8_t,12>& p) {
        int x=0;for(int j=0;j<12;j++)x|=int(p[j])<<(2*j);return x;
    };
    do {rank[code(v)]=palettes.size();palettes.push_back(v);}
    while(next_permutation(v.begin(),v.end()));
    if(palettes.size()!=P)throw runtime_error("palette count");
    vector<uint32_t> pm(size_t(M)*P),ps(size_t(G)*P);
    for(int p=0;p<P;p++) {
        const auto& a=palettes[p];array<uint8_t,12> b;
        for(int m=0;m<M;m++) {
            for(int j=0;j<12;j++)b[j]=a[mp[m*12+j]];
            int r=rank[code(b)];if(r<0)throw runtime_error("move rank");pm[size_t(m)*P+p]=r;
        }
        for(int g=0;g<G;g++) {
            for(int j=0;j<12;j++)b[j]=sc[g*4+a[sp[g*12+j]]];
            int r=rank[code(b)];if(r<0)throw runtime_error("sym rank");ps[size_t(g)*P+p]=r;
        }
    }
    double prep=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    auto canon=[&](int c,int p) {
        uint32_t low=P;
        for(int g:ties[c])low=min(low,ps[size_t(g)*P+p]);
        return uint32_t(rid[rep[c]]*P+low);
    };
    vector<uint32_t> masks(dist.size());uint64_t vertices=0,edges=0;
    for(int c:reps)for(int p=0;p<P;p++) {
        uint32_t id=uint32_t(rid[c]*P+p);
        if(canon(c,p)!=id) {
            if(dist[id]!=255)throw runtime_error("noncanonical distance");
            continue;
        }
        int d=dist[id];if(d==255)throw runtime_error("unreached canonical");
        uint32_t mask=0;
        for(int m=0;m<M;m++) {
            uint32_t next=canon(cm[c*M+m],pm[size_t(m)*P+p]);
            int nd=dist[next];
            int deficit=cost[m]+nd-d;
            if(deficit<0||deficit>2*cost[m])throw runtime_error("weighted distance potential");
            if(deficit==0)mask|=1u<<m;
            if(deficit<=1)mask|=1u<<(16+m);
            ++edges;
        }
        if(d && !(mask&65535u))throw runtime_error("missing tight move");
        masks[id]=mask;++vertices;
    }
    ofstream out(argv[2],ios::binary);out.write((char*)masks.data(),masks.size()*sizeof(uint32_t));
    if(!out)throw runtime_error("output");
    cout<<"{\"vertices\":"<<vertices<<",\"checked_arcs\":"<<edges
        <<",\"slots\":"<<masks.size()<<",\"precompute_seconds\":"<<prep
        <<",\"total_seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
