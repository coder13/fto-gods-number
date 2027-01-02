// Enumerate short paths, grouping by visible solved-body image.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using State=array<uint8_t,60>;
struct Record { State state; uint64_t word; uint8_t depth; };
State solved;array<State,16> moves;array<uint8_t,256> allow;
vector<Record> records;
void visit(const State& s,uint64_t word,int depth,int cap){
    records.push_back({s,word,uint8_t(depth)});
    if(depth==cap)return;
    for(int m=0;m<16;m++){
        if(depth && !allow[16*(word&15)+m])continue;
        State t;for(int j=0;j<60;j++)t[j]=s[moves[m][j]];
        visit(t,(word<<4)|m,depth+1,cap);
    }
}
int main(int argc,char** argv)try{
    if(argc!=4)throw runtime_error("model cap output");
    int cap=stoi(argv[2]);if(cap<3||cap>6)throw runtime_error("cap");
    ifstream in(argv[1],ios::binary);
    in.read((char*)solved.data(),60);in.read((char*)moves.data(),16*60);
    in.read((char*)allow.data(),256);if(!in)throw runtime_error("model");
    const size_t capSize[]={0,16,224,2912,37664,486944,6295328};
    records.reserve(capSize[cap]+1);visit(solved,0,0,cap);
    sort(records.begin(),records.end(),[](const Record&a,const Record&b){
        int cmp=memcmp(a.state.data()+24,b.state.data()+24,36);
        if(cmp)return cmp<0;
        if(a.depth!=b.depth)return a.depth<b.depth;
        return a.word<b.word;
    });
    ofstream out(argv[3]);if(!out)throw runtime_error("output");
    size_t bodies=0,collisions=0;
    for(size_t i=0;i<records.size();){
        size_t j=i+1;
        while(j<records.size() && !memcmp(records[i].state.data()+24,records[j].state.data()+24,36))j++;
        bodies++;
        for(size_t k=i+1;k<j;k++)if(memcmp(records[i].state.data(),records[k].state.data(),24)){
            const auto&a=records[k];const auto&b=records[i];
            out<<int(a.depth)<<" "<<a.word<<" "<<int(b.depth)<<" "<<b.word<<"\n";collisions++;
        }
        i=j;
    }
    cerr<<"paths "<<records.size()<<" bodies "<<bodies<<" collisions "<<collisions<<"\n";
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
