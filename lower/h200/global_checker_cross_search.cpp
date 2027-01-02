// Optional cross-palette gate on the existing fixed-prefix CPU search.
// All cross projections are exact lower bounds. No GPU code.
#define FTO_RATIO_SEARCH_LIBRARY
#include "repeated_edge/joint_palette_ratio_mask.cpp"
#include <fstream>

struct CrossTable {
    int n=0;
    std::vector<uint16_t> cs;
    std::vector<uint8_t> sa,sb,dist;
    std::vector<int> rep,rid;
    std::vector<std::vector<int>> ties;
    void init(const std::string& dir,int syms) {
        n=syms;
        cs=read<uint16_t>(dir+"/corner-sym-u16le");
        sa=read<uint8_t>(dir+"/sym-a");sb=read<uint8_t>(dir+"/sym-b");
        dist=read<uint8_t>(dir+"/distance");
        if(cs.size()!=11520*n||sa.size()!=220*n||sb.size()!=220*n)
            throw std::runtime_error("cross table size");
        rep.resize(11520);rid.assign(11520,-1);ties.resize(11520);
        int r=0;
        for(int c=0;c<11520;c++) {
            auto p=cs.begin()+c*n;
            rep[c]=*std::min_element(p,p+n);
            if(rep[c]==c)rid[c]=r++;
            for(int g=0;g<n;g++)if(p[g]==rep[c])ties[c].push_back(g);
        }
        if(dist.size()!=size_t(r)*220*220)throw std::runtime_error("cross distances");
    }
    int h(int c,int a,int b) const {
        int low=220*220;
        for(int g:ties[c])low=std::min(low,int(sa[g*220+a])*220+sb[g*220+b]);
        return dist[rid[rep[c]]*220*220+low];
    }
};
struct CrossRoute {
    int table,a,b;
    std::array<uint16_t,11520> corners;
    std::array<uint8_t,220> ma,mb;
};
CrossTable crossTables[2];
std::vector<CrossRoute> crossRoutes;
std::array<uint8_t,24> crossSites;
std::array<int,4096> crossRank;
void init_cross(const std::string& d) {
    crossSites=read<decltype(crossSites)>(d+"/sites").at(0);
    crossTables[0].init(d+"/0",24);crossTables[1].init(d+"/1",72);
    crossRank.fill(-1);int r=0;
    for(int m=0;m<4096;m++)if(__builtin_popcount((unsigned)m)==3)crossRank[m]=r++;
    std::ifstream f(d+"/routes",std::ios::binary);
    for(int j=0;j<16;j++) {
        CrossRoute v;
        uint8_t h[3];f.read((char*)h,3);v.table=h[0];v.a=h[1];v.b=h[2];
        f.read((char*)v.corners.data(),sizeof(v.corners));
        f.read((char*)v.ma.data(),sizeof(v.ma));f.read((char*)v.mb.data(),sizeof(v.mb));
        if(!f||v.table>1)throw std::runtime_error("cross route");
        crossRoutes.push_back(v);
    }
    if(f.peek()!=EOF)throw std::runtime_error("cross trailing data");
}
int cross_h(const S& s,int ci,int limit=255) {
    int masksA[60]={},masksB[60]={};
    for(int j=0;j<12;j++) {
        masksA[s[crossSites[j]]]|=1<<j;
        masksB[s[crossSites[12+j]]]|=1<<j;
    }
    int best=0;
    for(const auto& r:crossRoutes) {
        int a=crossRank[masksA[r.a]],b=crossRank[masksB[r.b]];
        if(a<0||b<0)throw std::runtime_error("cross palette");
        best=std::max(best,crossTables[r.table].h(r.corners[ci],r.ma[a],r.mb[b]));
        if(best>limit)return best;
    }
    return best;
}
struct CrossSearch {
    uint64_t nodes=0,cap=0,crossChecks=0,crossCuts=0;
    bool capped=false;
    std::vector<int> path,answer;
    bool visit(const S& s,int ci,int last,int left) {
        if(nodes>=cap){capped=true;return false;}
        ++nodes;
        if(goalCorner[ci]&&goals.count(std::string((char*)s.data(),60))) {
            answer=path;return true;
        }
        if(!left)return false;
        if(left<11 && (joint_h(s,ci,false)>left || joint_h(s,ci,true)>left))return false;
        if(left>=2 && left<=11) {
            auto a=project(s,ci,0),b=project(s,ci,1);
            if(!(allowed(a,left)&allowed(b,left)))return false;
        }
        if(left<=10 && ratio_h(s,ci,false)+ratio_h(s,ci,true)>3*left)return false;
        if(left<=10) {
            ++crossChecks;
            if(cross_h(s,ci,left)>left){++crossCuts;return false;}
        }
        uint64_t checks=0;
        if(reject(s,ci,left,3,checks))return false;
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
    if(argc!=3)return 2;
    std::string d=argv[1],cross=argv[2];init_joint(d);init_cross(cross);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288||masks.size()!=jointDist.size()||ratioDist.size()!=jointDist.size())return 3;
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        if(goalCorner.empty())goalCorner.resize(11520);
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,61>>(d+"/cross-starts");
    auto expected=read<uint8_t>(cross+"/holdout-cross");
    if(starts.size()!=expected.size())throw std::runtime_error("holdout length");
    for(size_t i=0;i<starts.size();i++) {
        S s;std::copy_n(starts[i].begin(),60,s.begin());
        int ci=corners.at(std::string((char*)s.data(),24));
        if(cross_h(s,ci)!=expected[i])throw std::runtime_error("Python cross control");
    }
    std::vector<ResultRow> ref;
    std::cout<<"{\"runs\":[";
    int modes[]={0,1,1,0,0,1};
    for(int run=0;run<6;run++) {
        int mode=modes[run];uint64_t nodes=0,checks=0,cuts=0;int found=0,empty=0,capped=0;
        auto start=std::chrono::steady_clock::now();
        std::vector<ResultRow> rows;
        for(auto row:starts) {
            S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            ResultRow r;
            if(mode==0) {
                RatioSearch q;q.cap=1000000;q.mode=2;
                bool ok=q.visit(s,ci,row[60],12);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            } else {
                CrossSearch q;q.cap=1000000;
                bool ok=q.visit(s,ci,row[60],12);
                r={ok?1:q.capped?2:0,"",q.nodes};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
                checks+=q.crossChecks;cuts+=q.crossCuts;
            }
            rows.push_back(r);nodes+=r.nodes;
            found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
        }
        if(run==0)ref=rows;
        else for(size_t i=0;i<rows.size();i++)
            if(ref[i].status!=2&&rows[i].status!=2 &&
               (ref[i].status!=rows[i].status||ref[i].tail!=rows[i].tail))
                throw std::runtime_error("cross result mismatch");
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<mode<<",\"nodes\":"<<nodes<<",\"cross_checks\":"<<checks
                 <<",\"cross_cuts\":"<<cuts<<",\"found\":"<<found<<",\"exhausted\":"<<empty
                 <<",\"capped\":"<<capped<<",\"seconds\":"
                 <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}";
    }
    std::cout<<"],\"cases\":[";
    for(size_t i=0;i<ref.size();i++) {
        if(i)std::cout<<",";
        std::cout<<"["<<ref[i].status<<",\""<<ref[i].tail<<"\"]";
    }
    std::cout<<"],\"controls\":[";
    auto controls=read<S>(d+"/cross-controls");
    for(size_t i=0;i<controls.size();i++) {
        S s=controls[i];int ci=corners.at(std::string((char*)s.data(),24));
        RatioSearch a;a.cap=1000000;a.mode=2;
        CrossSearch b;b.cap=1000000;
        if(!a.visit(s,ci,16,12)||!b.visit(s,ci,16,12)||a.answer!=b.answer)
            throw std::runtime_error("planted control");
        if(i)std::cout<<",";
        std::cout<<"\"";
        for(int m:b.answer)std::cout<<"0123456789abcdef"[m];
        std::cout<<"\"";
    }
    std::cout<<"]}\n";
}
