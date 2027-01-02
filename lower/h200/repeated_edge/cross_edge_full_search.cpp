// Compare an full-edge PDB, including its inverse lookup, in bounded suffix DFS.
#define main unused_cross_search_main
#include "../global_checker_cross_search.cpp"
#undef main
std::vector<uint8_t> edge8;
int edge_rank(const int* e) {
    int used=0,r=0;
    for(int i=0;i<10;i++) {
        int x=e[i];
        if(x<0||x>=12||(used&(1<<x)))throw std::runtime_error("edge rank");
        r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));
        used|=1<<x;
    }
    return r;
}
int edge_bound(const S& s,bool inverse) {
    int p[12],e[10];
    for(int j=0;j<12;j++)p[j]=int(s[24+j])-24;
    if(inverse)for(int i=0;i<10;i++)e[i]=p[i];
    else {
        int pos[12];for(int j=0;j<12;j++)pos[p[j]]=j;
        for(int i=0;i<10;i++)e[i]=pos[i];
    }
    return edge8[edge_rank(e)];
}
struct EdgeSearch {
    uint64_t nodes=0,cap=0,edgeChecks=0,edgeCuts=0,baseChecks=0;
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
        if(left==8||left==9) {
            auto a=project(s,ci,0),b=project(s,ci,1);
            if(!(allowed(a,left)&allowed(b,left)))return false;
        }
        if(left<=10 && ratio_h(s,ci,false)+ratio_h(s,ci,true)>3*left)return false;
        if(left<=10 && cross_h(s,ci,left)>left)return false;
        if(mode && left<=9) {
            ++edgeChecks;
            if(edge_bound(s,false)>left ||
               (mode==2 && edge_bound(s,true)>left)) {++edgeCuts;return false;}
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
struct EdgeRow {int status;std::string tail;};
int main(int argc,char**argv) {
    if(argc!=5)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);
    init_joint(d);init_cross(argv[3]);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");ratioDist=read<uint8_t>(d+"/weighted-R");
    edge8=read<uint8_t>(argv[4]);
    if(gmove.size()!=288||masks.size()!=jointDist.size()||ratioDist.size()!=jointDist.size()
       ||edge8.size()!=239500800)return 3;
    goalCorner.resize(11520);
    for(auto f:read<S>(d+"/goals")) {
        goals.insert(std::string((char*)f.data(),60));
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
        if(edge_bound(f,false)!=0||edge_bound(f,true)!=0)
            throw std::runtime_error("edge goal bound");
    }
    auto starts=read<std::array<uint8_t,62>>(d+"/pilot-starts");
    std::vector<EdgeRow> ref;
    const int order[]={0,1,1,0};
    std::cout<<"[";
    for(int run=0;run<4;run++) {
        uint64_t nodes=0,ec=0,ex=0,found=0,empty=0,capped=0;
        std::vector<EdgeRow> rows;auto start=std::chrono::steady_clock::now();
        for(auto row:starts) {
            S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            EdgeSearch q;q.cap=cap;q.mode=order[run];
            bool ok=q.visit(s,ci,row[60],row[61]);
            EdgeRow r{ok?1:q.capped?2:0,""};
            if(ok)for(int m:q.answer)r.tail+="0123456789abcdef"[m];
            nodes+=q.nodes;ec+=q.edgeChecks;ex+=q.edgeCuts;
            found+=r.status==1;empty+=r.status==0;capped+=r.status==2;rows.push_back(r);
        }
        if(run==0)ref=rows;
        else for(size_t i=0;i<rows.size();i++)
            if(ref[i].status!=2 && rows[i].status!=2 &&
               (ref[i].status!=rows[i].status || ref[i].tail!=rows[i].tail))
                throw std::runtime_error("edge outcome mismatch");
        if(run)std::cout<<",";
        std::cout<<"{\"mode\":"<<order[run]<<",\"seconds\":"
          <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
          <<",\"nodes\":"<<nodes<<",\"edge_checks\":"<<ec<<",\"edge_cuts\":"<<ex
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
