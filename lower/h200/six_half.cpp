// Independent probe for six_half.hpp using the twist_packed model.
#include "six_half.hpp"
#include <chrono>
#include <set>
#include <fstream>
#include <iostream>
using namespace sixhalf;
State solved,D,moves[17],pos[G],col[G],controls[4];
Spec spec;
Edge ordinary[BASE];
B corners[11520][24];
Graph graph;
template<class T>void read(std::ifstream& f,T& v){
    check(bool(f.read(reinterpret_cast<char*>(&v),sizeof(v))),"short model");
}
void ball();
int main(){
    std::ifstream f("model",std::ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(unsigned i=0;i<G;i++){read(f,pos[i]);read(f,col[i]);}
    for(auto& x:ordinary){B order;read(f,x);read(f,order);}
    read(f,controls);read(f,spec);const auto nedge=spec.expected;check(f.peek()==EOF,"model tail");
    auto start=std::chrono::steady_clock::now();
    graph.build(ordinary,moves,pos,col,spec);
    std::map<unsigned,unsigned> hist;
    unsigned fixed=0;
    for(unsigned e=0;e<nedge;e++){
        ++hist[1+graph.ties[e].size()];
        fixed+=graph.translatedOut[e][16].to==e;
    }
    std::cout<<"edge orbits "<<graph.edges.size()<<" fixed "<<fixed
             <<" build_s "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    for(auto [order,n]:hist)std::cout<<"stabilizer "<<order<<" edges "<<n<<'\n';
    // Independently scan all actions, including those discarded by
    // first-edge normalization, for each claimed canonical bucket.
    for(U e=0;e<nedge;e++){
        auto x=graph.edges[e];
        std::vector<S> actual;
        for(S h=0;h<4;h++)for(S g=0;g<G;g++){
            if(!spec.active[g])continue;
            unsigned j=0;
            for(;j<12;j++){
                B y=col[g][spec.lifts[h][x[pos[g][24+j]-24]]];
                check(y>=x[j],"nonminimal edge");
                if(y>x[j])break;
            }
            if(j==12&&(g||h))actual.push_back(h*G+g);
        }
        auto expected=graph.ties[e];
        std::sort(expected.begin(),expected.end());
        check(actual==expected,"incomplete stabilizer");
    }
    std::cout<<"full action minima and stabilizers checked "<<nedge*4*(G/2)<<'\n';
    // Check detailed balance, including non-free edges. Every directed
    // physical transition has an inverse, with different orbit weights
    // possible at its two ends.
    for(int t=0;t<2;t++){
        const auto& in=t?graph.translatedIncoming:graph.incoming;
        const auto& out=t?graph.translatedOut:graph.out;
        unsigned n=0,kept=0;
        for(U e=0;e<nedge;e++){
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
        check(n==nedge*16,"link count");
        std::cout<<(t?"translated":"ordinary")<<" reversed and balanced "<<n<<" oriented "<<kept<<'\n';
    }
    ball();
}
using Corn=std::array<B,24>;
std::map<Corn,S> ids;
State maps[8];
State action(const State& x,S a){
    S h=a/G,g=a%G;
    check(h<8&&spec.active[g],"invalid action");
    Corn c;
    std::copy_n(x.begin(),24,c.begin());
    State y;
    const auto& pose=corners[spec.corner[h][ids.at(c)]];
    for(int j=0;j<60;j++){
        int i=pos[g][j];
        y[j]=col[g][i<24?pose[i]:maps[h][x[i]]];
    }
    return y;
}
Edge edge(const State& x){
    Edge e;
    std::copy_n(x.begin()+24,12,e.begin());
    return e;
}
State norm(U e,const State& x){
    check(edge(x)==graph.edges[e],"edge mismatch");
    auto best=x;
    for(auto a:graph.ties[e])best=std::min(best,action(x,a));
    return best;
}
State arc(const State& x,B m,bool translated,bool flip){
    auto e=graph.index.at(code(edge(x)));
    auto a=(translated?graph.translatedOut:graph.out)[e][m];
    State y;
    for(int j=0;j<60;j++)y[j]=x[moves[m][j]];
    auto z=action(y,a.g);
    if(flip){auto v=z;for(int j=0;j<24;j++)z[j]=v[D[j]];}
    return norm(a.to,z);
}
void ball(){
    for(int j=0;j<11520;j++){
        Corn c;
        std::copy_n(corners[j],24,c.begin());
        ids.emplace(c,j);
    }
    for(int h=0;h<8;h++)for(int j=24;j<60;j++)maps[h][solved[j]]=spec.lifts[h][j];
    auto [rep,g]=graph.canonical(edge(solved));
    auto seed=norm(graph.index.at(code(rep)),action(solved,g));
    std::set<State> front{seed},seen{seed};
    for(int d=0;d<=3;d++){
        std::set<State> next;
        auto name=std::to_string(d);
        std::ofstream plain(name,std::ios::binary),a(name+"-0",std::ios::binary),b(name+"-1",std::ios::binary);
        for(auto x:front){
            plain.write((char*)x.data(),60);
            for(bool flip:{false,true}){
                auto y=arc(x,16,true,flip);
                (flip?b:a).write((char*)y.data(),60);
                check(arc(y,16,true,flip)==x,"full involution");
                for(B m=0;m<16;m++){
                    auto z=arc(x,m,false,false);
                    check(arc(x,m,true,flip)==arc(z,16,true,flip),"translated move");
                    if(!flip&&seen.insert(z).second)next.insert(z);
                }
            }
        }
        check(plain.good()&&a.good()&&b.good(),"shell write");
        front.swap(next);
    }
}
