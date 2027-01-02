// Compare full continuation search with a factored root prefilter.
#define FTO_CROSS_BATCH_LIBRARY
#include "cross_palette_batch_gate.cpp"

int main(int argc,char**argv) {
    if(argc!=4)return 2;
    std::string d=argv[1];init_joint(d);init_cross(argv[2]);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");ratioDist=read<uint8_t>(d+"/weighted-R");
    if(gmove.size()!=288||masks.size()!=jointDist.size()||ratioDist.size()!=jointDist.size())return 3;
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        if(goalCorner.empty())goalCorner.resize(11520);
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    auto words=read<std::array<uint8_t,16>>(d+"/prefixes");
    auto picks=read<uint16_t>(d+"/corner-picks");
    uint64_t cap=std::stoull(argv[3]);
    auto controls=read<std::array<uint8_t,62>>(d+"/positive-controls");
    std::vector<std::string> controlTails;
    for(auto row:controls) {
        S s;std::copy_n(row.begin(),60,s.begin());
        int ci=corners.at(std::string((char*)s.data(),24)),budget=row[61];
        auto ji=joint_images(s);auto xi=cross_images(s);
        if(joint_image_h(ci,ji[0])>budget || joint_image_h(jointSide[ci],ji[1])>budget ||
           cross_image_h(ci,xi,budget)>budget)throw std::runtime_error("planted root rejected");
        CrossSearch q;q.cap=cap;
        if(!q.visit(s,ci,row[60],budget))throw std::runtime_error("planted solution missed");
        std::string tail;for(int m:q.answer)tail+="0123456789abcdef"[m];
        controlTails.push_back(tail);
    }
    struct Row {int status;std::string tail;uint64_t nodes;};
    std::vector<Row> reference;
    std::cout<<"{\"control_tails\":[";
    for(size_t i=0;i<controlTails.size();i++){
        if(i)std::cout<<",";
        std::cout<<"\""<<controlTails[i]<<"\"";
    }
    std::cout<<"],\"positive_controls\":"<<controls.size()<<",\"runs\":[";
    int order[]={0,1,1,0,0,1};
    for(int run=0;run<6;run++) {
        int mode=order[run];uint64_t nodes=0,found=0,empty=0,capped=0,skips=0;
        std::vector<Row> rows;
        auto t=std::chrono::steady_clock::now();
        for(size_t b=0;b<bodies.size();b++)for(size_t p=0;p<words.size();p++) {
            S body{};std::copy(bodies[b].begin(),bodies[b].end(),body.begin()+24);
            int len=0;for(int m:words[p])if(m!=255){body=move_state(body,moves[m]);len++;}
            int budget=23-len;
            std::array<uint16_t,11520> trans;
            for(int c:picks) {
                int ci=c;for(int m:words[p])if(m!=255)ci=cornerMoves[ci][m];
                trans[c]=ci;
            }
            JointImages ji;CrossImages xi;
            if(mode){ji=joint_images(body);xi=cross_images(body);}
            for(int c:picks) {
                int ci=trans[c];S s=body;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                bool rejectRoot=mode && (joint_image_h(ci,ji[0])>budget ||
                    joint_image_h(jointSide[ci],ji[1])>budget ||
                    cross_image_h(ci,xi,budget)>budget);
                Row r{0,"",0};
                if(rejectRoot)++skips;
                else {
                    CrossSearch q;q.cap=cap;
                    int last=16;for(int m:words[p])if(m!=255)last=m;
                    bool ok=q.visit(s,ci,last,budget);
                    r={ok?1:q.capped?2:0,"",q.nodes};
                    if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
                }
                nodes+=r.nodes;found+=r.status==1;empty+=r.status==0;capped+=r.status==2;
                rows.push_back(r);
            }
        }
        if(run==0)reference=rows;
        else for(size_t i=0;i<rows.size();i++)
            if(reference[i].status!=2 && rows[i].status!=2 &&
              (reference[i].status!=rows[i].status||reference[i].tail!=rows[i].tail))
                throw std::runtime_error("search result mismatch");
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<mode<<",\"nodes\":"<<nodes<<",\"found\":"<<found
            <<",\"exhausted\":"<<empty<<",\"capped\":"<<capped<<",\"root_skips\":"<<skips
            <<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<"}";
    }
    std::cout<<"],\"cases\":[";
    for(size_t i=0;i<reference.size();i++) {
        if(i)std::cout<<",";
        std::cout<<"["<<reference[i].status<<",\""<<reference[i].tail<<"\"]";
    }
    std::cout<<"]}\n";
    return 0;
}
