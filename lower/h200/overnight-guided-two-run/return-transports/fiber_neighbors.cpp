// One-move center-pair neighbors, reduced by the 576 goal symmetries.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U P=369600;
struct Map{
    array<array<U,256>,3> lut{};
    Map(){}
    Map(const B* p,const B* col){
        for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=p[j];if(i>=12||col[0]>=4||col[1]>=4||col[2]>=4||col[3]>=4)
                throw runtime_error("map");
            lut[i/4][v]|=U(col[(v>>(2*(i%4)))&3])<<(2*j);
        }
    }
    U apply(U x)const{return lut[0][x&255]|lut[1][(x>>8)&255]|lut[2][x>>16];}
};
struct Action{U src;Map a,b;};
struct Pair{U x,y;};
struct Canon{L key;U action;};
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T> a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
vector<Action> load(const char* path){
    auto bytes=read<B>(path);if(bytes.size()%33)throw runtime_error("actions");
    vector<Action> out;const B unit[4]={0,1,2,3};(void)unit;
    for(size_t i=0;i<bytes.size();i+=33){
        if(bytes[i]>1)throw runtime_error("source side");
        out.push_back({bytes[i],Map(&bytes[i+1],&bytes[i+13]),Map(&bytes[i+17],&bytes[i+29])});
    }
    return out;
}
int main(int argc,char**argv)try{
    if(argc!=6)throw runtime_error("codes actions moves targets neighbors-out");
    auto codes=read<U>(argv[1]);auto group=load(argv[2]);auto moves=load(argv[3]);auto targets=read<Pair>(argv[4]);
    if(codes.size()!=P||group.size()!=576||(moves.size()!=16&&moves.size()!=225&&moves.size()!=2913)||targets.empty())
        throw runtime_error("dimensions");
    vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++)rank[codes[i]]=i;
    auto act=[&](const Action& a,Pair x){
        U y=rank[a.a.apply(codes[a.src?x.y:x.x])],z=rank[a.b.apply(codes[a.src?x.x:x.y])];
        if(y>=P||z>=P)throw runtime_error("rank");return Pair{y,z};
    };
    auto canon=[&](Pair x){
        Canon best{~L(0),0};
        for(U i=0;i<group.size();i++){
            Pair y=act(group[i],x);L key=(L(y.x)<<19)|y.y;
            if(key<best.key)best={key,i};
        }
        return best;
    };
    ofstream out(argv[5],ios::binary);if(!out)throw runtime_error("output");
    for(auto t:targets){
        if(t.x>=P||t.y>=P)throw runtime_error("target");
        for(U m=0;m<moves.size();m++){
            if(moves[m].src)throw runtime_error("move side");
            Pair x=act(moves[m],t);Canon c=canon(x);
            // Neighbors are stored in the exported word order.
            out.write((char*)&c.key,8);uint16_t g=c.action;out.write((char*)&g,2);
        }
    }
    if(!out)throw runtime_error("write");
    cout<<"{\"targets\":"<<targets.size()<<",\"moves\":"<<moves.size()<<",\"group\":576}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
