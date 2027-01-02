// Count opposite-center palettes reachable after the frozen one-move
// normalization and a destination-local kernel of cost 0, 4 or 5.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;
constexpr U P=369600;
struct Route{U q,s,e,r,a;};
struct Kernel{B s,c;array<B,12> p;};
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T> a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
int main(int argc,char**argv)try{
    if(argc!=4)throw runtime_error("codes.bin kernels.bin routes.bin");
    auto codes=read<U>(argv[1]);auto kernels=read<Kernel>(argv[2]);auto routes=read<Route>(argv[3]);
    if(codes.size()!=P||kernels.size()!=24*97||routes.size()!=24*4608)throw runtime_error("dimensions");
    vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++){if(rank[codes[i]]!=UINT32_MAX)throw runtime_error("duplicate");rank[codes[i]]=i;}
    array<vector<Kernel>,24> ks;
    for(auto k:kernels){if(k.s>=24)throw runtime_error("kernel");ks[k.s].push_back(k);}
    array<vector<U>,24> rs;
    array<array<bool,4608>,24> seenA{};
    array<vector<bool>,24> seenR;
    for(auto& x:seenR)x.resize(P);
    for(auto r:routes){
        if(r.s>=24||r.r>=P||r.a>=4608||seenA[r.s][r.a]||seenR[r.s][r.r])
            throw runtime_error("route uniqueness");
        seenA[r.s][r.a]=true;seenR[r.s][r.r]=true;rs[r.s].push_back(r.r);
    }
    cout<<"{\"scope\":\"Center-only projection from named source palette 0, "
          "one move, side-swap normalization and frozen cost 0/4/5 destination kernels.\",\"targets\":[";
    for(U s=0;s<24;s++){
        vector<B> hits(P);
        for(auto k:ks[s]){
            array<array<U,256>,3> lut{};
            for(U j=0;j<12;j++)for(U v=0;v<256;v++){
                U src=k.p[j];if(src>=12)throw runtime_error("kernel permutation");
                lut[src/4][v]|=((v>>(2*(src%4)))&3)<<(2*j);
            }
            for(U r:rs[s]){
                U c=codes[r],out=lut[0][c&255]|lut[1][(c>>8)&255]|lut[2][c>>16];
                U d=rank[out];if(d>=P)throw runtime_error("rank");hits[d]++;
            }
        }
        array<U,98> hist{};
        for(B v:hits){if(v>=hist.size())throw runtime_error("multiplicity");hist[v]++;}
        cout<<(s?",":"")<<"{\"slice\":"<<s<<",\"initial_palettes\":"<<rs[s].size()
            <<",\"reachable\":"<<P-hist[0]<<",\"missing\":"<<hist[0]<<",\"multiplicity_hist\":[";
        for(U i=0;i<hist.size();i++)cout<<(i?",":"")<<hist[i];
        cout<<"]}";
    }
    cout<<"]}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
