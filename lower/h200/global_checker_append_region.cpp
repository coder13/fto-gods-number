// Count marginal coverage of selected middle states followed by one fixed
// edge-fixing scramble r. The outer edge witness is identical on both sides.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
template<class T>void readin(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Row {uint64_t key;uint32_t u,v;uint8_t du,dv;};
bool readrow(istream& f,Row& r){
    if(!f.read((char*)&r.key,8))return false;
    readin(f,r.u);readin(f,r.v);readin(f,r.du);readin(f,r.dv);return true;
}
int main(int argc,char**argv){
    if(argc!=6)return 2;
    ifstream codec(argv[1],ios::binary),a(argv[2],ios::binary),meta(argv[4],ios::binary);
    if(!codec||!a||!meta)return 3;
    constexpr int G=11520;
    uint16_t next[G][16];codec.read((char*)next,sizeof(next));
    uint32_t nk;readin(codec,nk);if(nk!=225)throw runtime_error("K");
    vector<uint16_t> kid(nk);vector<uint8_t> kc(nk);
    for(int i=0;i<nk;i++){readin(codec,kid[i]);readin(codec,kc[i]);}
    vector<array<uint16_t,G>> left(nk);
    for(auto& row:left){codec.read((char*)row.data(),2*G);if(!codec)throw runtime_error("codec");}
    uint8_t nr;readin(meta,nr);array<uint8_t,32> rword{};
    meta.read((char*)rword.data(),nr);
    array<uint8_t,24> rsites;meta.read((char*)rsites.data(),24);
    if(!meta)throw runtime_error("meta");
    auto transform=[&](uint64_t z){
        uint64_t out=0;
        for(int i=0;i<24;i++)out|=((z>>(2*rsites[i]))&3)<<(2*i);
        return out;
    };
    auto apply=[&](int g,Row w){
        for(int j=0;j<w.du;j++)g=next[g][(w.u>>(4*j))&15];
        for(int j=w.dv-1;j>=0;j--)g=next[g][((w.v>>(4*j))&15)^8];
        return g;
    };
    auto append=[&](int g){for(int j=0;j<nr;j++)g=next[g][rword[j]];return g;};
    struct Source {vector<Row> rows;uint64_t target;};
    unordered_map<uint64_t,Source> source;
    unordered_map<uint64_t,uint64_t> target; // target -> source
    string dir=argv[3];
    {
        ifstream f(dir+"/0.bin",ios::binary);if(!f)throw runtime_error("source shard");
        Row w;while(readrow(f,w))if(mix(w.key)%65536==0){
            auto& s=source[w.key];s.target=transform(w.key);s.rows.push_back(w);
        }
    }
    for(auto& [z,s]:source)if(!target.emplace(s.target,z).second)throw runtime_error("target collision");
    unordered_map<uint64_t,uint8_t> targetA;
    uint64_t key;uint8_t cost;
    while(a.read((char*)&key,8)){
        readin(a,cost);if(target.count(key))targetA.emplace(key,cost);
    }
    unordered_map<uint64_t,vector<Row>> targetB;
    uint64_t scanned=0;
    for(int shard=0;shard<64;shard++){
        ifstream f(dir+"/"+to_string(shard)+".bin",ios::binary);if(!f)throw runtime_error("shard");
        Row w;while(readrow(f,w)){scanned++;if(target.count(w.key))targetB[w.key].push_back(w);}
    }
    array<uint64_t,24> gain{},better{},newhist{};
    array<uint8_t,G> old,best;
    struct Trace {Row w;uint16_t k;};
    array<Trace,G> trace;
    uint64_t samples=0,sourceStates=0,targetPresent=0;
    ofstream sample(argv[5],ios::binary);if(!sample)return 4;
    // Each source key has exactly one target key, by invertibility of r.
    for(auto& [z,s]:source){
        best.fill(255);old.fill(255);
        for(auto w:s.rows){
            int g=apply(0,w);
            for(int k=0;k<nk;k++){
                int c=w.du+w.dv+kc[k];int h=left[k][g];
                if(c<best[h]){best[h]=c;trace[h]={w,uint16_t(k)};}
            }
        }
        uint64_t tz=s.target;
        if(auto it=targetA.find(tz);it!=targetA.end()){
            targetPresent++;
            for(int k=0;k<nk;k++)old[kid[k]]=min<int>(old[kid[k]],it->second+kc[k]);
        }
        if(auto it=targetB.find(tz);it!=targetB.end())for(auto w:it->second){
            int g=apply(0,w);
            for(int k=0;k<nk;k++){
                int c=w.du+w.dv+kc[k],h=left[k][g];old[h]=min<int>(old[h],c);
            }
        }
        for(int h=0;h<G;h++)if(best[h]!=255){
            sourceStates++;
            int c=best[h]+nr,hh=append(h);if(c>23)continue;
            int previous=old[hh];newhist[c]++;
            for(int d=0;d<=23;d++){
                if(c<=d && previous>d)gain[d]++;
                if(c<previous && previous<=d)better[d]++;
            }
            if(c<previous && samples<64){
                auto t=trace[h];sample.write((char*)&z,8);sample.write((char*)&tz,8);
                sample.write((char*)&t.w.u,4);sample.write((char*)&t.w.v,4);
                sample.write((char*)&t.w.du,1);sample.write((char*)&t.w.dv,1);
                sample.write((char*)&t.k,2);uint16_t out=hh;sample.write((char*)&out,2);
                uint8_t cc=c,oo=previous;sample.write((char*)&cc,1);sample.write((char*)&oo,1);
                samples++;
            }
        }
    }
    cout<<"{\"source_keys\":"<<source.size()<<",\"source_inner_states\":"<<sourceStates
        <<",\"target_keys_in_A\":"<<targetPresent<<",\"scanned_join_rows\":"<<scanned
        <<",\"samples\":"<<samples<<",\"gain_by_inner_budget\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<gain[i];}
    cout<<"],\"improvements_by_inner_budget\":[";
    for(int i=0;i<24;i++){if(i)cout<<",";cout<<better[i];}cout<<"]}\n";
}
