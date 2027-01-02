// Compare static ratio with the same search plus projected common-move masks.
#define FTO_RATIO_MASK_LIBRARY
#include "joint_palette_mask_search.cpp"

std::vector<uint8_t> ratioDist;
int ratio_h(const S& s,int ci,bool other) {
    if(other)ci=jointSide[ci];
    int pal[12];
    for(int j=0;j<12;j++) {
        int v=other?sideC[s[sideP[jointSites[j]]]]:s[jointSites[j]];
        pal[j]=jointColours[v];
        if(pal[j]>=4)throw std::runtime_error("palette");
    }
    int low=369600;
    for(int g:jointTies[ci]) {
        int code=0;
        for(int j=0;j<12;j++)code|=int(jointSC[g][pal[jointSP[g][j]]])<<(2*j);
        int rank=rank24[code];
        if(rank<0)throw std::runtime_error("rank");
        low=std::min(low,rank);
    }
    return ratioDist[jointRID[jointRep[ci]]*369600+low];
}
struct RatioSearch {
    uint64_t nodes=0,cap=0,checks=0,cuts=0,baseChecks=0;
    int mode=0; bool capped=false;
    std::vector<int> path,answer;
    bool visit(const S& s,int ci,int last,int left) {
        if(nodes>=cap){capped=true;return false;}
        ++nodes;
        if(goalCorner[ci] && goals.count(std::string((char*)s.data(),60))) {
            answer=path;return true;
        }
        if(!left)return false;
        if(left<11 && (joint_h(s,ci,false)>left || joint_h(s,ci,true)>left))return false;
        auto maskBad=[&](){
            if(left<2 || left>11)return false;
            ++checks;
            auto a=project(s,ci,0),b=project(s,ci,1);
            if(!(allowed(a,left)&allowed(b,left))){++cuts;return true;}
            return false;
        };
        if(mode==2 && maskBad())return false;
        if(left<=10 && ratio_h(s,ci,false)+ratio_h(s,ci,true)>3*left)return false;
        if(mode==1 && maskBad())return false;
        if(reject(s,ci,left,3,baseChecks))return false;
        for(int m=0;m<16;m++)if(last==16 || allowMove[16*last+m]) {
            path.push_back(m);
            bool ok=visit(move_state(s,moves[m]),cornerMoves[ci][m],m,left-1);
            path.pop_back();
            if(ok)return true;
            if(capped)return false;
        }
        return false;
    }
};
#ifndef FTO_RATIO_SEARCH_LIBRARY
int main(int argc,char**argv) {
    if(argc!=3 && argc!=4)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);
    int budget=argc==4?std::stoi(argv[3]):12;
    if(budget<1 || budget>23)return 2;
    init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");
    ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288 || masks.size()!=jointDist.size() ||
       ratioDist.size()!=jointDist.size())return 3;
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        if(goalCorner.empty())goalCorner.resize(11520);
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,61>>(d+"/candidate11-starts");
    std::vector<ResultRow> reference;
    std::cout<<"[";
    int order[]={0,1,2,2,1,0};
    for(int run=0;run<6;run++) {
        int mode=order[run];uint64_t nodes=0,checks=0,cuts=0,found=0,empty=0,capped=0;
        auto t=std::chrono::steady_clock::now();
        std::vector<ResultRow> rows;
        for(auto row:starts) {
            S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            RatioSearch q;q.cap=cap;q.mode=mode;
            bool ok=q.visit(s,ci,row[60],budget);
            ResultRow r{ok?1:q.capped?2:0,"",q.nodes};
            if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            nodes+=r.nodes;checks+=q.checks;cuts+=q.cuts;
            found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
            rows.push_back(r);
        }
        if(run==0)reference=rows;
        else for(size_t i=0;i<rows.size();i++)
            if(reference[i].status!=2 && rows[i].status!=2 &&
               (reference[i].status!=rows[i].status || reference[i].tail!=rows[i].tail))
                throw std::runtime_error("outcome mismatch");
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<mode<<",\"nodes\":"<<nodes<<",\"found\":"<<found
          <<",\"exhausted\":"<<empty<<",\"capped\":"<<capped
          <<",\"mask_checks\":"<<checks<<",\"mask_cuts\":"<<cuts<<",\"seconds\":"
          <<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()
          <<",\"cases\":[";
        for(size_t i=0;i<rows.size();i++) {
            if(i)std::cout<<",";
            std::cout<<"["<<rows[i].status<<",\""<<rows[i].tail<<"\","<<rows[i].nodes<<"]";
        }
        std::cout<<"]}";
    }
    std::cout<<"]\n";
}

#endif
