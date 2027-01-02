// Exact projected BFS: corners and one 3-of-12 colour on each side.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int C=11520,P=220,M=16;
template<class T> vector<T> read(int n) {
    vector<T> v(n); cin.read((char*)v.data(),sizeof(T)*n);
    if(!cin)throw runtime_error("input");return v;
}
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    auto dims=read<uint32_t>(1);int S=dims[0];
    auto cm=read<uint16_t>(C*M),cs=read<uint16_t>(C*S);
    auto ma=read<uint8_t>(M*P),mb=read<uint8_t>(M*P);
    auto sa=read<uint8_t>(S*P),sb=read<uint8_t>(S*P);
    auto goals=read<uint16_t>(12*3);
    vector<int> rep(C),rid(C,-1),reps;
    vector<vector<int>> ties(C);
    for(int c=0;c<C;c++){
        rep[c]=*min_element(cs.begin()+c*S,cs.begin()+(c+1)*S);
        if(rep[c]==c){rid[c]=reps.size();reps.push_back(c);}
        for(int g=0;g<S;g++)if(cs[c*S+g]==rep[c])ties[c].push_back(g);
    }
    auto canon=[&](int c,int a,int b) {
        int low=P*P;
        for(int g:ties[c])low=min(low,int(sa[g*P+a])*P+sb[g*P+b]);
        return rid[rep[c]]*P*P+low;
    };
    size_t size=reps.size()*P*P;
    vector<uint8_t> dist(size,255);
    vector<uint32_t> queue;queue.reserve(size);
    for(int i=0;i<12;i++){
        int z=canon(goals[3*i],goals[3*i+1],goals[3*i+2]);
        if(dist[z]==255){dist[z]=0;queue.push_back(z);}
    }
    for(size_t i=0;i<queue.size();i++){
        int z=queue[i],c=reps[z/(P*P)],a=z/P%P,b=z%P;
        for(int m=0;m<M;m++){
            int n=canon(cm[c*M+m],ma[m*P+a],mb[m*P+b]);
            if(dist[n]==255){dist[n]=dist[z]+1;queue.push_back(n);}
        }
    }
    uint64_t mass=0,edges=0;
    vector<uint64_t> hist;
    for(int z:queue){
        int c=reps[z/(P*P)],a=z/P%P,b=z%P,d=dist[z];
        bool down=d==0;
        for(int m=0;m<M;m++){
            int n=canon(cm[c*M+m],ma[m*P+a],mb[m*P+b]);
            if(dist[n]==255||abs(int(dist[n])-d)>1)throw runtime_error("Bellman");
            down|=dist[n]+1==d;edges++;
        }
        if(!down)throw runtime_error("descent");
        vector<int> images;
        for(int g:ties[c])images.push_back(sa[g*P+a]*P+sb[g*P+b]);
        sort(images.begin(),images.end());
        int n=unique(images.begin(),images.end())-images.begin();
        uint64_t w=uint64_t(S/ties[c].size())*n;
        mass+=w;if(d>=(int)hist.size())hist.resize(d+1);hist[d]+=w;
    }
    if(mass!=uint64_t(C)*P*P)throw runtime_error("mass");
    ofstream out(argv[1],ios::binary);out.write((char*)dist.data(),dist.size());
    if(!out)throw runtime_error("output");
    cout<<"{\"slots\":"<<size<<",\"reached\":"<<queue.size()<<",\"mass\":"<<mass
        <<",\"checked_edges\":"<<edges<<",\"histogram\":[";
    for(size_t i=0;i<hist.size();i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"]}\n";
}
