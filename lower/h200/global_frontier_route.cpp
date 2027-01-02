// Resolve a projected row to one deterministic shortest setup through 11.
// The input is a stream of legal 36-byte bodies. Output native moves, '-'
// for the solved template, or '?' for no route through the indexed radius.
#include "global_frontier.hpp"
using namespace frontier;
int main()try{
    init();Input in;Ten ten;
    auto has=[&](int d,pair<U,U> k){
        auto [e,v]=k;
        if(d<10)return in.layers[d].has(e,v);
        auto lo=ten.values+ten.offsets[e],hi=ten.values+ten.offsets[e+1];
        return find(lo,hi,v)!=hi;
    };
    State x=solved;
    while(cin.read((char*)x.data()+24,36)){
        auto k=query(x);
        int depth=0;
        while(depth<=10&&!has(depth,k))depth++;
        string path;
        for(int d=depth;d;d--){
            bool found=false;
            for(int m=0;m<16;m++){
                State y;
                for(int i=0;i<60;i++)y[i]=x[moves[m][i]];
                if(!has(d-1,query(y)))continue;
                path+="0123456789abcdef"[m];
                found=true;x=y;break;
            }
            if(!found){
                check(d==11,"missing predecessor");
                path="?";break;
            }
        }
        check(path=="?"||query(x)==query(solved),"projected goal");
        cout<<(path.empty()?"-":path)<<'\n';
    }
    check(cin.eof()&&!cin.gcount(),"truncated input");
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
