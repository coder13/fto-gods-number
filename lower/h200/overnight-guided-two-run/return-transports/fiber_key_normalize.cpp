// Normalize a supplied list of center-pair keys against the two-turn census.
// Emit all actions reaching the canonical representative for matching keys.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_set>
#include <vector>
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U P=369600;
std::vector<B> read(const char*p){
    std::ifstream f(p,std::ios::binary|std::ios::ate);auto n=f.tellg();
    if(n<0)throw std::runtime_error("open");std::vector<B>v(size_t(n),0);
    f.seekg(0);f.read((char*)v.data(),n);if(!f)throw std::runtime_error("read");return v;
}
U u32(const B*p){U x=0;for(U i=0;i<4;i++)x|=U(p[i])<<(8*i);return x;}
L u64(const B*p){L x=0;for(U i=0;i<8;i++)x|=L(p[i])<<(8*i);return x;}
struct Map{
    U lut[3][256]{};
    Map(const B*p,const B*c){
        for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=p[j];if(i>=12||c[0]>=4||c[1]>=4||c[2]>=4||c[3]>=4)
                throw std::runtime_error("map");
            lut[i/4][v]|=U(c[(v>>(2*(i%4)))&3])<<(2*j);
        }
    }
    U apply(U x)const{return lut[0][x&255]|lut[1][(x>>8)&255]|lut[2][x>>16];}
};
struct Action{U src;Map a,b;};
int main(int argc,char**argv)try{
    if(argc!=6)throw std::runtime_error("codes actions neighbors raw-keys output");
    auto cb=read(argv[1]),ab=read(argv[2]),nb=read(argv[3]),queries=read(argv[4]);
    if(cb.size()!=4*P||ab.size()!=576*33||nb.size()%10||queries.size()%8)
        throw std::runtime_error("size");
    std::vector<U> codes(P),rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++){codes[i]=u32(cb.data()+4*i);rank[codes[i]]=i;}
    std::unordered_set<L> wanted;for(size_t i=0;i<nb.size();i+=10)wanted.insert(u64(nb.data()+i));
    if(wanted.size()!=193686)throw std::runtime_error("keys");
    std::vector<Action> group;for(U i=0;i<ab.size();i+=33){auto p=ab.data()+i;
        group.push_back({p[0],Map(p+1,p+13),Map(p+17,p+29)});}
    std::ofstream out(argv[5],std::ios::binary);if(!out)throw std::runtime_error("output");
    U rows=0,maps=0;
    for(size_t i=0;i<queries.size();i+=8){L raw=u64(queries.data()+i);U a0=raw>>19,b0=raw&((1<<19)-1);
        if(a0>=P||b0>=P)throw std::runtime_error("query");
        L best=UINT64_MAX;std::array<L,576> images{};
        for(U g=0;g<576;g++){
            auto& a=group[g];U x=rank[a.a.apply(codes[a.src?b0:a0])];
            U y=rank[a.b.apply(codes[a.src?a0:b0])];
            if(x>=P||y>=P)throw std::runtime_error("image");
            images[g]=(L(x)<<19)|y;best=std::min(best,images[g]);
        }
        if(!wanted.count(best))continue;
        rows++;for(U g=0;g<576;g++)if(images[g]==best){
            uint16_t gi=g;out.write((char*)&raw,8);out.write((char*)&best,8);out.write((char*)&gi,2);maps++;}
    }
    if(!out)throw std::runtime_error("write");
    std::cout<<"{\"queries\":"<<queries.size()/8<<",\"matching_rows\":"<<rows
             <<",\"normalizing_actions\":"<<maps<<"}\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
