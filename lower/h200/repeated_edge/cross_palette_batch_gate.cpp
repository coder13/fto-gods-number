// Factor Global Search's cross-palette projections over shared target corners.
#define main unused_cross_search_main
#include "../global_checker_cross_search.cpp"
#undef main

using JointImages=std::array<std::array<int,288>,2>;
JointImages joint_images(const S& s) {
    JointImages out;
    for(int side=0;side<2;side++) {
        int pal[12];
        for(int j=0;j<12;j++) {
            int v=side?sideC[s[sideP[jointSites[j]]]]:s[jointSites[j]];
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
int joint_image_h(int ci,const std::array<int,288>& im) {
    int low=369600;
    for(int g:jointTies[ci])low=std::min(low,im[g]);
    return jointDist[jointRID[jointRep[ci]]*369600+low];
}
using CrossImages=std::array<std::array<uint8_t,2>,16>;
CrossImages cross_images(const S& s) {
    int a[60]={},b[60]={};
    for(int j=0;j<12;j++) {
        a[s[crossSites[j]]]|=1<<j;b[s[crossSites[12+j]]]|=1<<j;
    }
    CrossImages out;
    for(int i=0;i<16;i++) {
        const auto& r=crossRoutes[i];
        int x=crossRank[a[r.a]],y=crossRank[b[r.b]];
        if(x<0||y<0)throw std::runtime_error("cross rank");
        out[i]={r.ma[x],r.mb[y]};
    }
    return out;
}
int cross_image_h(int ci,const CrossImages& im,int limit) {
    int best=0;
    for(int i=0;i<16;i++) {
        const auto& r=crossRoutes[i];
        best=std::max(best,crossTables[r.table].h(r.corners[ci],im[i][0],im[i][1]));
        if(best>limit)return best;
    }
    return best;
}
#ifndef FTO_CROSS_BATCH_LIBRARY
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    std::string d=argv[1];init_joint(d,false);init_cross(argv[2]);
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    auto words=read<std::array<uint8_t,16>>(d+"/prefixes");
    auto controls=read<std::array<uint8_t,136>>(d+"/batch-controls");
    for(auto row:controls) {
        S s,expected;std::copy_n(row.begin(),60,s.begin());
        std::copy_n(row.begin()+60,60,expected.begin());
        int ci=corners.at(std::string((char*)s.data(),24));
        for(int j=120;j<136;j++)if(row[j]!=255) {
            ci=cornerMoves[ci][row[j]];s=move_state(s,moves[row[j]]);
        }
        if(s!=expected)throw std::runtime_error("prefix control");
        auto ji=joint_images(s);auto xi=cross_images(s);
        if(joint_h(s,ci,false)!=joint_image_h(ci,ji[0]) ||
           joint_h(s,ci,true)!=joint_image_h(jointSide[ci],ji[1]) ||
           cross_h(s,ci)!=cross_image_h(ci,xi,255))throw std::runtime_error("image control");
    }
    std::vector<std::array<uint16_t,11520>> trans(words.size());
    for(size_t p=0;p<words.size();p++)for(int c=0;c<11520;c++) {
        int x=c;for(int m:words[p])if(m!=255)x=cornerMoves[x][m];trans[p][c]=x;
    }
    std::vector<std::array<uint8_t,1440>> masks(bodies.size()*words.size());
    std::vector<std::array<uint8_t,1440>> jointMasks(bodies.size()*words.size());
    std::cout<<"{\"controls\":"<<controls.size()<<",\"runs\":[";
    int order[]={0,1,2,2,1,0,0,2,2,0};
    for(int run=0;run<10;run++) {
        int mode=order[run];uint64_t pass=0;
        auto t=std::chrono::steady_clock::now();
        for(size_t b=0;b<bodies.size();b++)for(size_t p=0;p<words.size();p++) {
            S body{};std::copy(bodies[b].begin(),bodies[b].end(),body.begin()+24);
            int len=0;for(int m:words[p])if(m!=255){body=move_state(body,moves[m]);len++;}
            int budget=23-len;
            JointImages ji;CrossImages xi;
            if(mode>=1)ji=joint_images(body);
            if(mode==2)xi=cross_images(body);
            auto& mask=masks[b*words.size()+p];
            for(int c=0;c<11520;c++) {
                int ci=trans[p][c];bool ok;
                if(mode==0) {
                    S s=body;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                    bool jointOk=joint_h(s,ci,false)<=budget && joint_h(s,ci,true)<=budget;
                    if(jointOk && run==0)jointMasks[b*words.size()+p][c/8]|=uint8_t(1u<<(c%8));
                    ok=jointOk && cross_h(s,ci,budget)<=budget;
                } else {
                    ok=joint_image_h(ci,ji[0])<=budget &&
                       joint_image_h(jointSide[ci],ji[1])<=budget;
                    if(ok && mode==1) {
                        S s=body;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                        ok=cross_h(s,ci,budget)<=budget;
                    } else if(ok)ok=cross_image_h(ci,xi,budget)<=budget;
                }
                pass+=ok;
                if(run==0){if(ok)mask[c/8]|=uint8_t(1u<<(c%8));}
                else if(bool((mask[c/8]>>(c%8))&1)!=ok)throw std::runtime_error("mask mismatch");
            }
        }
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<mode<<",\"passes\":"<<pass<<",\"seconds\":"
                 <<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<"}";
    }
    uint64_t any=0,only15=0,both=0,jointAny=0,jointPairs=0,crossPairs=0;
    for(size_t b=0;b<bodies.size();b++)for(int c=0;c<11520;c++) {
        bool a=false,z=false,j=false;
        for(size_t p=0;p<words.size();p++) {
            bool jp=(jointMasks[b*words.size()+p][c/8]>>(c%8))&1;
            bool xp=(masks[b*words.size()+p][c/8]>>(c%8))&1;
            j|=jp;jointPairs+=jp;crossPairs+=xp;
            if(xp){if(p%2)a=true;else z=true;}
        }
        jointAny+=j;any+=a||z;only15+=a&&!z;both+=a&&z;
    }
    std::cout<<"],\"panels\":[";
    for(size_t n=1;n<=words.size();n*=2) {
        uint64_t jn=0,xn=0;
        for(size_t b=0;b<bodies.size();b++)for(int c=0;c<11520;c++) {
            bool j=false,x=false;
            for(size_t p=0;p<n;p++) {
                j|=(jointMasks[b*words.size()+p][c/8]>>(c%8))&1;
                x|=(masks[b*words.size()+p][c/8]>>(c%8))&1;
            }
            jn+=j;xn+=x;
        }
        if(n!=1)std::cout<<",";
        std::cout<<"{\"prefixes\":"<<n<<",\"joint_survivors\":"<<jn
                 <<",\"cross_survivors\":"<<xn<<",\"removed\":"<<jn-xn<<"}";
    }
    std::cout<<"],\"union\":{\"any\":"<<any<<",\"only15\":"<<only15<<",\"both\":"<<both<<",\"joint_any\":"<<jointAny
             <<",\"joint_pairs\":"<<jointPairs<<",\"cross_pairs\":"<<crossPairs
             <<",\"removed_unique\":"<<jointAny-any<<"}}\n";
    return 0;
}

#endif
