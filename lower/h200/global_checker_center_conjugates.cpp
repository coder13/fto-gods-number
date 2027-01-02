// Project conjugates of every short center-only action to both colour palettes.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<int,12>;
P unit;
P decode(uint64_t n){P p;for(int i=0;i<12;i++)p[i]=(n>>(4*i))&15;return p;}
P mul(const P& a,const P& b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P& a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t color(uint64_t c,const P& p){
    uint64_t z=0;for(int i=0;i<12;i++)z|=((c>>(2*p[i]))&3)<<(2*i);return z;
}
struct G{P a,b;uint32_t word;int len;};
int main(int argc,char**argv){
    if(argc!=2 && argc!=3)return 2;
    for(int i=0;i<12;i++)unit[i]=i;
    uint64_t ca,cb;cin>>ca>>cb;
    array<G,16> moves;
    for(int m=0;m<16;m++)for(auto* p:{&moves[m].a,&moves[m].b})
        for(int& x:*p)cin>>x;
    if(!cin)return 3;
    vector<G> gs{{unit,unit,0,0}};
    for(int m=0;m<16;m++)gs.push_back({moves[m].a,moves[m].b,uint32_t(m),1});
    for(int a=0;a<16;a++)for(int b=0;b<16;b++)
        if(a%8!=b%8)gs.push_back({mul(moves[a].a,moves[b].a),
                                  mul(moves[a].b,moves[b].b),uint32_t(a|(b<<4)),2});
    ifstream f(argv[1],ios::binary);if(!f)return 4;
    unordered_map<uint64_t,uint8_t> best;best[ca|(cb<<24)]=0;
    uint64_t a,b;uint32_t u,v;uint8_t du,dv;
    mt19937 rng(230031);
    struct Sample{uint64_t a,b,key;uint32_t u,v,g;int du,dv,gl;};
    vector<Sample> samples;uint64_t candidates=0,records=0;
    while(f.read((char*)&a,8)){
        f.read((char*)&b,8);f.read((char*)&u,4);f.read((char*)&v,4);
        f.read((char*)&du,1);f.read((char*)&dv,1);if(!f)return 5;
        records++;P pa=decode(a),pb=decode(b);
        for(const auto& g:gs){
            P x=mul(mul(g.a,pa),inv(g.a)),y=mul(mul(g.b,pb),inv(g.b));
            uint64_t key=color(ca,x)|(color(cb,y)<<24);
            uint8_t cost=du+dv+2*g.len;
            auto [it,ok]=best.emplace(key,cost);
            if(!ok&&cost<it->second)it->second=cost;
            candidates++;
            if(ok && (samples.size()<128 || rng()%100000==0) && samples.size()<512)
                samples.push_back({a,b,key,u,v,g.word,du,dv,g.len});
        }
    }
    if(!f.eof())return 6;
    if(argc==3) {
        ofstream out(argv[2],ios::binary);
        for(auto [key,cost]:best) {
            out.write((char*)&key,8);out.write((char*)&cost,1);
        }
        if(!out)return 7;
    }
    array<uint64_t,17> hist{};
    for(auto [key,c]:best){if(c>16)throw runtime_error("cost");hist[c]++;}
    cout<<"{\"records\":"<<records<<",\"conjugates\":"<<candidates<<",\"distinct\":"<<best.size()
        <<",\"hist\":[";
    for(int i=0;i<17;i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"],\"samples\":[";
    bool first=true;for(auto s:samples){
        if(!first)cout<<",";first=false;
        cout<<"["<<s.a<<","<<s.b<<","<<s.u<<","<<s.du<<","<<s.v<<","<<s.dv
            <<","<<s.g<<","<<s.gl<<","<<s.key<<"]";
    }
    cout<<"]}\n";
}
