// Compare weighted tight-move masks with the static-ratio + unweighted mask.
#define FTO_RATIO_SEARCH_LIBRARY
#include "joint_palette_ratio_mask.cpp"

std::vector<uint32_t> ratioMasks;
struct WeightedProjection { int h,g,side,id; };
WeightedProjection weighted_project(const S& s,int ci,int side) {
    int c=side?jointSide[ci]:ci,pal[12];
    for(int j=0;j<12;j++) {
        int v=side?sideC[s[sideP[jointSites[j]]]]:s[jointSites[j]];
        pal[j]=jointColours[v];
        if(pal[j]>=4)throw std::runtime_error("palette");
    }
    int low=369600,best=-1;
    for(int g:jointTies[c]) {
        int code=0;
        for(int j=0;j<12;j++)code|=int(jointSC[g][pal[jointSP[g][j]]])<<(2*j);
        int r=rank24[code];
        if(r<0)throw std::runtime_error("rank");
        if(r<low){low=r;best=g;}
    }
    if(best<0)throw std::runtime_error("canonical");
    int id=jointRID[jointRep[c]]*369600+low;
    return {ratioDist[id],best,side,id};
}
std::array<uint16_t,2> weighted_allowed(WeightedProjection p) {
    uint32_t mask=ratioMasks[p.id];uint16_t tight=0,near=0;
    for(int i=0;i<16;i++) {
        int x=gmove[p.g][p.side?smove[i]:i];
        if(mask&(1u<<x))tight|=uint16_t(1u<<i);
        if(mask&(1u<<(16+x)))near|=uint16_t(1u<<i);
    }
    return {tight,near};
}
struct TightSearch {
    uint64_t nodes=0,cap=0,checks=0,cuts=0,baseChecks=0;
    int mode=0;bool capped=false;
    std::vector<int> path,answer;
    bool visit(const S& s,int ci,int last,int left) {
        if(nodes>=cap){capped=true;return false;}
        ++nodes;
        if(goalCorner[ci] && goals.count(std::string((char*)s.data(),60))) {
            answer=path;return true;
        }
        if(!left)return false;
        if(left<11 && (joint_h(s,ci,false)>left || joint_h(s,ci,true)>left))return false;
        auto ordinary=[&](){
            if(left<2||left>11)return false;
            auto a=project(s,ci,0),b=project(s,ci,1);
            return !(allowed(a,left)&allowed(b,left));
        };
        if(mode==2 && ordinary())return false;
        if(left<=10) {
            auto a=weighted_project(s,ci,0),b=weighted_project(s,ci,1);
            int slack=3*left-a.h-b.h;
            if(slack<0)return false;
            if(slack<=1) {
                ++checks;
                auto x=weighted_allowed(a),y=weighted_allowed(b);
                uint16_t ok= x[0]&y[0];
                if(slack==1)ok|=(x[0]&y[1])|(x[1]&y[0]);
                if(!ok){++cuts;return false;}
            }
        }
        if(mode==1 && ordinary())return false;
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
int main(int argc,char**argv) {
    if(argc!=3 && argc!=4)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);
    int budget=argc==4?std::stoi(argv[3]):12;
    if(budget<1||budget>23)return 2;
    init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");
    ratioMasks=read<uint32_t>(d+"/ratio-descent");
    ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288 || masks.size()!=jointDist.size() ||
       ratioMasks.size()!=jointDist.size() || ratioDist.size()!=jointDist.size())return 3;
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        if(goalCorner.empty())goalCorner.resize(11520);
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,61>>(d+"/candidate11-starts");
    // Independently query each physical child to check transported weighted masks.
    constexpr int cost[16]={2,2,2,1,1,2,1,1,2,2,2,1,1,2,1,1};
    uint64_t checked=0;
    for(auto row:starts) {
        S s;std::copy_n(row.begin(),60,s.begin());
        int ci=corners.at(std::string((char*)s.data(),24));
        for(int side=0;side<2;side++) {
            auto p=weighted_project(s,ci,side);
            auto mask=weighted_allowed(p);
            for(int m=0;m<16;m++) {
                S child=move_state(s,moves[m]);
                int h=ratio_h(child,cornerMoves[ci][m],side);
                int deficit=(side?3-cost[m]:cost[m])+h-p.h;
                if(deficit<0 || bool(mask[0]&(1u<<m))!=(deficit==0) ||
                   bool(mask[1]&(1u<<m))!=(deficit<=1))
                    throw std::runtime_error("weighted transport mismatch");
                ++checked;
            }
        }
    }
    std::cerr<<"weighted physical child checks "<<checked<<"\n";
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
            ResultRow r;
            if(mode==0) {
                RatioSearch q;q.cap=cap;q.mode=1;
                bool ok=q.visit(s,ci,row[60],budget);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            } else {
                TightSearch q;q.cap=cap;q.mode=mode;
                bool ok=q.visit(s,ci,row[60],budget);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
                checks+=q.checks;cuts+=q.cuts;
            }
            nodes+=r.nodes;found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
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
          <<",\"weighted_mask_checks\":"<<checks<<",\"weighted_mask_cuts\":"<<cuts
          <<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()
          <<",\"cases\":[";
        for(size_t i=0;i<rows.size();i++) {
            if(i)std::cout<<",";
            std::cout<<"["<<rows[i].status<<",\""<<rows[i].tail<<"\","<<rows[i].nodes<<"]";
        }
        std::cout<<"]}";
    }
    std::cout<<"]\n";
}
