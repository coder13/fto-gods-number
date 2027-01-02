// Exact min-plus union for any number of selected middle witnesses per center.
// Each B row has (center key, two packed scramble halves, two lengths).
// Corner transformations are IDs in the checked labelled permutation group.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
template<class T> void readin(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
struct Rec {uint64_t key;uint16_t g;uint8_t cost;};
int main(int argc,char**argv){
    if(argc!=4)return 2;
    ifstream codec(argv[1],ios::binary),a(argv[2],ios::binary),b(argv[3],ios::binary);
    if(!codec||!a||!b)return 3;
    constexpr int G=11520;
    uint16_t next[G][16];codec.read((char*)next,sizeof(next));
    uint32_t nk;readin(codec,nk);if(nk!=225)throw runtime_error("K");
    vector<uint16_t> kid(nk);vector<uint8_t> kc(nk);
    for(int i=0;i<nk;i++){readin(codec,kid[i]);readin(codec,kc[i]);}
    vector<array<uint16_t,G>> left(nk);
    for(auto& row:left){codec.read((char*)row.data(),2*G);if(!codec)throw runtime_error("table");}
    unordered_map<uint64_t,uint8_t> A;A.reserve(10000000);
    array<uint64_t,24> hist{};array<uint64_t,24> ah{};
    uint64_t key;uint8_t cost;
    while(a.read((char*)&key,8)){
        readin(a,cost);if(!A.emplace(key,cost).second)throw runtime_error("A");
        for(int k:kc)if(cost+k<=23)hist[cost+k]++;
    }
    vector<Rec> rows;rows.reserve(12000000);
    uint64_t raw=0;
    while(b.read((char*)&key,8)){
        uint32_t u,v;uint8_t du,dv;readin(b,u);readin(b,v);readin(b,du);readin(b,dv);
        uint16_t g=0;
        for(int j=0;j<du;j++)g=next[g][(u>>(4*j))&15];
        for(int j=dv-1;j>=0;j--)g=next[g][((v>>(4*j))&15)^8];
        rows.push_back({key,g,uint8_t(du+dv)});raw++;
    }
    sort(rows.begin(),rows.end(),[](const Rec& a,const Rec& b){
        if(a.key!=b.key)return a.key<b.key;
        if(a.g!=b.g)return a.g<b.g;
        return a.cost<b.cost;
    });
    vector<Rec> unique;unique.reserve(rows.size());
    for(auto r:rows)if(unique.empty()||unique.back().key!=r.key||unique.back().g!=r.g)
        unique.push_back(r);
    vector<Rec>().swap(rows);
    array<uint8_t,G> best;best.fill(255);
    vector<uint16_t> touched;touched.reserve(G);
    uint64_t keys=0,shared=0,actions=unique.size(),maxActions=0,states=0;
    for(size_t i=0;i<unique.size();){
        size_t j=i+1;while(j<unique.size()&&unique[j].key==unique[i].key)j++;
        keys++;maxActions=max(maxActions,uint64_t(j-i));
        auto it=A.find(unique[i].key);
        auto offer=[&](int h,int c){
            if(c>23)return;
            if(best[h]==255)touched.push_back(h);
            if(c<best[h])best[h]=c;
        };
        if(it!=A.end()){
            shared++;int ca=it->second;
            for(int k=0;k<nk;k++){
                int c=ca+kc[k];
                if(c<=23){if(!hist[c])throw runtime_error("subtract");hist[c]--;offer(kid[k],c);}
            }
        }
        for(size_t t=i;t<j;t++){
            auto r=unique[t];
            for(int k=0;k<nk;k++)offer(left[k][r.g],r.cost+kc[k]);
        }
        for(int h:touched){hist[best[h]]++;best[h]=255;states++;}
        touched.clear();i=j;
    }
    cout<<"{\"raw_b_rows\":"<<raw<<",\"distinct_b_center_actions\":"<<actions
        <<",\"b_centers\":"<<keys<<",\"shared_a_centers\":"<<shared
        <<",\"max_actions_per_center\":"<<maxActions
        <<",\"b_union_inner_states_at_b_keys\":"<<states<<",\"joint_cost_hist\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<hist[i];}cout<<"]}\n";
}
