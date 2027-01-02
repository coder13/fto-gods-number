// Factor the root projection across all corner assignments before suffix DFS.
#define FTO_RATIO_SEARCH_LIBRARY
#include "joint_palette_ratio_mask.cpp"
using PilotImages=std::array<std::array<int,288>,2>;
PilotImages images_for_body(const S& s) {
    PilotImages out;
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
struct CachedProjection {int id,g,side;};
CachedProjection cached_projection(int ci,const PilotImages& images,int side) {
    int c=side?jointSide[ci]:ci,low=369600,best=-1;
    for(int g:jointTies[c])if(images[side][g]<low) {low=images[side][g];best=g;}
    if(best<0)throw std::runtime_error("canonical");
    return {jointRID[jointRep[c]]*369600+low,best,side};
}
bool root_reject(int ci,const PilotImages& images,int left) {
    auto a=cached_projection(ci,images,0),b=cached_projection(ci,images,1);
    if(jointDist[a.id]>left||jointDist[b.id]>left)return true;
    auto ordinary=[&](CachedProjection p) {
        int h=jointDist[p.id];uint32_t m=masks[p.id];uint16_t d=0,n=0;
        for(int i=0;i<16;i++) {
            int x=gmove[p.g][p.side?smove[i]:i];
            if(m&(1u<<x))d|=uint16_t(1u<<i);
            if(m&(1u<<(16+x)))n|=uint16_t(1u<<i);
        }
        return allowed({h,d,n},left);
    };
    if(left>=2 && left<=11 && !(ordinary(a)&ordinary(b)))return true;
    return left<=10 && ratioDist[a.id]+ratioDist[b.id]>3*left;
}
struct RootOutcome {int status;std::string tail;};
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);
    init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288||masks.size()!=jointDist.size()||ratioDist.size()!=jointDist.size())return 3;
    goalCorner.resize(11520);
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto jobs=read<std::array<uint8_t,52>>(d+"/root-jobs");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    std::vector<RootOutcome> ref(jobs.size()*11520);
    std::cout<<"{\"runs\":[";
    const int order[]={0,1,1,0};
    for(int run=0;run<4;run++) {
        bool cached=order[run];uint64_t nodes=0,found=0,empty=0,capped=0,cuts=0;
        auto start=std::chrono::steady_clock::now();
        for(size_t j=0;j<jobs.size();j++) {
            auto job=jobs[j];S body{};std::copy_n(job.begin(),36,body.begin()+24);
            std::array<uint16_t,11520> after;for(int c=0;c<11520;c++)after[c]=c;
            int last=16,length=0;
            for(int p=36;p<52;p++)if(job[p]!=255) {
                int m=job[p];last=m;++length;body=move_state(body,moves[m]);
                for(auto& c:after)c=cornerMoves[c][m];
            }
            int left=23-length;
            if(left<2||left>10)throw std::runtime_error("budget");
            PilotImages images;if(cached)images=images_for_body(body);
            for(int c=0;c<11520;c++) {
                int ci=after[c];S s=body;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                RatioSearch q;q.cap=cap;q.mode=2;
                bool ok=false;
                if(cached && !goalCorner[ci] && root_reject(ci,images,left)) {q.nodes=1;++cuts;}
                else ok=q.visit(s,ci,last,left);
                RootOutcome r{ok?1:q.capped?2:0,""};
                if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
                nodes+=q.nodes;found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
                size_t i=j*11520+c;
                if(run==0)ref[i]=r;
                else if(ref[i].status!=2 && r.status!=2 &&
                       (ref[i].status!=r.status||ref[i].tail!=r.tail))
                    throw std::runtime_error("root outcome mismatch");
            }
        }
        if(run)std::cout<<",";
        std::cout<<"{\"cached\":"<<(cached?"true":"false")<<",\"seconds\":"
          <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
          <<",\"nodes\":"<<nodes<<",\"root_cuts\":"<<cuts<<",\"found\":"<<found
          <<",\"exhausted\":"<<empty<<",\"capped\":"<<capped<<"}";
    }
    std::cout<<"],\"hits\":[";bool first=true;
    for(size_t i=0;i<ref.size();i++)if(ref[i].status==1) {
        if(!first)std::cout<<",";first=false;
        std::cout<<"["<<i/11520<<","<<i%11520<<",\""<<ref[i].tail<<"\"]";
    }
    std::cout<<"]}\n";
}
