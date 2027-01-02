// Cache palette images per body and move before testing common successors.
#define FTO_JOINT_LIBRARY
#include "joint_palette_real_bench.cpp"
using Images=std::array<int,288>;
using PairImages=std::array<Images,2>;
PairImages images(const S& s) {
    PairImages out;
    for(int side=0;side<2;side++) {
        int pal[12];
        for(int j=0;j<12;j++) {
            int v=side ? sideC[s[sideP[jointSites[j]]]] : s[jointSites[j]];
            pal[j]=jointColours[v];
            if(pal[j]>=4)throw std::runtime_error("palette");
        }
        for(int g=0;g<288;g++) {
            int code=0;
            for(int j=0;j<12;j++)
                code|=int(jointSC[g][pal[jointSP[g][j]]])<<(2*j);
            out[side][g]=rank24[code];
            if(out[side][g]<0)throw std::runtime_error("rank");
        }
    }
    return out;
}
int fast_h(int ci,const Images& img) {
    int low=369600;
    for(int g:jointTies[ci])low=std::min(low,img[g]);
    return jointDist[jointRID[jointRep[ci]]*369600+low];
}
bool passes(int ci,const PairImages& img,int k) {
    return fast_h(ci,img[0])<=k && fast_h(jointSide[ci],img[1])<=k;
}
int main(int argc,char** argv) {
    if(argc!=2)return 2;
    std::string d=argv[1];init_joint(d);
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    struct Counts {uint64_t baseline=0,joint=0,both=0,lookjoint=0,lookboth=0,children=0,checks=0;};
    std::array<Counts,3> counts;
    uint64_t controls=0;
    auto start=std::chrono::steady_clock::now();auto cpu=std::clock();
    for(auto b:bodies) {
        S s{};std::copy(b.begin(),b.end(),s.begin()+24);
        auto root=images(s);
        std::array<PairImages,16> child;
        for(int m=0;m<16;m++)child[m]=images(move_state(s,moves[m]));
        // Verify cached ranks against the original full-state evaluator.
        for(int ci: {0,17,255,1024,4095,8191,11001,11519}) {
            std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
            for(int side=0;side<2;side++) {
                int a=fast_h(side?jointSide[ci]:ci,root[side]);
                if(a!=joint_h(s,ci,side))throw std::runtime_error("root control");
                for(int m=0;m<16;m++) {
                    int cm=cornerMoves[ci][m];
                    int b=fast_h(side?jointSide[cm]:cm,child[m][side]);
                    if(b!=joint_h(move_state(s,moves[m]),cm,side))
                        throw std::runtime_error("child control");
                    ++controls;
                }
            }
        }
        for(int ci=0;ci<11520;ci++) {
            std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
            for(int k=7;k<=9;k++) {
                auto& n=counts[k-7];
                bool j=passes(ci,root,k), a=!reject(s,ci,k,3,n.checks);
                bool l=false;
                if(j)for(int m=0;m<16;m++) {
                    ++n.children;
                    if(passes(cornerMoves[ci][m],child[m],k-1)){l=true;break;}
                }
                n.baseline+=a;n.joint+=j;n.both+=a&&j;
                n.lookjoint+=l;n.lookboth+=a&&l;
            }
        }
    }
    double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    double firstcpu=double(std::clock()-cpu)/CLOCKS_PER_SEC;
    auto bitstart=std::chrono::steady_clock::now();auto bitcpu=std::clock();
    std::array<Counts,3> batch;
    for(auto b:bodies) {
        S s{};std::copy(b.begin(),b.end(),s.begin()+24);
        auto root=images(s);
        std::array<PairImages,16> child;
        for(int m=0;m<16;m++)child[m]=images(move_state(s,moves[m]));
        auto distance=[](int ci,const PairImages& img) {
            return std::max(fast_h(ci,img[0]),fast_h(jointSide[ci],img[1]));
        };
        std::array<std::array<uint8_t,11520>,16> childDistance;
        for(int m=0;m<16;m++)for(int ci=0;ci<11520;ci++)
            childDistance[m][ci]=distance(ci,child[m]);
        for(int ci=0;ci<11520;ci++) {
            std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
            int h=distance(ci,root);
            int best=12;
            for(int m=0;m<16;m++)
                best=std::min(best,int(childDistance[m][cornerMoves[ci][m]]));
            for(int k=7;k<=9;k++) {
                auto& n=batch[k-7];
                bool a=!reject(s,ci,k,3,n.checks),j=h<=k,l=j && best<=k-1;
                n.baseline+=a;n.joint+=j;n.both+=a&&j;
                n.lookjoint+=l;n.lookboth+=a&&l;
            }
        }
    }
    double batchseconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-bitstart).count();
    double batchcpu=double(std::clock()-bitcpu)/CLOCKS_PER_SEC;
    for(int i=0;i<3;i++) {
        auto a=counts[i],b=batch[i];
        if(a.baseline!=b.baseline||a.joint!=b.joint||a.both!=b.both||
           a.lookjoint!=b.lookjoint||a.lookboth!=b.lookboth)
            throw std::runtime_error("batched distance mismatch");
    }
    std::cout<<"{\"controls\":"<<controls<<",\"seconds\":"<<seconds
        <<",\"cpu_seconds\":"<<firstcpu<<",\"batch_seconds\":"<<batchseconds<<",\"batch_cpu_seconds\":"<<batchcpu<<",\"runs\":[";
    for(int i=0;i<3;i++) {
        if(i)std::cout<<",";
        auto n=counts[i];
        std::cout<<"{\"budget\":"<<i+7<<",\"baseline\":"<<n.baseline
            <<",\"joint\":"<<n.joint<<",\"both\":"<<n.both
            <<",\"look_joint\":"<<n.lookjoint<<",\"look_both\":"<<n.lookboth
            <<",\"child_checks\":"<<n.children<<"}";
    }
    std::cout<<"]}\n";
}
