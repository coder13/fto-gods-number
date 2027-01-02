// Exact set cover of the center-only projections by named source palettes.
// This does not search for physical solutions or credit full states.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;
constexpr U P=369600,S=24,A=4608;
struct Kernel{B s,c;array<B,12> p;};
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T> a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
int main(int argc,char**argv)try{
    if(argc!=5)throw runtime_error("codes.bin kernels.bin sources.bin same-side.bin");
    auto codes=read<U>(argv[1]);auto kernels=read<Kernel>(argv[2]);auto sources=read<U>(argv[3]);
    auto same=read<array<B,2>>(argv[4]);
    if(codes.size()!=P||kernels.size()!=S*97||sources.size()!=S*A)throw runtime_error("dimensions");
    vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++){if(rank[codes[i]]!=UINT32_MAX)throw runtime_error("code");rank[codes[i]]=i;}
    array<vector<Kernel>,S> ks;
    for(auto k:kernels){if(k.s>=S)throw runtime_error("kernel");ks[k.s].push_back(k);}
    // owner[target][opposite palette] is the bit mask of source palettes.
    array<vector<U>,S> owner;for(auto& row:owner)row.resize(P);
    for(U s=0;s<S;s++)for(auto k:ks[s]){
        array<array<U,256>,3> lut{};
        for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=k.p[j];if(i>=12)throw runtime_error("permutation");
            lut[i/4][v]|=((v>>(2*(i%4)))&3)<<(2*j);
        }
        for(U t=0;t<S;t++)for(U a=0;a<A;a++){
            U r=sources[t*A+a];if(r>=P)throw runtime_error("source");
            U c=codes[r],d=rank[lut[0][c&255]|lut[1][(c>>8)&255]|lut[2][c>>16]];
            if(d>=P)throw runtime_error("rank");owner[s][d]|=1u<<t;
        }
    }
    // A same-side one-move route leaves the opposite coloring unrestricted.
    for(auto [t,s]:same){
        if(t>=S||s>=S)throw runtime_error("same-side");
        for(U& m:owner[s])m|=1u<<t;
    }
    constexpr U N=1u<<S,ALL=N-1;
    vector<B> bad(N);U unowned=0,distinct=0;
    cout<<"{\"scope\":\"Center-only cover by named source palettes through one move and "
          "frozen 0/4/5 destination kernels. No full-state certificates.\",\"targets\":[";
    for(U s=0;s<S;s++){
        U zero=0,minowners=S,maxowners=0;
        for(U m:owner[s]){
            if(!m)zero++;
            U n=__builtin_popcount(m);minowners=min(minowners,n);maxowners=max(maxowners,n);
            if(!bad[m]){bad[m]=1;distinct++;}
        }
        unowned+=zero;
        cout<<(s?",":"")<<"{\"slice\":"<<s<<",\"unowned\":"<<zero
            <<",\"min_sources_per_palette\":"<<minowners<<",\"max_sources_per_palette\":"<<maxowners
            <<",\"unowned_ranks\":[";
        bool first=true;
        for(U i=0;i<P;i++)if(!owner[s][i]){cout<<(first?"":",")<<i;first=false;}
        cout<<"]}";
    }
    cout<<"],\"distinct_owner_masks\":"<<distinct<<",\"unowned\":"<<unowned;
    if(unowned){cout<<",\"cover_exists\":false}\n";return 0;}
    // A source set covers iff its complement contains no owner mask.
    for(U bit=1;bit<N;bit<<=1)
        for(U base=0;base<N;base+=2*bit)
            for(U j=0;j<bit;j++)bad[base+bit+j]|=bad[base+j];
    U best=S+1,n=0;vector<U> examples;
    for(U chosen=0;chosen<N;chosen++)if(!bad[ALL^chosen]){
        U size=__builtin_popcount(chosen);
        if(size<best){best=size;n=0;examples.clear();}
        if(size==best){n++;if(examples.size()<8)examples.push_back(chosen);}
    }
    cout<<",\"cover_exists\":true,\"minimum_source_palettes\":"<<best
        <<",\"minimum_covers\":"<<n<<",\"example_masks\":[";
    for(U i=0;i<examples.size();i++)cout<<(i?",":"")<<examples[i];
    cout<<"]}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
