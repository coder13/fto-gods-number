// Bounded full-state continuation search for fixed real target prefixes.
#define FTO_JOINT_LIBRARY
#include "joint_palette_real_bench.cpp"
#include <unordered_set>
#include <sstream>

std::unordered_set<std::string> goals;
std::vector<uint8_t> goalCorner;
struct Search {
    uint64_t nodes=0, checks=0, jointChecks=0, cuts=0, cap;
    int mode; bool capped=false; std::vector<int> path, answer;
    bool visit(const S& s,int ci,int last,int left,bool jointPrechecked=false) {
        if(nodes>=cap){capped=true;return false;}
        ++nodes;
        if(goalCorner[ci] && goals.count(std::string((char*)s.data(),60))) {
            answer=path;return true;
        }
        if(!left)return false;
        if(mode && left<11 && !jointPrechecked) {
            ++jointChecks;
            if(joint_h(s,ci,false)>left || joint_h(s,ci,true)>left){++cuts;return false;}
        }
        if(reject(s,ci,left,3,checks))return false;
        for(int m=0;m<16;m++)if(last==16 || allowMove[16*last+m]) {
            path.push_back(m);
            bool found=visit(move_state(s,moves[m]),cornerMoves[ci][m],m,left-1);
            path.pop_back();
            if(found)return true;
            if(capped)return false;
        }
        return false;
    }
};
#ifndef FTO_TARGET_SEARCH_LIBRARY
int main(int argc,char** argv) {
    if(argc!=4)return 2;
    std::string d=argv[1];uint64_t cap=std::stoull(argv[2]);int repeats=std::stoi(argv[3]);
    if(!cap||repeats<1||repeats>3)return 3;
    init_joint(d);
    auto frames=read<S>(d+"/goals");
    goalCorner.resize(11520);
    for(auto f:frames) {
        goals.insert(std::string((char*)f.data(),60));
        goalCorner[corners.at(std::string((char*)f.data(),24))]=1;
    }
    auto starts=read<std::array<uint8_t,62>>(d+"/search-starts");
    std::cout<<"[";
    for(int run=0;run<2*repeats;run++) {
        int mode=(run/2)%2 ? 1-run%2 : run%2;
        if(run)std::cout<<",";
        std::cout<<"{\"joint_first\":"<<(mode?"true":"false")<<",\"cases\":[";
        auto start=std::chrono::steady_clock::now();
        for(size_t i=0;i<starts.size();i++) {
            auto row=starts[i];S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            Search q{};q.cap=cap;q.mode=mode;
            bool found=q.visit(s,ci,row[60],row[61]);
            if(i)std::cout<<",";
            std::cout<<"{\"status\":\""<<(found?"found":q.capped?"capped":"exhausted")
                <<"\",\"nodes\":"<<q.nodes<<",\"baseline_checks\":"<<q.checks
                <<",\"joint_checks\":"<<q.jointChecks<<",\"joint_cuts\":"<<q.cuts<<",\"tail\":\"";
            for(int m:q.answer)std::cout<<"0123456789abcdef"[m];
            std::cout<<"\"}";
        }
        std::cout<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}";
    }
    std::cout<<"]\n";
}

#endif
