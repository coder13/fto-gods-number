// Read-only membership probe of the coordinator's frozen factored region.
// Input: 60-byte target states. Output: canonical state and transporter/body/bank IDs.
#include <array>
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using Byte=uint8_t;
using Corner=std::array<Byte,24>;
struct Action { std::array<Byte,60> p,c; };
struct Body { std::array<Byte,36> b; Corner p; };
static void need(bool b){if(!b)throw std::runtime_error("invalid input");}
template<class T> static void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
static std::string key(const Byte* p,size_t n){return std::string((const char*)p,n);}
int main(int argc,char** argv)try {
    need(argc==4||argc==5);
    std::ofstream matches;
    if(argc==5){matches.open(argv[4],std::ios::binary);need(bool(matches));}
    std::ifstream factors(argv[1],std::ios::binary),targets(argv[2],std::ios::binary);
    std::ofstream out(argv[3],std::ios::binary);need(bool(factors)&&bool(targets)&&bool(out));
    std::array<Action,576> gs;
    for(auto& g:gs){read(factors,g.p);read(factors,g.c);}
    uint32_t nk,nb;read(factors,nk);need(nk>=225&&nk<=11520);
    std::unordered_map<std::string,int32_t> bank;
    for(uint32_t i=0;i<nk;i++){Corner c;read(factors,c);need(bank.emplace(key(c.data(),24),i).second);}
    read(factors,nb);need(nb==485857);
    std::vector<Body> bodies(nb);
    std::unordered_map<std::string,uint32_t> index;
    for(uint32_t i=0;i<nb;i++){
        read(factors,bodies[i].b);read(factors,bodies[i].p);
        need(index.emplace(key(bodies[i].b.data(),36),i).second);
        auto p=bodies[i].p;std::sort(p.begin(),p.end());
        for(int j=0;j<24;j++)need(p[j]==j);
    }
    need(factors.peek()==EOF);
    uint64_t n=0,hits=0;
    std::array<Byte,60> x;
    while(targets.read((char*)x.data(),60)){
        std::string best(60,char(127));
        std::array<int32_t,3> hit={-1,-1,-1};
        int32_t bodyMatch=0;
        for(int g=0;g<576;g++){
            auto& a=gs[g];std::string body(36,'\0');
            for(int j=0;j<36;j++){
                int k=a.p[24+j];need(k>=24&&k<60);
                body[j]=char(a.c[x[k]]);
            }
            // Canonical comparison is body first, corner second.
            bool improve=body<=best.substr(0,36);
            auto it=index.find(body);
            if(!improve&&it==index.end())continue;
            Corner c;
            for(int j=0;j<24;j++){
                int k=a.p[j];need(k<24);c[j]=a.c[x[k]];
            }
            if(improve){
                std::string candidate=body+key(c.data(),24);
                if(candidate<best)best=std::move(candidate);
            }
            if(it!=index.end()){
                bodyMatch=1;
                if(argc==5){
                    uint32_t row[3]={uint32_t(n),uint32_t(g),it->second};
                    matches.write((char*)row,sizeof row);
                }
            }
            if(it!=index.end()&&hit[0]<0){
                auto& p=bodies[it->second].p;
                Corner original;
                for(int j=0;j<24;j++)original[p[j]]=c[j];
                auto k=bank.find(key(original.data(),24));
                if(k!=bank.end())hit={g,(int32_t)it->second,k->second};
            }
        }
        need(best.size()==60);
        // Canonical form is body then corner, matching the project key.
        out.write(best.data(),60);out.write((char*)hit.data(),sizeof hit);
        out.write((char*)&bodyMatch,sizeof bodyMatch);
        hits+=hit[0]>=0;n++;
    }
    need(targets.eof()&&targets.gcount()==0&&bool(out));
    std::cerr<<"targets "<<n<<" hits "<<hits<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
