// Independent probe for six_graph.hpp using the twist_packed model.
#include "six_graph.hpp"
#include <chrono>
#include <fstream>
#include <iostream>
using namespace sixgraph;
State solved,D,moves[17],pos[G],col[G],controls[4],lifts[16];
Edge ordinary[BASE];
B corners[11520][24];
Graph graph;
template<class T>void read(std::ifstream& f,T& v){
    check(bool(f.read(reinterpret_cast<char*>(&v),sizeof(v))),"short model");
}
int main(){
    std::ifstream f("model",std::ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(unsigned i=0;i<G;i++){read(f,pos[i]);read(f,col[i]);}
    for(auto& x:ordinary){B order;read(f,x);read(f,order);}
    read(f,controls);read(f,lifts);check(f.peek()==EOF,"model tail");
    auto start=std::chrono::steady_clock::now();
    graph.build(ordinary,moves,pos,col,lifts);
    std::map<unsigned,unsigned> hist;
    unsigned fixed=0;
    for(unsigned e=0;e<N;e++){
        ++hist[1+graph.ties[e].size()];
        fixed+=graph.translatedOut[e][16].to==e;
    }
    std::cout<<"edge orbits "<<graph.edges.size()<<" fixed "<<fixed
             <<" build_s "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    for(auto [order,n]:hist)std::cout<<"stabilizer "<<order<<" edges "<<n<<'\n';
    // Independently scan all actions, including those discarded by
    // first-edge normalization, for each claimed canonical bucket.
    for(S e=0;e<N;e++){
        auto x=graph.edges[e];
        std::vector<S> actual;
        for(S h=0;h<8;h++)for(S g=0;g<G;g++){
            unsigned j=0;
            for(;j<12;j++){
                B y=col[g][lifts[h][x[pos[g][24+j]-24]]];
                check(y>=x[j],"nonminimal edge");
                if(y>x[j])break;
            }
            if(j==12&&(g||h))actual.push_back(h*G+g);
        }
        auto expected=graph.ties[e];
        std::sort(expected.begin(),expected.end());
        check(actual==expected,"incomplete stabilizer");
    }
    std::cout<<"full action minima and stabilizers checked "<<N*8*G<<'\n';
    // Check detailed balance, including non-free edges. Every directed
    // physical transition has an inverse, with different orbit weights
    // possible at its two ends.
    for(int t=0;t<2;t++){
        const auto& in=t?graph.translatedIncoming:graph.incoming;
        const auto& out=t?graph.translatedOut:graph.out;
        unsigned n=0,kept=0;
        for(S e=0;e<N;e++){
            for(auto l:in[e]){
                ++n;kept+=l.from<=e;
                auto a=out[l.from][l.m];
                check(a.to==e&&a.g==l.g,"incoming mismatch");
                unsigned i=0,j=0;
                for(int m=0;m<16;m++){
                    i+=out[l.from][m].to==e;
                    j+=out[e][m].to==l.from;
                }
                check(i*(1+graph.ties[e].size())==j*(1+graph.ties[l.from].size()),"balance");
            }
        }
        check(n==N*16,"link count");
        std::cout<<(t?"translated":"ordinary")<<" reversed and balanced "<<n<<" oriented "<<kept<<'\n';
    }
}
