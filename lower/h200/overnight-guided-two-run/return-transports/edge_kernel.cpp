// Enumerate physical words ≤6 whose edge permutation is the identity.
// The result is independent of the edge arrangement of any input state.
#define GUIDE_LIBRARY
#include "../guided.cpp"
#include <map>
namespace kernel {
using namespace guide;
struct Search{
    vector<U> next[17],word;const string hex="0123456789abcdef";
    map<string,pair<U,string>> found;array<L,7> nodes{},hits{};
    Search(){
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    void visit(const Edge12& e,U last){
        U d=word.size();nodes[d]++;bool ok=true;
        for(U i=0;i<12;i++)if(e[i]!=i){ok=false;break;}
        if(ok){
            hits[d]++;State p=moves[16];string w;
            for(U m:word){p=mul(p,moves[m]);w+=hex[m];}
            string k=bytes(p,0,60);auto it=found.find(k);
            if(it==found.end()||d<it->second.first)found[k]={d,w};
        }
        if(d==6)return;
        for(U m:next[last]){word.push_back(m);visit(edgeMove(e,m),m);word.pop_back();}
    }
};
}
int main(int argc,char**argv)try{
    using namespace kernel;
    check(argc==3,"model output.tsv");threads=2;many::init(argv[1],"/dev/null",0);
    Edge12 id;for(U i=0;i<12;i++)id[i]=i;
    Search s;s.visit(id,16);
    ofstream out(argv[2]);check(bool(out),"output");
    const char* h="0123456789abcdef";
    array<L,7> hist{};
    for(auto& [p,v]:s.found){
        hist[v.first]++;out<<v.first<<"\t"<<(v.second.empty()?"-":v.second)<<"\t";
        for(B b:p)out<<h[b>>4]<<h[b&15];out<<"\n";
    }
    cerr<<"{\"scope\":\"All locally reduced words ≤6 with identity edge permutation; unique full positional actions at minimum word cost.\",\"actions\":"<<s.found.size()<<",\"by_depth\":[";
    for(U i=0;i<=6;i++)cerr<<(i?",":"")<<"{\"depth\":"<<i<<",\"words\":"<<s.nodes[i]
        <<",\"edge_identity_words\":"<<s.hits[i]<<",\"min_cost_actions\":"<<hist[i]<<"}";
    cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
