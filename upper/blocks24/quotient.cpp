// Exact distances to the two specified hexagons, free rotations.
// Each coordinate tracks two triples. Edges also retain cyclic order.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using T=array<uint8_t,6>;
struct Action{array<uint8_t,24> p;T colour;uint8_t swap;};
static_assert(sizeof(Action)==31);
constexpr int NE=73920,NA=18480;
void check(bool ok){if(!ok)throw runtime_error("quotient invariant");}

uint32_t key(T x,bool edge){
    for(int j:{0,3}){
        auto a=x.begin()+j;
        if(edge)rotate(a,min_element(a,a+3),a+3);
        else sort(a,a+3);
    }
    uint32_t r=0;
    for(int j:x)r=16*r+j;
    return r;
}
struct Space{
    bool edge;
    vector<T> states;
    unordered_map<uint32_t,int> rank;
    void enumerate(T x,int k,int used){
        if(k==6){
            if(rank.emplace(key(x,edge),states.size()).second)states.push_back(x);
            return;
        }
        for(int j=0;j<12;j++)if(!(used>>j&1)){
            x[k]=j;enumerate(x,k+1,used|(1<<j));
        }
    }
    explicit Space(bool ed):edge(ed){
        enumerate({},0,0);
        check(states.size()==(edge?NE:NA));
    }
    int start()const{return rank.at(key({6,7,8,9,10,11},edge));}
    // The entries are positions of colours (ordered labels for edges).
    // A site pullback advances these positions by its inverse.
    vector<int> table(const Action& g)const{
        array<int,24> inv{};
        for(int i=0;i<24;i++)inv[g.p[i]]=i;
        vector<int> out(states.size());
        for(size_t j=0;j<states.size();j++){
            T y{};
            for(int i=0;i<6;i++){
                if(edge)y[g.colour[i]]=inv[states[j][i]];
                else y[(i+3*g.swap)%6]=inv[states[j][i]+12]-12;
            }
            out[j]=rank.at(key(y,edge));
        }
        auto t=out;sort(t.begin(),t.end());
        for(int j=0;j<(int)t.size();j++)check(t[j]==j);
        return out;
    }
};

#ifndef FTO_PAIR_TYPES_ONLY
int main(int argc,char**argv){
    int ns=argc>1?stoi(argv[1]):48;
    check(ns==12||ns==48);
    Space E(true),A(false);
    vector<vector<int>> em,am,eg,ag;
    for(int i=0;i<16+ns;i++){
        Action g{};
        cin.read((char*)&g,sizeof(g));check(cin.good());
        (i<16?em:eg).push_back(E.table(g));
        (i<16?am:ag).push_back(A.table(g));
    }
    for(int i=0;i<16;i++){
        for(int j=0;j<NE;j++)check(em[i^8][em[i][j]]==j);
        for(int j=0;j<NA;j++)check(am[i^8][am[i][j]]==j);
    }
    vector<int> repr,orbit(NE,-1),toRep(NE,-1),size;
    for(int i=0;i<NE;i++)if(orbit[i]<0){
        int count=0;
        for(auto &g:eg)if(orbit[g[i]]<0){orbit[g[i]]=repr.size();count++;}
        repr.push_back(i);size.push_back(count);
    }
    for(int i=0;i<NE;i++)for(int g=0;g<ns;g++)if(eg[g][i]==repr[orbit[i]]){
        toRep[i]=g;break;
    }
    for(auto x:toRep)check(x>=0);
    // Only tied edges require additional centre canonicalization.
    vector<vector<uint16_t>> canon(repr.size());
    vector<vector<uint8_t>> weight(repr.size());
    uint64_t slots=0,total=0;
    for(size_t i=0;i<repr.size();i++){
        if(size[i]==ns){slots+=NA;total+=NA*ns;continue;}
        vector<int> stabilizer;
        for(int g=0;g<ns;g++)if(eg[g][repr[i]]==repr[i])stabilizer.push_back(g);
        check(stabilizer.size()*size[i]==unsigned(ns));
        weight[i].resize(NA,0);canon[i].resize(NA);
        for(int a=0;a<NA;a++){
            int best=a;
            for(int g:stabilizer)best=min(best,ag[g][a]);
            canon[i][a]=best;
            weight[i][best]++;
            slots+=best==a;total+=size[i];
        }
    }
    check(total==uint64_t(NE)*NA);
    vector<uint8_t> dist(repr.size()*NA,255);
    int base=orbit[E.start()],a0=ag[toRep[E.start()]][A.start()];
    if(!canon[base].empty())a0=canon[base][a0];
    dist[base*NA+a0]=0;
    cout<<"sizes "<<ns<<" "<<repr.size()<<" "<<slots<<" "<<total<<endl;
    uint64_t visited=0,mass=0;
    vector<int> frontier(NA);
    for(int d=0;d<50;d++){
        uint64_t n=0,w=0;
        for(size_t i=0;i<repr.size();i++){
            int len=0;
            for(int a=0;a<NA;a++)if(dist[i*NA+a]==d){
                frontier[len++]=a;
                w+=size[i]*(weight[i].empty()?1:weight[i][a]);
            }
            n+=len;
            if(!len)continue;
            for(int m=0;m<16;m++){
                int e=em[m][repr[i]],dest=orbit[e],g=toRep[e];
                auto row=dist.data()+dest*NA;
                auto &a1=am[m],&a2=ag[g];
                auto &c=canon[dest];
                for(int j=0;j<len;j++){
                    int a=a2[a1[frontier[j]]];
                    if(!c.empty())a=c[a];
                    if(row[a]==255)row[a]=d+1;
                }
            }
        }
        if(!n)break;
        visited+=n;mass+=w;
        cout<<"layer "<<d<<" "<<n<<" "<<w<<endl;
    }
    check(visited==slots&&mass==total);
    // Optional batch of native scrambles. Descend on the unquotiented
    // coordinates so the reported word needs no symmetry transport.
    auto lookup=[&](int e,int a){
        int i=orbit[e];
        int j=ag[toRep[e]][a];
        if(!canon[i].empty())j=canon[i][j];
        return dist[i*NA+j];
    };
    string w,alphabet="0123456789abcdef";
    while(cin>>w){
        int e=E.start(),a=A.start();
        for(char c:w){
            auto m=alphabet.find(c);
            check(m<16);
            e=em[m][e];a=am[m][a];
        }
        int d=lookup(e,a);
        string path;
        for(int k=d;k>0;k--){
            int m=0;
            while(m<16&&lookup(em[m][e],am[m][a])!=k-1)m++;
            check(m<16);path+=alphabet[m];
            e=em[m][e];a=am[m][a];
        }
        cout<<"route "<<w<<" "<<d<<" "<<(path.empty()?"-":path)<<endl;
    }
}
#endif
