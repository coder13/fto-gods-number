// Factor a shared prefix into a body image and a corner permutation.
#define FTO_JOINT_LIBRARY
#include "joint_palette_real_bench.cpp"
using Images=std::array<int,288>;
using PairImages=std::array<Images,2>;
PairImages palette_images(const S& s) {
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
int distance(int ci,const Images& im) {
    int low=369600;
    for(int g:jointTies[ci])low=std::min(low,im[g]);
    return jointDist[jointRID[jointRep[ci]]*369600+low];
}
bool passes(int ci,const PairImages& im,int budget) {
    return distance(ci,im[0])<=budget && distance(jointSide[ci],im[1])<=budget;
}
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    std::string d=argv[1];init_joint(d,false);
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    auto words=read<std::array<uint8_t,16>>(d+"/prefixes");
    auto controls=read<std::array<uint8_t,136>>(d+"/batch-controls");
    for(auto row:controls) {
        S s,expected;
        std::copy_n(row.begin(),60,s.begin());
        std::copy_n(row.begin()+60,60,expected.begin());
        int ci=corners.at(std::string((char*)s.data(),24));
        S body=s;
        for(int j=120;j<136;j++)if(row[j]!=255) {
            ci=cornerMoves[ci][row[j]];body=move_state(body,moves[row[j]]);
        }
        std::copy(cr[ci].begin(),cr[ci].end(),body.begin());
        if(body!=expected)throw std::runtime_error("factor transport control");
    }
    std::vector<std::array<uint16_t,11520>> transitions(words.size());
    auto prep=std::chrono::steady_clock::now();
    for(size_t p=0;p<words.size();p++)for(int c=0;c<11520;c++) {
        int x=c;
        for(int m:words[p])if(m!=255)x=cornerMoves[x][m];
        transitions[p][c]=x;
    }
    double transitionSeconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-prep).count();
    std::vector<std::array<uint8_t,1440>> reference(bodies.size()*words.size());
    struct Run {double seconds;uint64_t pass;};
    std::cout<<"{\"controls\":"<<controls.size()<<",\"corner_transition_seconds\":"<<transitionSeconds<<",\"runs\":[";
    const int order[]={0,1,1,0,0,1};
    for(int run=0;run<6;run++) {
        bool fast=order[run];uint64_t count=0;
        auto start=std::chrono::steady_clock::now();
        for(size_t b=0;b<bodies.size();b++)for(size_t p=0;p<words.size();p++) {
            int length=0;for(int m:words[p])if(m!=255)length++;
            int budget=23-length;
            S body{};std::copy(bodies[b].begin(),bodies[b].end(),body.begin()+24);
            for(int m:words[p])if(m!=255)body=move_state(body,moves[m]);
            PairImages img;
            if(fast)img=palette_images(body);
            auto& mask=reference[b*words.size()+p];
            for(int c=0;c<11520;c++) {
                int after=transitions[p][c];bool pass;
                if(fast)pass=passes(after,img,budget);
                else {
                    S s=body;std::copy(cr[after].begin(),cr[after].end(),s.begin());
                    pass=joint_h(s,after,false)<=budget && joint_h(s,after,true)<=budget;
                }
                count+=pass;
                if(run==0) {
                    if(pass)mask[c/8]|=uint8_t(1u<<(c%8));
                } else if(bool((mask[c/8]>>(c%8))&1)!=pass)
                    throw std::runtime_error("mask mismatch");
            }
        }
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        if(run)std::cout<<",";
        std::cout<<"{\"cached\":"<<(fast?"true":"false")<<",\"seconds\":"<<sec<<",\"passes\":"<<count<<"}";
    }
    uint64_t any14=0,any15=0,either=0,both=0,sum=0,unique15=0;
    for(size_t b=0;b<bodies.size();b++)for(int c=0;c<11520;c++) {
        bool a=false,z=false;int n15=0;
        for(size_t p=0;p<words.size();p++) {
            bool pass=(reference[b*words.size()+p][c/8]>>(c%8))&1;
            if(pass) {
                ++sum;
                if(p%2==0)a=true;else {z=true;++n15;}
            }
        }
        any14+=a;any15+=z;either+=a||z;both+=a&&z;
        unique15+=n15>0&&!a;
    }
    std::cout<<"],\"union\":{\"any14\":"<<any14<<",\"any15\":"<<any15
        <<",\"either\":"<<either<<",\"both\":"<<both<<",\"only15\":"<<unique15
        <<",\"passing_pairs\":"<<sum<<",\"distinct_target_positions\":"<<bodies.size()*11520
        <<"}}\n";
}
