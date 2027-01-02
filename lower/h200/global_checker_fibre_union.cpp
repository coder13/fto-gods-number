// Union of two constructive center projections, keeping minimum recorded cost.
#include <algorithm>
#include <array>
#include <vector>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
using namespace std;
int main(int argc,char**argv){
    if(argc!=4)return 2;
    ifstream a(argv[1],ios::binary),b(argv[2],ios::binary);ofstream out(argv[3],ios::binary);
    if(!a||!b||!out)return 3;
    unordered_map<uint64_t,uint8_t> d;d.reserve(12000000);
    uint64_t key;uint8_t cost;uint64_t na=0,nb=0,overlap=0,improved=0;
    while(a.read((char*)&key,8)){
        a.read((char*)&cost,1);if(!a||!d.emplace(key,cost).second)throw runtime_error("first");na++;
    }
    while(b.read((char*)&key,8)){
        // Fibre records contain a key and two packed words plus their lengths.
        uint32_t u,v;uint8_t du,dv;b.read((char*)&u,4);b.read((char*)&v,4);
        b.read((char*)&du,1);b.read((char*)&dv,1);if(!b)throw runtime_error("second");
        cost=du+dv;auto [it,ok]=d.emplace(key,cost);
        if(!ok){overlap++;if(cost<it->second){it->second=cost;improved++;}}
        nb++;
    }
    array<uint64_t,24> hist{};
    vector<pair<uint64_t,uint8_t>> rows(d.begin(),d.end());
    sort(rows.begin(),rows.end());
    for(auto [k,c]:rows){if(c>=24)throw runtime_error("cost");hist[c]++;
        out.write((char*)&k,8);out.write((char*)&c,1);}
    if(!out)throw runtime_error("output");
    cout<<"{\"first\":"<<na<<",\"second\":"<<nb<<",\"overlap\":"<<overlap
        <<",\"improved\":"<<improved<<",\"distinct\":"<<d.size()<<",\"hist\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
