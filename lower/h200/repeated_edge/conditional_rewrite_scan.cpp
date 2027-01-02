// Find six-turn replacements preserving the actual edge/centre colours.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using State=array<uint8_t,60>;
struct Record{State p;uint32_t word;uint8_t depth;};
State identity;array<State,16> moves;array<uint8_t,256> allow;
vector<Record> paths;
State mul(const State&a,const State&b){State c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
void visit(const State&p,uint32_t w,int n){
    paths.push_back({p,w,uint8_t(n)});
    if(n==6)return;
    for(int m=0;m<16;m++)if(!n||allow[16*(w&15)+m])visit(mul(p,moves[m]),(w<<4)|m,n+1);
}
int cmpedge(const State&a,const State&b){return memcmp(a.data()+24,b.data()+24,12);}
int main(int argc,char**argv)try{
    if(argc!=4)throw runtime_error("model sources output");
    for(int i=0;i<60;i++)identity[i]=i;
    ifstream in(argv[1],ios::binary);in.read((char*)identity.data(),60);
    in.read((char*)moves.data(),16*60);in.read((char*)allow.data(),256);
    if(!in)throw runtime_error("model");
    paths.reserve(6295329);visit(identity,0,0);
    sort(paths.begin(),paths.end(),[](const Record&a,const Record&b){
        int e=cmpedge(a.p,b.p);if(e)return e<0;
        e=memcmp(a.p.data(),b.p.data(),60);if(e)return e<0;
        if(a.depth!=b.depth)return a.depth<b.depth;return a.word<b.word;
    });
    paths.erase(unique(paths.begin(),paths.end(),[](const Record&a,const Record&b){return a.p==b.p;}),paths.end());
    ifstream src(argv[2],ios::binary);ofstream out(argv[3]);if(!src||!out)throw runtime_error("files");
    size_t rows=0,windows=0,tests=0,hits=0;State start;uint8_t n;array<uint8_t,23>w;
    while(src.read((char*)start.data(),60)){
        src.read((char*)&n,1);src.read((char*)w.data(),23);if(!src||n>23)throw runtime_error("source");
        State state=start;
        for(int j=0;j+6<=n;j++){
            State p=identity;for(int k=0;k<6;k++){if(w[j+k]>=16)throw runtime_error("move");p=mul(p,moves[w[j+k]]);}
            State after=mul(state,p);windows++;
            auto it=lower_bound(paths.begin(),paths.end(),p,[](const Record&a,const State&b){return cmpedge(a.p,b)<0;});
            for(;it!=paths.end()&&!cmpedge(it->p,p);++it){
                tests++;
                bool body=true;for(int k=36;k<60;k++)if(state[it->p[k]]!=after[k]){body=false;break;}
                if(!body)continue;
                bool corner=false;for(int k=0;k<24;k++)if(state[it->p[k]]!=after[k]){corner=true;break;}
                if(corner){out<<rows<<" "<<j<<" "<<int(it->depth)<<" "<<it->word<<"\n";hits++;}
            }
            State next=mul(state,moves[w[j]]);state=next;
        }
        rows++;
    }
    cerr<<"paths "<<paths.size()<<" rows "<<rows<<" windows "<<windows<<" candidates "<<tests<<" hits "<<hits<<"\n";
    if(!out)throw runtime_error("write");
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
