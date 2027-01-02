// Whole-side source slices, covering the 864 frozen center-pair holes.
// No edges or corners are searched. Actions include all <=2-turn projections.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U P=369600,H=864,W=(H+63)/64;
using Bits=array<L,W>;
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T>a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
struct Map{
    array<array<U,256>,3> t{};
    Map(const B*p,const B*c){
        for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=p[j];if(i>=12||c[0]>=4||c[1]>=4||c[2]>=4||c[3]>=4)
                throw runtime_error("map");
            t[i/4][v]|=U(c[(v>>(2*(i%4)))&3])<<(2*j);
        }
    }
    U apply(U x)const{return t[0][x&255]|t[1][(x>>8)&255]|t[2][x>>16];}
};
struct Action{array<B,12> p;array<B,4> c;};
struct Row{U x,y;};
U size(const Bits& b){U n=0;for(L v:b)n+=__builtin_popcountll(v);return n;}
int main(int argc,char**argv)try{
    if(argc!=5&&argc!=6)throw runtime_error("codes actions same holes [large-masks-out]");
    auto start=chrono::steady_clock::now();
    auto codes=read<U>(argv[1]);auto acts=read<Action>(argv[2]);
    auto same=read<Row>(argv[3]);auto holes=read<Row>(argv[4]);
    if(codes.size()!=P||holes.size()!=H||acts.empty())throw runtime_error("dimensions");
    vector<U>rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++)rank[codes[i]]=i;
    vector<Map>maps;maps.reserve(acts.size());
    for(auto a:acts)maps.emplace_back(a.p.data(),a.c.data());
    array<vector<U>,24>bys;
    for(U h=0;h<H;h++){
        auto [s,r]=holes[h];if(s>=24||r>=P)throw runtime_error("hole");
        bys[s].push_back(h);
    }
    vector<Bits>cover(P);
    for(U h=0;h<H;h++){
        U r=codes[holes[h].y];
        for(auto& m:maps){
            U t=rank[m.apply(r)];if(t>=P)throw runtime_error("rank");
            cover[t][h>>6]|=L(1)<<(h&63);
        }
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>120)
            throw runtime_error("120-second cap");
    }
    for(auto [r,s]:same){
        if(r>=P||s>=24)throw runtime_error("same");
        for(U h:bys[s])cover[r][h>>6]|=L(1)<<(h&63);
    }
    U maximum=0,nonzero=0;
    for(auto& b:cover){U n=size(b);maximum=max(maximum,n);nonzero+=n!=0;}
    if(argc==6){
        // A pair covering 864 holes needs both masks to have >=360 bits
        // when no candidate can cover more than 504.
        if(maximum>504)throw runtime_error("large-mask threshold invalid");
        ofstream out(argv[5],ios::binary);
        for(U r=0;r<P;r++)if(size(cover[r])>=360){
            out.write((char*)&r,4);
            out.write((char*)cover[r].data(),sizeof(Bits));
        }
        if(!out)throw runtime_error("mask output");
    }
    Bits left;left.fill(~L(0));left.back()=(L(1)<<(H%64))-1;
    cout<<"{\"scope\":\"Center-only whole-side source slices, no destination kernels. "
          "Full source slices remain unproved.\",\"holes\":"<<H
        <<",\"swap_actions\":"<<acts.size()<<",\"same_pairs\":"<<same.size()
        <<",\"nonzero_candidates\":"<<nonzero<<",\"max_single_gain\":"<<maximum
        <<",\"cardinality_lower_bound\":"<<(H+maximum-1)/maximum<<",\"greedy\":[";
    U steps=0;
    while(size(left)){
        U best=0,ix=UINT32_MAX;
        for(U r=0;r<P;r++){
            U n=0;for(U j=0;j<W;j++)n+=__builtin_popcountll(cover[r][j]&left[j]);
            if(n>best){best=n;ix=r;}
        }
        if(!best)break;
        cout<<(steps?",":"")<<"{\"source_rank\":"<<ix<<",\"gain\":"<<best<<"}";
        for(U j=0;j<W;j++)left[j]&=~cover[ix][j];
        steps++;
    }
    cout<<"],\"greedy_sources\":"<<steps<<",\"remaining\":"<<size(left)
        <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
