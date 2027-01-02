// Fixed-frame intersection of two selected products. No symmetry expansion.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
template<class T> void readin(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
template<size_t N> void readarr(istream& f,array<uint8_t,N>& a){f.read((char*)a.data(),N);if(!f)throw runtime_error("read array");}
int main(int argc,char**argv){
    if(argc!=6)return 2;
    ifstream meta(argv[1],ios::binary),f(argv[2],ios::binary),paths(argv[3],ios::binary),
             centers(argv[4],ios::binary);
    ofstream hits(argv[5],ios::binary);
    if(!meta||!f||!paths||!centers||!hits)return 3;
    array<uint8_t,60> solved;readarr(meta,solved);
    array<array<uint8_t,60>,16> moves;for(auto& m:moves)readarr(meta,m);
    array<uint8_t,24> sites;readarr(meta,sites);
    array<array<int,256>,2> label{};for(int j=0;j<2;j++){
        array<uint8_t,12> vals;for(int k=0;k<12;k++)vals[k]=solved[sites[12*j+k]];
        sort(vals.begin(),vals.end());int n=0;
        for(int k=0;k<12;k++)if(!k||vals[k]!=vals[k-1])label[j][vals[k]]=n++;
        if(n!=4)throw runtime_error("palette");
    }
    uint32_t nk;readin(meta,nk);unordered_map<string,int> corner;
    for(uint32_t i=0;i<nk;i++){array<uint8_t,24> c;readarr(meta,c);uint8_t d;readin(meta,d);
        corner.emplace(string((char*)c.data(),24),d);}
    unordered_map<uint64_t,uint8_t> center;center.reserve(10000000);
    uint64_t key;uint8_t cost;
    while(centers.read((char*)&key,8)){readin(centers,cost);if(!center.emplace(key,cost).second)throw runtime_error("duplicate center");}
    // The source format starts with 576 (site,color) transformations.
    f.seekg(576*120);uint32_t nc;readin(f,nc);
    vector<array<uint8_t,24>> corners(nc);for(auto& c:corners)readarr(f,c);
    if(nc!=corner.size())throw runtime_error("corner count");
    for(auto c:corners)if(!corner.count(string((char*)c.data(),24)))throw runtime_error("corner set");
    uint32_t nb;readin(f,nb);
    uint64_t bodyhits=0,total=0,centerpass=0,edgechecks=0;
    array<uint64_t,24> hist{};
    for(uint32_t b=0;b<nb;b++){
        array<uint8_t,36> body;array<uint8_t,24> pc;readarr(f,body);readarr(f,pc);
        uint64_t w;uint8_t len;readin(paths,w);readin(paths,len);
        array<uint8_t,60> p,inv;for(int i=0;i<60;i++)p[i]=i;
        for(int j=0;j<len;j++){
            int m=(w>>(4*j))&15;auto old=p;
            for(int i=0;i<60;i++)p[i]=old[moves[m][i]];
        }
        for(int i=0;i<60;i++)inv[p[i]]=i;
        for(int i=24;i<36;i++)if(body[inv[i]-24]!=solved[i])throw runtime_error("edge descent orientation");
        edgechecks++;
        uint64_t ck=0;
        for(int j=0;j<2;j++)for(int k=0;k<12;k++){
            int i=sites[12*j+k],src=inv[i];
            ck|=uint64_t(label[j][body[src-24]])<<(2*(12*j+k));
        }
        auto it=center.find(ck);if(it==center.end()||len+it->second>23)continue;
        centerpass++;
        bool any=false;
        for(uint32_t c=0;c<nc;c++){
            string residual(24,' ');
            for(int i=0;i<24;i++)residual[i]=corners[c][pc[inv[i]]];
            auto kt=corner.find(residual);if(kt==corner.end())continue;
            int d=len+it->second+kt->second;if(d>23)continue;
            any=true;total++;hist[d]++;
            // Each hit identifies the source body and corner row.
            hits.write((char*)&b,4);hits.write((char*)&c,4);
            hits.write((char*)&len,1);hits.write((char*)&it->second,1);
            uint8_t k=kt->second;hits.write((char*)&k,1);
        }
        bodyhits+=any;
    }
    if(paths.peek()!=EOF||f.peek()!=EOF||!hits)throw runtime_error("trailing data");
    cout<<"{\"symbolic_bodies\":"<<nb<<",\"edge_checks\":"<<edgechecks
        <<",\"center_budget_pass_bodies\":"<<centerpass<<",\"bodies_with_hits\":"<<bodyhits
        <<",\"fixed_frame_intersection\":"<<total<<",\"cost_hist\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
