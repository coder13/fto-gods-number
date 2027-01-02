// Bounded two-common-move projection test, sharing palette images across corners.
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
            for(int j=0;j<12;j++)code|=int(jointSC[g][pal[jointSP[g][j]]])<<(2*j);
            out[side][g]=rank24[code];
            if(out[side][g]<0)throw std::runtime_error("rank");
        }
    }
    return out;
}
int distance(int ci,const PairImages& img) {
    auto side=[](int c,const Images& im) {
        int low=369600;
        for(int g:jointTies[c])low=std::min(low,im[g]);
        return int(jointDist[jointRID[jointRep[c]]*369600+low]);
    };
    return std::max(side(ci,img[0]),side(jointSide[ci],img[1]));
}
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    std::string d=argv[1];init_joint(d);
    auto bodies=read<std::array<uint8_t,36>>(d+"/two-bodies");
    auto controls=read<std::array<uint8_t,61>>(d+"/lookahead-controls");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    // Independent full-state evaluation checks the two-step condition on
    // planted legal paths. A solution of length zero or one can be padded.
    for(auto row:controls) {
        S s;std::copy_n(row.begin(),60,s.begin());
        bool found=false;
        for(int m=0;m<16 && !found;m++) {
            S a=move_state(s,moves[m]);
            int ca=corners.at(std::string((char*)a.data(),24));
            for(int n=0;n<16 && !found;n++) {
                S b=move_state(a,moves[n]);
                int cb=cornerMoves[ca][n];
                found=joint_h(b,cb,false)<=row[60]-2 && joint_h(b,cb,true)<=row[60]-2;
            }
        }
        if(!found)throw std::runtime_error("two-step planted control");
    }
    struct Counts {uint64_t baseline=0,one=0,two=0,oneJoint=0,twoJoint=0;};
    std::array<Counts,3> counts;
    auto start=std::chrono::steady_clock::now();auto cpu=std::clock();
    uint64_t direct=0;
    for(auto body:bodies) {
        S s{};std::copy(body.begin(),body.end(),s.begin()+24);
        auto root=images(s);
        std::array<int,11520> d0,d1,d2;
        d1.fill(12);d2.fill(12);
        for(int c=0;c<11520;c++)d0[c]=distance(c,root);
        for(int m=0;m<16;m++) {
            S a=move_state(s,moves[m]);auto ai=images(a);
            std::array<uint8_t,11520> first;
            for(int c=0;c<11520;c++)first[c]=distance(c,ai);
            for(int c=0;c<11520;c++)d1[c]=std::min(d1[c],int(first[cornerMoves[c][m]]));
            for(int n=0;n<16;n++) {
                S b=move_state(a,moves[n]);auto bi=images(b);
                for(int c: {0,255,4095,11519}) {
                    int cm=cornerMoves[cornerMoves[c][m]][n];
                    S full=s;
                    std::copy(cr[c].begin(),cr[c].end(),full.begin());
                    full=move_state(move_state(full,moves[m]),moves[n]);
                    int h=std::max(joint_h(full,cm,false),joint_h(full,cm,true));
                    if(distance(cm,bi)!=h)throw std::runtime_error("two-step direct control");
                    ++direct;
                }
                std::array<uint8_t,11520> second;
                for(int c=0;c<11520;c++)second[c]=distance(c,bi);
                for(int c=0;c<11520;c++) {
                    int cm=cornerMoves[cornerMoves[c][m]][n];
                    d2[c]=std::min(d2[c],int(second[cm]));
                }
            }
        }
        for(int c=0;c<11520;c++) {
            std::copy(cr[c].begin(),cr[c].end(),s.begin());
            for(int k=7;k<=9;k++) {
                auto& n=counts[k-7];uint64_t checks=0;
                bool base=!reject(s,c,k,3,checks);
                bool one=d0[c]<=k && d1[c]<=k-1;
                bool two=d0[c]<=k && d2[c]<=k-2;
                if(two && !one)throw std::runtime_error("consistency");
                n.baseline+=base;n.oneJoint+=one;n.twoJoint+=two;
                n.one+=base&&one;n.two+=base&&two;
            }
        }
    }
    std::cout<<"{\"controls\":"<<controls.size()<<",\"direct_controls\":"<<direct
        <<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
        <<",\"cpu_seconds\":"<<double(std::clock()-cpu)/CLOCKS_PER_SEC<<",\"runs\":[";
    for(int i=0;i<3;i++) {
        if(i)std::cout<<",";auto n=counts[i];
        std::cout<<"{\"budget\":"<<i+7<<",\"baseline\":"<<n.baseline
            <<",\"one_joint\":"<<n.oneJoint<<",\"two_joint\":"<<n.twoJoint
            <<",\"one_both\":"<<n.one<<",\"two_both\":"<<n.two<<"}";
    }
    std::cout<<"]}\n";
}
