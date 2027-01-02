// Center-only source-slice selection for the 864 missing projections.
// The work is bounded to the existing move/kernel maps. No edge search occurs.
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
struct Kernel{B s,c;array<B,12> p;};
struct Action{array<B,12> p;array<B,4> col;};
struct Hole{U s,r;};
using Bits=array<L,W>;
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T> a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
struct Lut{
    array<array<U,256>,3> t{};
    Lut(array<B,12> p,array<B,4> col){
        for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=p[j];if(i>=12)throw runtime_error("permutation");
            t[i/4][v]|=U(col[(v>>(2*(i%4)))&3])<<(2*j);
        }
    }
    U apply(U x)const{return t[0][x&255]|t[1][(x>>8)&255]|t[2][x>>16];}
};
int main(int argc,char**argv)try{
    if(argc!=7&&argc!=8)throw runtime_error("codes kernels actions holes same cap [max-kernel-cost]");
    auto codes=read<U>(argv[1]);auto kernels=read<Kernel>(argv[2]);auto actions=read<Action>(argv[3]);
    auto holes=read<Hole>(argv[4]);auto same=read<array<U,2>>(argv[5]);
    // argv[6] is an explicit cap in seconds.
    double cap=stod(argv[6]);U maxcost=argc==8?stoul(argv[7]):5;
    if(codes.size()!=P||kernels.size()!=24*97||actions.size()!=4608||holes.size()!=H)
        throw runtime_error("dimensions");
    vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++)rank[codes[i]]=i;
    array<B,4> unit{0,1,2,3};
    vector<Lut> maps;maps.reserve(actions.size());
    for(auto a:actions)maps.emplace_back(a.p,a.col);
    array<vector<Lut>,24> inv;
    for(auto k:kernels){
        if(k.s>=24)throw runtime_error("kernel");
        if(k.c>maxcost)continue;
        array<B,12> p;for(U j=0;j<12;j++){if(k.p[j]>=12)throw runtime_error("kernel perm");p[k.p[j]]=j;}
        inv[k.s].emplace_back(p,unit);
    }
    vector<Bits> cover(P);auto start=chrono::steady_clock::now();
    array<vector<U>,24> bys;
    for(U h=0;h<H;h++){
        auto x=holes[h];if(x.s>=24||x.r>=P)throw runtime_error("hole");bys[x.s].push_back(h);
        for(auto& k:inv[x.s]){
            U r=k.apply(codes[x.r]);
            for(auto& a:maps){
                U t=rank[a.apply(r)];if(t>=P)throw runtime_error("rank");
                cover[t][h>>6]|=L(1)<<(h&63);
            }
        }
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap)
            throw runtime_error("time cap");
    }
    for(auto [t,s]:same){
        if(t>=P||s>=24)throw runtime_error("same side");
        for(U h:bys[s])cover[t][h>>6]|=L(1)<<(h&63);
    }
    U maxone=0,nonzero=0;
    auto size=[](const Bits& b){U n=0;for(L v:b)n+=__builtin_popcountll(v);return n;};
    for(auto& b:cover){U n=size(b);maxone=max(maxone,n);nonzero+=n!=0;}
    Bits remaining;remaining.fill(~L(0));remaining.back()=(L(1)<<(H%64))-1;
    cout<<"{\"scope\":\"Center-only greedy repair using arbitrary additional source palettes. "
          "Each palette denotes an entire unpriced slice; no edge or corner certificates.\","
        <<"\"max_kernel_cost\":"<<maxcost<<",\"holes\":"<<H<<",\"nonzero_candidates\":"<<nonzero<<",\"max_single_gain\":"<<maxone
        <<",\"cardinality_lower_bound\":"<<(H+maxone-1)/maxone<<",\"greedy\":[";
    U steps=0;
    while(size(remaining)){
        U best=0,ix=UINT32_MAX;
        for(U t=0;t<P;t++){
            U n=0;for(U j=0;j<W;j++)n+=__builtin_popcountll(cover[t][j]&remaining[j]);
            if(n>best){best=n;ix=t;}
        }
        if(!best)break;
        cout<<(steps?",":"")<<"{\"source_rank\":"<<ix<<",\"gain\":"<<best<<"}";
        for(U j=0;j<W;j++)remaining[j]&=~cover[ix][j];
        steps++;
    }
    cout<<"],\"greedy_sources\":"<<steps<<",\"remaining\":"<<size(remaining)
        <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
