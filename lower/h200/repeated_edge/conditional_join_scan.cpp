// Bounded 3+4 join for seven-turn visible-body substitutions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using State=array<uint8_t,60>;
struct Path{State p;uint32_t word;uint8_t n;};
State id;array<State,16> moves;array<uint8_t,256> allow;
State mul(const State&a,const State&b){State c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
uint64_t edge(const State&p){uint64_t k=0;for(int i=24;i<36;i++)k=(k<<4)|(p[i]-24);return k;}
uint64_t needed(const State&a,const State&b){
    uint8_t inv[12];for(int i=24;i<36;i++)inv[a[i]-24]=i-24;
    uint64_t k=0;for(int i=24;i<36;i++)k=(k<<4)|inv[b[i]-24];return k;
}
void gen(vector<Path>&out,const State&p,uint32_t w,int n,int cap){
    out.push_back({p,w,uint8_t(n)});if(n==cap)return;
    for(int m=0;m<16;m++)if(!n||allow[16*(w&15)+m])gen(out,mul(p,moves[m]),(w<<4)|m,n+1,cap);
}
int main(int argc,char**argv)try{
    if(argc!=4)throw runtime_error("model sources output");
    ifstream in(argv[1],ios::binary);in.read((char*)id.data(),60);
    in.read((char*)moves.data(),16*60);in.read((char*)allow.data(),256);if(!in)throw runtime_error("model");
    vector<Path> left,right;gen(left,id,0,0,3);gen(right,id,0,0,4);
    unordered_map<uint64_t,vector<size_t>> index;
    for(size_t i=0;i<right.size();i++)index[edge(right[i].p)].push_back(i);
    ifstream src(argv[2],ios::binary);ofstream out(argv[3]);if(!src||!out)throw runtime_error("files");
    size_t rows=0,windows=0,queries=0,candidates=0,hits=0;State start;uint8_t n;array<uint8_t,23>w;
    while(src.read((char*)start.data(),60)){
        src.read((char*)&n,1);src.read((char*)w.data(),23);if(!src||n>23)throw runtime_error("source");
        State state=start;
        for(int j=0;j+7<=n;j++){
            State p=id;for(int k=0;k<7;k++)p=mul(p,moves.at(w[j+k]));
            State after=mul(state,p);windows++;
            for(const auto&a:left){
                queries++;auto it=index.find(needed(a.p,p));if(it==index.end())continue;
                State mid=mul(state,a.p);
                for(size_t ri:it->second){
                    const auto&b=right[ri];if(a.n+b.n>7)continue;
                    candidates++;bool body=true;
                    for(int k=36;k<60;k++)if(mid[b.p[k]]!=after[k]){body=false;break;}
                    if(!body)continue;
                    bool corner=false;for(int k=0;k<24;k++)if(mid[b.p[k]]!=after[k]){corner=true;break;}
                    if(!corner)continue;
                    out<<rows<<" "<<j<<" "<<int(a.n)<<" "<<a.word<<" "<<int(b.n)<<" "<<b.word<<"\n";hits++;
                }
            }
            state=mul(state,moves[w[j]]);
        }
        rows++;
    }
    cerr<<"left "<<left.size()<<" right "<<right.size()<<" rows "<<rows<<" windows "<<windows
        <<" queries "<<queries<<" candidates "<<candidates<<" hits "<<hits<<"\n";
    if(!out)throw runtime_error("write");
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
