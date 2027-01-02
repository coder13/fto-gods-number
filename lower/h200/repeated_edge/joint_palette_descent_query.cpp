// Query canonical descent masks with symmetry transport to physical moves.
#define main unused_batch_main
#include "joint_palette_batch_gate.cpp"
#undef main
struct Bound {int h;uint16_t moves,nonascending;};
std::vector<std::array<uint8_t,16>> gm;
std::array<uint8_t,16> sm;
std::vector<uint32_t> descent;
Bound bound(int ci,const PairImages& img,int side) {
    int c=side?jointSide[ci]:ci,low=369600,best=-1;
    for(int g:jointTies[c])if(img[side][g]<low){low=img[side][g];best=g;}
    if(best<0)throw std::runtime_error("canonical image");
    int id=jointRID[jointRep[c]]*369600+low;
    int h=jointDist[id];uint32_t canon=descent[id];uint16_t raw=0,non=0;
    if(h==255)throw std::runtime_error("distance");
    for(int m=0;m<16;m++) {
        int n=side?sm[m]:m;
        int g=gm[best][n];
        if(canon & (1u<<g))raw|=uint16_t(1u<<m);
        if(canon & (1u<<(16+g)))non|=uint16_t(1u<<m);
    }
    return {h,raw,non};
}
int main(int argc,char**argv) {
    if(argc!=2)return 2;std::string d=argv[1];init_joint(d,false);
    gm=read<std::array<uint8_t,16>>(d+"/gm");
    sm=read<decltype(sm)>(d+"/sm").at(0);
    descent=read<uint32_t>(d+"/descent");
    if(gm.size()!=288||descent.size()!=jointDist.size())return 3;
    auto controls=read<S>(d+"/controls");
    uint64_t checks=0;
    for(auto s:controls) {
        int ci=corners.at(std::string((char*)s.data(),24));
        auto img=palette_images(s);
        for(int side=0;side<2;side++) {
            auto b=bound(ci,img,side);
            if(b.h!=joint_h(s,ci,side))throw std::runtime_error("distance control");
            for(int m=0;m<16;m++) {
                S t=move_state(s,moves[m]);
                bool desc=joint_h(t,cornerMoves[ci][m],side)==b.h-1;
                if(desc!=bool((b.moves>>m)&1))throw std::runtime_error("transported descent");
                bool non=joint_h(t,cornerMoves[ci][m],side)<=b.h;
                if(non!=bool((b.nonascending>>m)&1))throw std::runtime_error("transported nonascent");
                ++checks;
            }
        }
    }
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto start=std::chrono::steady_clock::now();auto cpu=std::clock();
    struct Counts {uint64_t pass=0,tight=0,disjoint=0,look=0;};
    std::array<Counts,5> counts;
    for(auto b:bodies) {
        S s{};std::copy(b.begin(),b.end(),s.begin()+24);
        auto img=palette_images(s);
        for(int ci=0;ci<11520;ci++) {
            auto a=bound(ci,img,0),z=bound(ci,img,1);
            int h=std::max(a.h,z.h);
            if(h>11)throw std::runtime_error("diameter");
            for(int k=7;k<=11;k++) {
                auto& n=counts[k-7];
                if(h<=k) {
                    n.pass++;
                    auto allowed=[k](Bound v)->uint16_t {
                        if(v.h>k)return 0;
                        if(v.h==k)return v.moves;
                        if(v.h==k-1)return v.nonascending;
                        return 65535;
                    };
                    if(allowed(a)&allowed(z))n.look++;
                }
                if(a.h==k && z.h==k) {
                    n.tight++;
                    if(!(a.moves&z.moves))n.disjoint++;
                }
            }
        }
    }
    std::cout<<"{\"control_arcs\":"<<checks<<",\"seconds\":"
        <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
        <<",\"cpu_seconds\":"<<double(std::clock()-cpu)/CLOCKS_PER_SEC<<",\"runs\":[";
    for(int k=7;k<=11;k++) {
        if(k!=7)std::cout<<",";auto n=counts[k-7];
        std::cout<<"{\"budget\":"<<k<<",\"joint_pass\":"<<n.pass
            <<",\"both_tight\":"<<n.tight<<",\"disjoint_descents\":"<<n.disjoint
            <<",\"common_move_pass\":"<<n.look<<"}";
    }
    std::cout<<"]}\n";
}
