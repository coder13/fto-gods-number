// Evaluate both corner/palette projections for every corner of each body.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int C=11520,P=369600,S=288;
template<class T> vector<T> load(const string& path) {
    ifstream f(path,ios::binary|ios::ate);
    if(!f)throw runtime_error(path);
    auto n=f.tellg();if(n<0||n%sizeof(T))throw runtime_error("width");
    vector<T> v(size_t(n)/sizeof(T));f.seekg(0);
    f.read(reinterpret_cast<char*>(v.data()),n);
    if(!f)throw runtime_error("read");return v;
}
int main(int argc,char**argv) {
    if(argc!=4&&argc!=6)return 2;
    string bundle=argv[1];
    auto cs=load<uint16_t>(bundle+"/corner-sym-u16le.bin");
    auto side=load<uint16_t>(bundle+"/side-corner-u16le.bin");
    auto dist=load<uint8_t>(bundle+"/distance-u8.bin");
    auto sp=load<uint8_t>(bundle+"/palette-site-u8.bin");
    auto sc=load<uint8_t>(bundle+"/palette-colour-u8.bin");
    auto meta=load<uint8_t>(argv[2]);
    auto bodies=load<array<uint8_t,36>>(argv[3]);
    if(cs.size()!=C*S||side.size()!=C||sp.size()!=S*12||sc.size()!=S*4||
       meta.size()!=12+60+120)throw runtime_error("dimensions");
    vector<int> rep(C),rid(C,-1);
    vector<vector<int>> ties(C);
    int nr=0;
    for(int c=0;c<C;c++){
        auto row=cs.begin()+c*S;
        rep[c]=*min_element(row,row+S);
        if(rep[c]==c)rid[c]=nr++;
        for(int g=0;g<S;g++)if(row[g]==rep[c])ties[c].push_back(g);
    }
    if(dist.size()!=size_t(nr)*P)throw runtime_error("distance size");
    vector<int> ranks(1<<24,-1);
    array<int,12> v{0,0,0,1,1,1,2,2,2,3,3,3};int rank=0;
    do {
        int code=0;for(int j=0;j<12;j++)code|=v[j]<<(2*j);
        ranks[code]=rank++;
    }while(next_permutation(v.begin(),v.end()));
    if(rank!=P)throw runtime_error("rank count");
    auto images=[&](const array<int,12>& p) {
        array<int,S> out;
        for(int g=0;g<S;g++){
            int code=0;
            for(int j=0;j<12;j++)code|=int(sc[g*4+p[sp[g*12+j]]])<<(2*j);
            if(ranks[code]<0)throw runtime_error("palette rank");
            out[g]=ranks[code];
        }
        return out;
    };
    auto h=[&](int c,const array<int,S>& im) {
        int low=P;
        for(int g:ties[c])low=min(low,im[g]);
        int r=rid[rep[c]];if(r<0||low==P)throw runtime_error("canonical");
        return dist[size_t(r)*P+low];
    };
    const uint8_t *sites=meta.data(),*colors=sites+12,*sideP=colors+60,*sideC=sideP+60;
    ofstream masks;int budget=0;
    if(argc==6){budget=stoi(argv[4]);if(budget<0||budget>11)return 3;
        masks.open(argv[5],ios::binary);if(!masks)throw runtime_error("mask output");}
    vector<array<uint32_t,12>> hist(bodies.size());
    for(size_t b=0;b<bodies.size();b++){
        array<int,12> a{},z{};
        for(int j=0;j<12;j++){
            int i=sites[j], k=sideP[i];
            if(i<36||k<36)throw runtime_error("centre site");
            a[j]=colors[bodies[b][i-24]];
            z[j]=colors[sideC[bodies[b][k-24]]];
            if(a[j]>=4||z[j]>=4)throw runtime_error("centre colour");
        }
        auto ai=images(a),bi=images(z);
        array<uint8_t,C/8> mask{};
        for(int c=0;c<C;c++){
            int d=max(h(c,ai),h(side[c],bi));
            if(d>11)throw runtime_error("distance range");
            hist[b][d]++;
            if(argc==6&&d<=budget)mask[c/8]|=uint8_t(1u<<(c%8));
        }
        if(argc==6)masks.write(reinterpret_cast<char*>(mask.data()),mask.size());
    }
    if(argc==6&&!masks)throw runtime_error("mask write");
    cout<<"[";
    for(size_t b=0;b<hist.size();b++){
        if(b)cout<<",";
        cout<<"[";for(int d=0;d<12;d++){if(d)cout<<",";cout<<hist[b][d];}cout<<"]";
    }
    cout<<"]\n";
}
