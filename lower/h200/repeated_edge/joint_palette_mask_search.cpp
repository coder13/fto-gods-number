// Compare joint-first DFS with exact projected common-move masks.
#define FTO_TARGET_SEARCH_LIBRARY
#define FTO_JOINT_LIBRARY
#include "joint_palette_target_search.cpp"

std::vector<std::array<uint8_t,16>> gmove;
std::array<uint8_t,16> smove;
std::vector<uint32_t> masks;
struct Projection {int h;uint16_t desc,non;};
Projection project(const S& s,int ci,int side) {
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
        int p=rank24[code];
        if(p<0)throw std::runtime_error("palette rank");
        if(p<low){low=p;best=g;}
    }
    if(best<0)throw std::runtime_error("rank");
    int id=jointRID[jointRep[c]]*369600+low;
    uint32_t m=masks[id];uint16_t desc=0,non=0;
    for(int i=0;i<16;i++) {
        int x=gmove[best][side?smove[i]:i];
        if(m&(1u<<x))desc|=uint16_t(1u<<i);
        if(m&(1u<<(16+x)))non|=uint16_t(1u<<i);
    }
    return {jointDist[id],desc,non};
}
uint16_t allowed(Projection p,int k) {
    if(p.h>k)return 0;
    if(p.h==k)return p.desc;
    if(p.h==k-1)return p.non;
    return 65535;
}
struct MaskSearch {
    uint64_t nodes=0,cap=0,checks=0,maskChecks=0,maskCuts=0,baseChecks=0;
    int mode=0;bool capped=false;
    std::vector<int> path,answer;
    bool visit(const S& s,int ci,int last,int left) {
        if(nodes>=cap){capped=true;return false;}
        ++nodes;
        if(goalCorner[ci] && goals.count(std::string((char*)s.data(),60))) {
            answer=path;return true;
        }
        if(!left)return false;
        bool mask=left>=2 && left<=11 && (mode==1 || (mode==2 && (left==8 || left==9)));
        if(mask) {
            ++maskChecks;
            auto a=project(s,ci,0),b=project(s,ci,1);
            if(!(allowed(a,left)&allowed(b,left))){++maskCuts;return false;}
        } else if(left<11) {
            ++checks;
            if(joint_h(s,ci,false)>left || joint_h(s,ci,true)>left)return false;
        }
        if(reject(s,ci,left,3,baseChecks))return false;
        for(int m=0;m<16;m++)if(last==16 || allowMove[16*last+m]) {
            path.push_back(m);
            bool ok=visit(move_state(s,moves[m]),cornerMoves[ci][m],m,left-1);
            path.pop_back();
            if(ok)return true;if(capped)return false;
        }
        return false;
    }
};
struct ResultRow {int status;std::string tail;uint64_t nodes;};
#ifndef FTO_RATIO_MASK_LIBRARY
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]),totalCap=std::stoull(argv[3]);
    init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");
    if(gmove.size()!=288||masks.size()!=jointDist.size())return 3;
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        if(goalCorner.empty())goalCorner.resize(11520);
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,62>>(d+"/search-starts");
    std::vector<ResultRow> ref(starts.size());
    std::cout<<"[";
    int order[]={0,1,2,2,1,0};
    for(int run=0;run<6;run++) {
        int mode=order[run];uint64_t nodes=0,found=0,exhausted=0,capped=0,mc=0,cuts=0;
        auto start=std::chrono::steady_clock::now();
        std::vector<ResultRow> rows;
        for(size_t i=0;i<starts.size();i++) {
            auto row=starts[i];S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            ResultRow r;
            if(mode==0) {
                Search q{};q.cap=cap;q.mode=1;
                bool ok=q.visit(s,ci,row[60],row[61]);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            } else {
                MaskSearch q;q.cap=cap;q.mode=mode;
                bool ok=q.visit(s,ci,row[60],row[61]);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
                mc+=q.maskChecks;cuts+=q.maskCuts;
            }
            rows.push_back(r);
            nodes+=r.nodes;if(nodes>totalCap)throw std::runtime_error("total node cap");
            found+=r.status==1;exhausted+=r.status==0;capped+=r.status==2;
            if(run==0)ref[i]=r;
            else if(ref[i].status!=2 && r.status!=2 &&
                    (ref[i].status!=r.status || ref[i].tail!=r.tail))
                throw std::runtime_error("outcome mismatch");
        }
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<mode<<",\"nodes\":"<<nodes<<",\"found\":"<<found
            <<",\"exhausted\":"<<exhausted<<",\"capped\":"<<capped
            <<",\"mask_checks\":"<<mc<<",\"mask_cuts\":"<<cuts<<",\"seconds\":"
            <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"cases\":[";
        for(size_t i=0;i<rows.size();i++) {
            if(i)std::cout<<",";
            std::cout<<"["<<rows[i].status<<",\""<<rows[i].tail<<"\","<<rows[i].nodes<<"]";
        }
        std::cout<<"]}";
    }
    std::cout<<"]\n";
}

#endif
