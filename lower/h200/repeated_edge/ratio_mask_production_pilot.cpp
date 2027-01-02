// Actual target suffix searches. Same static-ratio DFS with and without masks.
#define FTO_RATIO_SEARCH_LIBRARY
#include "joint_palette_ratio_mask.cpp"
struct PilotRow { int status; std::string tail; };
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);
    init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");
    ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288||masks.size()!=jointDist.size()||ratioDist.size()!=jointDist.size())return 3;
    goalCorner.resize(11520);
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,62>>(d+"/pilot-starts");
    std::vector<PilotRow> ref;
    std::cout<<"[";
    const int order[]={0,2,2,0};
    for(int run=0;run<4;run++) {
        uint64_t nodes=0,cuts=0,checks=0,found=0,empty=0,capped=0;
        std::vector<PilotRow> rows;
        auto start=std::chrono::steady_clock::now();auto cpu=std::clock();
        for(auto row:starts) {
            S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            RatioSearch q;q.cap=cap;q.mode=order[run];
            bool ok=q.visit(s,ci,row[60],row[61]);
            PilotRow r{ok?1:q.capped?2:0,""};
            if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            nodes+=q.nodes;cuts+=q.cuts;checks+=q.checks;
            found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
            rows.push_back(r);
        }
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        if(run==0)ref=rows;
        else for(size_t i=0;i<rows.size();i++)
            if(ref[i].status!=2 && rows[i].status!=2 &&
               (ref[i].status!=rows[i].status || ref[i].tail!=rows[i].tail))
                throw std::runtime_error("different completed result");
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<order[run]<<",\"seconds\":"<<sec
          <<",\"cpu_seconds\":"<<double(std::clock()-cpu)/CLOCKS_PER_SEC
          <<",\"nodes\":"<<nodes<<",\"mask_checks\":"<<checks<<",\"mask_cuts\":"<<cuts
          <<",\"found\":"<<found<<",\"exhausted\":"<<empty<<",\"capped\":"<<capped<<",\"hits\":[";
        bool first=true;
        for(size_t i=0;i<rows.size();i++)if(rows[i].status==1) {
            if(!first)std::cout<<",";first=false;
            std::cout<<"["<<i<<",\""<<rows[i].tail<<"\"]";
        }
        std::cout<<"]}";
    }
    std::cout<<"]\n";
}
