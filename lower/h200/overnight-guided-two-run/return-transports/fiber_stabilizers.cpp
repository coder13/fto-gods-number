// Check stabilizers of every candidate center-pair fiber in the two-turn census.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U P=369600;
template<class T>std::vector<T> read(const char* p){
    std::ifstream f(p,std::ios::binary|std::ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw std::runtime_error("size");
    std::vector<T> v(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)v.data(),n);
    if(!f)throw std::runtime_error("read");return v;
}
struct Map{
    U lut[3][256]{};
    Map(const B* p,const B* c){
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
    if(argc!=4)throw std::runtime_error("codes actions neighbors");
    auto codes=read<U>(argv[1]);auto actions=read<B>(argv[2]);auto rows=read<B>(argv[3]);
    if(codes.size()!=P||actions.size()!=576*33||rows.size()%10)throw std::runtime_error("dimensions");
    std::vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++)rank[codes[i]]=i;
    std::vector<Action> group;group.reserve(576);
    for(U i=0;i<actions.size();i+=33){auto p=actions.data()+i;
        group.push_back({p[0],Map(p+1,p+13),Map(p+17,p+29)});
    }
    std::vector<L> keys;keys.reserve(rows.size()/10);
    for(size_t i=0;i<rows.size();i+=10){L k=0;for(U j=0;j<8;j++)k|=L(rows[i+j])<<(8*j);keys.push_back(k);}
    std::sort(keys.begin(),keys.end());keys.erase(std::unique(keys.begin(),keys.end()),keys.end());
    std::map<U,U> hist;std::vector<L> nontrivial;
    for(L k:keys){U x=k>>19,y=k&((1<<19)-1),stab=0;
        if(x>=P||y>=P)throw std::runtime_error("key");
        for(auto& g:group){U a=rank[g.a.apply(codes[g.src?y:x])],b=rank[g.b.apply(codes[g.src?x:y])];
            L image=(L(a)<<19)|b;if(a>=P||b>=P||image<k)throw std::runtime_error("not canonical");
            stab+=image==k;
        }
        if(!stab||576%stab)throw std::runtime_error("stabilizer");hist[stab]++;
        if(stab>1)nontrivial.push_back(k);
    }
    std::cout<<"{\"source_keys\":"<<keys.size()<<",\"stabilizer_histogram\":{";
    bool first=true;for(auto [s,n]:hist){std::cout<<(first?"":",")<<"\""<<s<<"\":"<<n;first=false;}
    std::cout<<"},\"nontrivial_keys\":[";
    for(size_t i=0;i<nontrivial.size();i++)std::cout<<(i?",":"")<<nontrivial[i];
    std::cout<<"]}\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
