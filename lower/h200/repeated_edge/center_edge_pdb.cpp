// Exact projected distance for named edges and an unlabelled centre palette.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using Arc=std::array<uint16_t,16>;
void need(bool ok){if(!ok)throw std::runtime_error("invalid projected graph");}
template<class T>void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
int main(int argc,char**argv)try{
    need(argc==3||argc==4);
    int limit=argc==4?std::stoi(argv[3]):254;need(limit>=0&&limit<=254);
    std::ifstream f(argv[1],std::ios::binary);
    uint32_t ne,nc,ng;read(f,ne);read(f,nc);read(f,ng);
    need(ne>0&&ne<=15400&&nc<=15400&&ng>0&&ng<=12);
    std::vector<Arc> edges(ne),centres(nc);
    for(auto& a:edges)read(f,a);
    for(auto& a:centres)read(f,a);
    for(auto* table:{&edges,&centres})
        for(size_t i=0;i<table->size();i++)for(int m=0;m<16;m++){
            auto j=(*table)[i][m];need(j<table->size());
            need((*table)[j][m^8]==i);
        }
    const uint32_t n=ne*nc;
    std::vector<uint8_t> d(n,limit+1);
    std::vector<uint32_t> q;q.reserve(argc==4?n/4:n);
    for(uint32_t i=0;i<ng;i++){
        uint32_t e,c;read(f,e);read(f,c);need(e<ne&&c<nc);
        uint32_t x=e*nc+c;if(d[x]){d[x]=0;q.push_back(x);}
    }
    for(size_t h=0;h<q.size();h++){
        auto x=q[h];auto e=x/nc,c=x%nc;if(d[x]>=limit)continue;uint8_t nd=d[x]+1;
        for(int m=0;m<16;m++){
            uint32_t y=uint32_t(edges[e][m])*nc+centres[c][m];
            if(d[y]==limit+1){d[y]=nd;q.push_back(y);}
        }
    }
    // Independent local distance certificate on the reachable component.
    uint64_t hist[255]={};int maximum=0;
    for(auto x:q){
        int dx=d[x];hist[dx]++;if(dx>maximum)maximum=dx;
        bool descent=dx==0;auto e=x/nc,c=x%nc;
        for(int m=0;m<16;m++){
            int dy=d[uint32_t(edges[e][m])*nc+centres[c][m]];
            need(dy<=dx+1);if(dy==dx-1)descent=true;
        }
        need(descent);
    }
    std::ofstream out(argv[2],std::ios::binary);
    out.write((char*)d.data(),d.size());need(bool(out));
    std::cout<<"{\"reachable\":"<<q.size()<<",\"states\":"<<n
             <<",\"maximum\":"<<maximum<<",\"histogram\":[";
    for(int i=0;i<=maximum;i++){if(i)std::cout<<",";std::cout<<hist[i];}
    std::cout<<"]}\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
