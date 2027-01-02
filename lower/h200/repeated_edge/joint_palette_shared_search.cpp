// Shared-root gate adapter for the bounded full-state suffix search.
#define FTO_TARGET_SEARCH_LIBRARY
#define FTO_JOINT_LIBRARY
#include "joint_palette_target_search.cpp"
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
            for(int j=0;j<12;j++)code|=int(jointSC[g][pal[jointSP[g][j]]])<<(2*j);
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
struct Outcome {
    uint8_t status;std::string tail;
    bool operator==(const Outcome& o)const{return status==o.status && tail==o.tail;}
};
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]),totalCap=std::stoull(argv[3]);
    init_joint(d);
    auto fs=read<S>(d+"/goals");
    goalCorner.resize(11520);
    for(auto f:fs) {
        goals.insert(std::string((char*)f.data(),60));
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto jobs=read<std::array<uint8_t,52>>(d+"/jobs");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    std::vector<Outcome> ref(jobs.size()*11520);
    std::cout<<"{\"runs\":[";
    const int order[]={0,1,1,0};
    for(int run=0;run<4;run++) {
        bool cached=order[run];uint64_t nodes=0,found=0,exhausted=0,capped=0,rootCuts=0;
        auto start=std::chrono::steady_clock::now();auto cpu=std::clock();
        for(size_t j=0;j<jobs.size();j++) {
            auto job=jobs[j];S body{};std::copy_n(job.begin(),36,body.begin()+24);
            int last=16;
            std::array<uint16_t,11520> after;
            for(int c=0;c<11520;c++)after[c]=c;
            for(int p=36;p<52;p++)if(job[p]!=255) {
                int m=job[p];body=move_state(body,moves[m]);last=m;
                for(auto& c:after)c=cornerMoves[c][m];
            }
            if(last==16)throw std::runtime_error("empty prefix");
            int length=0;for(int p=36;p<52;p++)length+=job[p]!=255;
            int left=23-length;
            if(left<1||left>10)throw std::runtime_error("budget");
            PairImages img;
            if(cached)img=palette_images(body);
            for(int c=0;c<11520;c++) {
                int ci=after[c];S s=body;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                Search q{};q.cap=cap;q.mode=1;
                bool pass=true;
                if(cached)pass=distance(ci,img[0])<=left && distance(jointSide[ci],img[1])<=left;
                bool ok=false;
                if(pass)ok=q.visit(s,ci,last,left,cached);
                else {q.nodes=1;++rootCuts;}
                nodes+=q.nodes;
                if(nodes>totalCap)throw std::runtime_error("per-run node cap");
                Outcome out{uint8_t(ok?1:q.capped?2:0),""};
                if(ok)for(int m:q.answer)out.tail+="0123456789abcdef"[m];
                if(run==0)ref[j*11520+c]=out;
                else if(!(ref[j*11520+c]==out))throw std::runtime_error("outcome mismatch");
                if(out.status==1)found++;else if(out.status==2)capped++;else exhausted++;
            }
        }
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        if(run)std::cout<<",";
        std::cout<<"{\"cached\":"<<(cached?"true":"false")<<",\"nodes\":"<<nodes
            <<",\"found\":"<<found<<",\"exhausted\":"<<exhausted<<",\"capped\":"<<capped
            <<",\"cached_root_cuts\":"<<rootCuts<<",\"seconds\":"<<sec
            <<",\"cpu_seconds\":"<<double(std::clock()-cpu)/CLOCKS_PER_SEC<<"}";
    }
    std::cout<<"],\"hits\":[";
    bool first=true;
    for(size_t i=0;i<ref.size();i++)if(ref[i].status==1) {
        if(!first)std::cout<<",";first=false;
        std::cout<<"["<<i/11520<<","<<i%11520<<",\""<<ref[i].tail<<"\"]";
    }
    std::cout<<"]}\n";
}
