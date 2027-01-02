// Exact union of two center/corner product banks, with recorded costs.
// Bank A fixes labelled corners and edges. Bank B fixes edges but may
// permute corners. For each center key, retain distinct corner outcomes
// and their minimum recorded cost. The outer edge factor is added later.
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
int main(int argc,char**argv){
    if(argc!=4)return 2;
    ifstream a(argv[1],ios::binary),b(argv[2],ios::binary),meta(argv[3],ios::binary);
    if(!a||!b||!meta)return 3;
    array<array<uint8_t,24>,16> moves;
    for(auto& m:moves){meta.read((char*)m.data(),24);if(!meta)throw runtime_error("moves");}
    uint32_t nk;readin(meta,nk);
    vector<pair<string,int>> corners;unordered_map<string,int> ci;
    for(uint32_t i=0;i<nk;i++){
        string c(24,' ');meta.read(c.data(),24);uint8_t k;readin(meta,k);
        if(!meta||!ci.emplace(c,k).second)throw runtime_error("corner");
        corners.push_back({c,k});
    }
    unordered_map<uint64_t,uint8_t> centers;centers.reserve(10000000);
    uint64_t key;uint8_t cost;
    while(a.read((char*)&key,8)){readin(a,cost);if(!centers.emplace(key,cost).second)throw runtime_error("A");}
    array<int64_t,24> hist{};
    auto add=[&](int c,int delta){if(c<=23){hist[c]+=delta;if(hist[c]<0)throw runtime_error("negative");}};
    for(auto [key,c]:centers)for(auto& [s,k]:corners)add(c+k,1);
    uint64_t n=0,shared=0,cornerOverlap=0,improved=0;
    while(b.read((char*)&key,8)){
        uint32_t u,v;uint8_t du,dv;
        readin(b,u);readin(b,v);readin(b,du);readin(b,dv);
        int cb=du+dv;auto it=centers.find(key);n++;
        if(it==centers.end()){
            for(auto [s,k]:corners)add(cb+k,1);
            continue;
        }
        shared++;int ca=it->second;
        array<uint8_t,24> p;for(int i=0;i<24;i++)p[i]=i;
        auto apply=[&](int m){auto old=p;for(int i=0;i<24;i++)p[i]=old[moves[m][i]];};
        for(int i=0;i<du;i++)apply((u>>(4*i))&15);
        for(int i=dv-1;i>=0;i--)apply(((v>>(4*i))&15)^8);
        for(auto& [s,k]:corners){
            string t(24,' ');for(int i=0;i<24;i++)t[i]=s[p[i]];
            auto hit=ci.find(t);int bc=cb+k;
            if(hit==ci.end()){add(bc,1);continue;}
            cornerOverlap++;int ac=ca+hit->second;
            if(bc<ac){add(ac,-1);add(bc,1);improved++;}
        }
    }
    cout<<"{\"bank_b_centers\":"<<n<<",\"shared_centers\":"<<shared
        <<",\"shared_center_corner_states\":"<<cornerOverlap
        <<",\"improved_shared_costs\":"<<improved<<",\"joint_cost_hist\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
