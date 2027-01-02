// Complement a fixed outer edge witness u by appending a short edge fixer r.
// For each selected edge, compare against the old fibre after conjugating
// r by u. Distinct edge projections make the outer regions disjoint.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
template<class T>void rd(istream& f,T& x){f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("read");}
uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Row{uint64_t key;uint32_t u,v;uint8_t du,dv;};
bool readrow(istream& f,Row& r){if(!f.read((char*)&r.key,8))return false;rd(f,r.u);rd(f,r.v);rd(f,r.du);rd(f,r.dv);return true;}
struct Outer{vector<uint8_t> u,prime,delta;array<uint8_t,24> sites;};
int main(int argc,char**argv){
    if(argc!=6)return 2;
    ifstream codec(argv[1],ios::binary),a(argv[2],ios::binary),meta(argv[4],ios::binary);
    if(!codec||!a||!meta)return 3;
    constexpr int G=11520;uint16_t next[G][16];codec.read((char*)next,sizeof(next));
    uint32_t nk;rd(codec,nk);if(nk!=225)throw runtime_error("K");
    vector<uint16_t> kid(nk);vector<uint8_t> kc(nk);
    for(int i=0;i<nk;i++){rd(codec,kid[i]);rd(codec,kc[i]);}
    vector<array<uint16_t,G>> left(nk);
    for(auto& row:left){codec.read((char*)row.data(),2*G);if(!codec)throw runtime_error("codec");}
    uint16_t nu;rd(meta,nu);vector<Outer> outer(nu);
    for(auto& o:outer){
        uint8_t n;rd(meta,n);o.u.resize(n);meta.read((char*)o.u.data(),n);
        rd(meta,n);o.prime.resize(n);meta.read((char*)o.prime.data(),n);
        rd(meta,n);o.delta.resize(n);meta.read((char*)o.delta.data(),n);
        meta.read((char*)o.sites.data(),24);if(!meta)throw runtime_error("meta");
    }
    auto transform=[](uint64_t z,const Outer& o){
        uint64_t out=0;for(int i=0;i<24;i++)out|=((z>>(2*o.sites[i]))&3)<<(2*i);return out;
    };
    auto apply=[&](int g,Row w){
        for(int j=0;j<w.du;j++)g=next[g][(w.u>>(4*j))&15];
        for(int j=w.dv-1;j>=0;j--)g=next[g][((w.v>>(4*j))&15)^8];
        return g;
    };
    struct Source{vector<Row> rows;};unordered_map<uint64_t,Source> src;
    string dir=argv[3];
    {ifstream f(dir+"/0.bin",ios::binary);Row w;while(readrow(f,w))
        if(mix(w.key)%65536==0)src[w.key].rows.push_back(w);}
    unordered_set<uint64_t> wanted;
    for(auto& [z,s]:src)for(auto& o:outer)wanted.insert(transform(z,o));
    unordered_map<uint64_t,uint8_t> oldA;
    uint64_t key;uint8_t cost;
    while(a.read((char*)&key,8)){rd(a,cost);if(wanted.count(key))oldA.emplace(key,cost);}
    unordered_map<uint64_t,vector<Row>> oldB;
    uint64_t scanned=0;
    for(int i=0;i<64;i++){
        ifstream f(dir+"/"+to_string(i)+".bin",ios::binary);if(!f)throw runtime_error("shard");
        Row w;while(readrow(f,w)){scanned++;if(wanted.count(w.key))oldB[w.key].push_back(w);}
    }
    ofstream samples(argv[5],ios::binary);if(!samples)throw runtime_error("samples");
    uint64_t gain=0,improved=0,nSamples=0,pairs=0;
    array<uint8_t,G> base,old;
    struct Trace{Row w;uint16_t k;};array<Trace,G> trace;
    for(auto& [z,s]:src){
        base.fill(255);
        for(auto w:s.rows){
            int g=apply(0,w);
            for(int k=0;k<nk;k++){
                int h=left[k][g],c=w.du+w.dv+kc[k];
                if(c<base[h]){base[h]=c;trace[h]={w,uint16_t(k)};}
            }
        }
        for(uint16_t oi=0;oi<nu;oi++){
            auto& o=outer[oi];uint64_t tz=transform(z,o);old.fill(255);
            if(auto it=oldA.find(tz);it!=oldA.end())
                for(int k=0;k<nk;k++)old[kid[k]]=min<int>(old[kid[k]],it->second+kc[k]);
            if(auto it=oldB.find(tz);it!=oldB.end())for(auto w:it->second){
                int g=apply(0,w);
                for(int k=0;k<nk;k++){
                    int h=left[k][g];old[h]=min<int>(old[h],w.du+w.dv+kc[k]);
                }
            }
            pairs++;
            for(int h=0;h<G;h++)if(base[h]!=255){
                int hh=h;for(int m:o.delta)hh=next[hh][m];
                // delta = u m inverse(prime), an edge fixer. Compare absolute costs.
                int c=base[h]+o.u.size()+1;
                int prev=old[hh]==255?255:old[hh]+o.prime.size();
                if(c>23)continue;
                if(prev>23)gain++;
                else if(c<prev)improved++;
                if(c<prev && nSamples<64){
                    auto t=trace[h];uint8_t cc=c,oo=min<int>(255,prev);
                    uint16_t hout=hh;
                    samples.write((char*)&z,8);samples.write((char*)&tz,8);
                    samples.write((char*)&t.w.u,4);samples.write((char*)&t.w.v,4);
                    samples.write((char*)&t.w.du,1);samples.write((char*)&t.w.dv,1);
                    samples.write((char*)&t.k,2);samples.write((char*)&hout,2);
                    samples.write((char*)&oi,2);samples.write((char*)&cc,1);samples.write((char*)&oo,1);
                    nSamples++;
                }
            }
        }
    }
    cout<<"{\"outer_edges\":"<<nu<<",\"source_centers\":"<<src.size()
        <<",\"source_outer_pairs\":"<<pairs<<",\"distinct_target_keys\":"<<wanted.size()
        <<",\"scanned_join_rows\":"<<scanned<<",\"fixed_frame_additional\":"<<gain
        <<",\"improved_existing_costs\":"<<improved<<",\"samples\":"<<nSamples<<"}\n";
}
