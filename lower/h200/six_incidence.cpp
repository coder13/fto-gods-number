#ifdef __clang__
#pragma clang diagnostic ignored "-Wreturn-type"
#endif
#define main lifted_reference
#include "six_lifted_shell.cpp"
#undef main
#include <map>
#include <set>
using Label=pair<U,L>;
struct Incidence{U e;S g;B v;};
State target;
Target variants[8];
vector<Incidence> reverseEdges[N];
void graph(){
    for(U e=0;e<N;e++)
        for(B v=0;v<8;v++){
            Edge raw;
            for(int j=0;j<12;j++)raw[j]=variants[v].t[edges[e][j]];
            auto [a,g]=canonical(raw);
            U f=edgeId.at(edgeCode(a));
            reverseEdges[f].push_back({e,g,v});
        }
    map<U,U> degrees,sources;
    L high=0,card=0,repeat=0;
    for(U f=0;f<N;f++){
        set<U> from;
        L weight=0;
        for(auto x:reverseEdges[f]){
            from.insert(x.e);
            weight+=48/orderH[x.e];
        }
        check(weight*orderH[f]==384,"incidence mass");
        auto n=reverseEdges[f].size();
        degrees[n]++;sources[from.size()]++;
        if(n>8)high+=n;
        card+=n;repeat+=n-from.size();
    }
    cout<<"degree";for(auto [u,w]:degrees)cout<<" "<<u<<"="<<w;
    cout<<"\nsources";for(auto [u,w]:sources)cout<<" "<<u<<"="<<w;
    cout<<"\ntotal "<<card<<" repeat "<<repeat<<" excess-degree incidences "<<high<<endl;
}
Label ordinary(State z){
    Edge raw;copy_n(z.begin()+24,12,raw.begin());
    auto [a,g]=canonical(raw);U f=edgeId.at(edgeCode(a));
    return {f,normalize(f,pack(mul(col[g],mul(z,pos[g]))))};
}
void direct(set<Label>& all,State x,int d){
    all.insert(ordinary(x));
    if(d)for(int i=0;i<16;i++)direct(all,mul(x,moves[i]),d-1);
}
void validate(){
    set<Label> brute,stream;
    for(auto r:rot)direct(brute,mul(target,r),4);
    Front front(N);
    Lift root{pack(solved),0,{}};iota(root.site.begin(),root.site.end(),0);
    front[edgeOf(solved)].push_back(root);
    for(U d=1;d<=4;d++)labeled::expand(d,[&](U e,const vector<Lift>& v){
        front[e].insert(front[e].end(),v.begin(),v.end());
    });
    U tied=0;
    for(U f=0;f<N;f++)for(auto j:reverseEdges[f])for(auto& x:front[j.e]){
        auto& t=variants[j.v];
        S k=symCorner[j.g][t.pose[x.row>>48]];
        L z=L(k)<<48;
        for(int i=0;i<24;i++){
            auto u=col[j.g][t.t[x.site[pos[j.g][59-i]-36]+36]];
            z|=L(digit[u-36])<<(2*i);
        }
        stream.emplace(f,normalize(f,z));
        tied+=orderH[f]>1;
    }
    cout<<"direct "<<brute.size()<<" transposed "<<stream.size()<<" tied comparisons "<<tied<<endl;
    check(brute==stream,"different endpoint sets");
}
#include "six_incidence_stream.hpp"
int main(int argc,char** argv){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);read(f,target);
    for(auto& i:variants){read(f,i.t);read(f,i.pose);}
    check(f.peek()==EOF,"input");
    buildMoves();buildGraph();setup();
    graph();validate();if(argc==2)testStream(stoull(argv[1]));cout<<"passed seconds "<<seconds()<<endl;
}
