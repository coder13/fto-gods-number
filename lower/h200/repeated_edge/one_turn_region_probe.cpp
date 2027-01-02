// Exact body projection matches after zero or one target-side turns.
// Input factors, targets, 16 move permutations, output (target, frame, move, body).
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
using B=uint8_t;
using P=std::array<B,60>;
struct G{P p,c;};
void need(bool x){if(!x)throw std::runtime_error("invalid input");}
template<class T> void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
int main(int argc,char** argv)try{
    need(argc==5);
    std::ifstream f(argv[1],std::ios::binary),t(argv[2],std::ios::binary),m(argv[3],std::ios::binary);
    std::ofstream o(argv[4],std::ios::binary);
    std::array<G,576> gs;for(auto& g:gs){read(f,g.p);read(f,g.c);}
    std::array<P,16> moves;for(auto& p:moves)read(m,p);
    uint32_t nk,nb;read(f,nk);need(nk==225);
    std::string scratch(24*nk,'\0');need(bool(f.read(scratch.data(),scratch.size())));
    read(f,nb);need(nb==485857);
    std::unordered_map<std::string,uint32_t> bodies;bodies.reserve(nb*2);
    for(uint32_t i=0;i<nb;i++){P p;read(f,p);need(bodies.emplace(std::string((char*)p.data(),36),i).second);}
    need(f.peek()==EOF);
    P x;uint32_t n=0;uint64_t hits=0;
    while(t.read((char*)x.data(),60)){
        std::array<P,17> moved;
        for(int m=0;m<16;m++)for(int j=0;j<60;j++)moved[m][j]=x[moves[m][j]];
        moved[16]=x;
        for(int m=0;m<=16;m++)for(uint32_t g=0;g<576;g++){
            auto& a=gs[g];std::string b(36,'\0');
            for(int j=0;j<36;j++)b[j]=char(a.c[moved[m][a.p[24+j]]]);
            auto it=bodies.find(b);
            if(it!=bodies.end()){uint32_t row[4]={n,g,(uint32_t)m,it->second};o.write((char*)row,sizeof row);hits++;}
        }
        n++;
    }
    need(t.eof()&&t.gcount()==0&&bool(o));
    std::cerr<<"targets "<<n<<" body_matches "<<hits<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
