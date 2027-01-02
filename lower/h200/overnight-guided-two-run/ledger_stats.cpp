// Exact per-opposite-palette coverage and marginal distributions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <zlib.h>
using B=uint8_t;using L=uint64_t;using U=uint32_t;
constexpr U P=369600,C=11520,BB=C/4,N=128;
struct Row{U id,base,union_,new_;};
int main(int argc,char**argv)try{
    if(argc!=3&&argc!=4)throw std::runtime_error("base.gz union.gz [profiles.u16]");
    gzFile a=gzopen(argv[1],"rb"),b=gzopen(argv[2],"rb");
    if(!a||!b)throw std::runtime_error("open");
    static B hist[256][4]{},bad[256][256]{};
    for(U i=0;i<256;i++){
        for(U j=0;j<4;j++)hist[i][(i>>(2*j))&3]++;
        for(U k=0;k<256;k++)for(U j=0;j<4;j++)
            if(((i>>(2*j))&3)>((k>>(2*j))&3))bad[i][k]=1;
    }
    std::ofstream profile;
    if(argc==4){profile.open(argv[3],std::ios::binary);if(!profile)throw std::runtime_error("profile");}
    std::vector<B> x(BB*N),y(BB*N);
    std::array<std::vector<U>,3> vals;
    std::array<std::vector<Row>,3> rows;
    for(U id=0;id<P;){
        U n=std::min(N,P-id),bytes=n*BB;
        if(gzread(a,x.data(),bytes)!=int(bytes)||gzread(b,y.data(),bytes)!=int(bytes))
            throw std::runtime_error("read");
        for(U i=0;i<n;i++){
            std::array<U,4> h{},k{};
            for(U j=0;j<BB;j++){
                U p=x[i*BB+j],q=y[i*BB+j];
                if(bad[p][q])throw std::runtime_error("not nested");
                for(U z=0;z<4;z++){h[z]+=hist[p][z];k[z]+=hist[q][z];}
            }
            U bc[]={h[3],h[2]+h[3],C-h[0]},uc[]={k[3],k[2]+k[3],C-k[0]};
            for(U z=0;z<3;z++){
                vals[z].push_back(uc[z]);rows[z].push_back({id+i,bc[z],uc[z],uc[z]-bc[z]});
                if(argc==4){uint16_t pair[]={uint16_t(bc[z]),uint16_t(uc[z])};
                    profile.write(reinterpret_cast<char*>(pair),sizeof(pair));}
            }
        }
        id+=n;
    }
    B c,d;if(gzread(a,&c,1)||gzread(b,&d,1))throw std::runtime_error("trailing data");
    if(gzclose(a)!=Z_OK||gzclose(b)!=Z_OK)throw std::runtime_error("close");
    if(argc==4){profile.close();if(!profile)throw std::runtime_error("profile write");}
    printf("{\"palettes\":%u,\"corners_each\":%u,\"thresholds\":{",P,C);
    for(U z=0;z<3;z++){
        auto& v=vals[z];std::sort(v.begin(),v.end());
        auto& r=rows[z];std::sort(r.begin(),r.end(),[](Row a,Row b){
            return a.union_!=b.union_?a.union_<b.union_:a.id<b.id;});
        U zero=std::count(v.begin(),v.end(),0),full=std::count(v.begin(),v.end(),C);
        L sum=0,delta=0;for(auto t:r){sum+=t.union_;delta+=t.new_;}
        printf("%s\"%u\":{\"min\":%u,\"p10\":%u,\"median\":%u,\"p90\":%u,\"max\":%u,"
            "\"zero_palettes\":%u,\"full_palettes\":%u,\"sum\":%llu,\"new_sum\":%llu,\"worst\":[",
            z?",":"",21+z,v.front(),v[(P-1)/10],v[(P-1)/2],v[9*(P-1)/10],v.back(),
            zero,full,(unsigned long long)sum,(unsigned long long)delta);
        for(U j=0;j<5;j++)printf("%s{\"palette_index\":%u,\"base\":%u,\"union\":%u,\"new\":%u}",
            j?",":"",r[j].id,r[j].base,r[j].union_,r[j].new_);
        printf("]}");
    }
    printf("}}\n");
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
