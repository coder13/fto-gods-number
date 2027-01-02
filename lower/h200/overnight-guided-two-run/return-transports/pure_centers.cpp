// Exact weighted orbit of opposite-center colors using priced corner-fixing
// loops. The edge, named palette and every corner stay fixed.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <chrono>
#include <algorithm>
using U=uint32_t;using B=uint8_t;using namespace std;
struct Action{
    U cost;string word;array<array<U,256>,3> lut{};
    U apply(U x)const{return lut[0][x&255]|lut[1][(x>>8)&255]|lut[2][x>>16];}
};
void require(bool x,const char* s){if(!x)throw runtime_error(s);}
int main(int argc,char**argv)try{
    require(argc==4,"actions.tsv report.json witnesses.tsv");
    auto start=chrono::steady_clock::now();ifstream in(argv[1]);require(bool(in),"input");
    U initial;in>>initial;vector<Action> acts;U cost;string w,h;
    while(in>>cost>>w>>h){
        require(h.size()==24&&cost<=12,"action");Action a{};a.cost=cost;a.word=w=="-"?"":w;
        for(U j=0;j<12;j++){
            U src=stoul(h.substr(2*j,2),nullptr,16);require(src<12,"site");
            for(U v=0;v<256;v++)a.lut[src/4][v]|=((v>>(2*(src%4)))&3)<<(2*j);
        }
        if(cost)acts.push_back(a);else require(w=="-","identity");
    }
    require(!acts.empty()&&initial<(1<<24),"initial");
    vector<B> dist(1<<24,255);vector<U> prev(1<<24),via(1<<24);
    array<vector<U>,255> queue;array<uint64_t,255> hist{};
    dist[initial]=0;queue[0].push_back(initial);U far=0,visited=0;
    for(U d=0;d<255;d++)for(size_t j=0;j<queue[d].size();j++){
        U x=queue[d][j];if(dist[x]!=d)continue;hist[d]++;visited++;far=d;
        for(U k=0;k<acts.size();k++){
            auto& a=acts[k];U nd=d+a.cost;if(nd>=255)continue;U y=a.apply(x);
            if(nd<dist[y]){dist[y]=nd;prev[y]=x;via[y]=k;queue[nd].push_back(y);}
        }
        if(visited%10000==0)require(chrono::duration<double>(chrono::steady_clock::now()-start).count()<900,"time cap");
    }
    ofstream out(argv[2]);out<<"{\"actions\":"<<acts.size()<<",\"orbit\":"<<visited
        <<",\"max_cost\":"<<far<<",\"hist\":[";
    for(U d=0;d<=far;d++)out<<(d?",":"")<<hist[d];
    out<<"],\"elapsed_s\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
    ofstream samples(argv[3]);require(bool(out)&&bool(samples),"output");
    // Deterministic evenly spaced visited codes, including every cost tier.
    for(U d=0;d<=far;d++)if(hist[d]){
        uint64_t n=0;for(U x=0;x<(1<<24);x++)if(dist[x]==d){
            if(n++%max<uint64_t>(1,hist[d]/8))continue;
            vector<U> path;U y=x;
            while(y!=initial){U k=via[y];path.push_back(k);y=prev[y];}
            reverse(path.begin(),path.end());samples<<x<<"\t"<<d<<"\t";
            for(U k:path)samples<<acts[k].word;
            samples<<"\n";
        }
    }
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
