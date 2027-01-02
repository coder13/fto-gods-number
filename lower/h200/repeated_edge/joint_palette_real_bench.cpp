// Compare the existing projected gates with the joint corner/palette gate.
// Reuse the exact baseline functions and move ordering from its DFS harness.
#define FTO_CORNER_BENCH_LIBRARY
#include "../corner_edge_colour_bench.cpp"
#undef FTO_CORNER_BENCH_LIBRARY

std::vector<uint16_t> jointCS, jointSide;
std::vector<uint8_t> jointDist;
std::vector<std::array<uint8_t,12>> jointSP;
std::vector<std::array<uint8_t,4>> jointSC;
std::vector<int> jointRep,jointRID;
std::vector<std::vector<int>> jointTies;
S sideP,sideC;
std::array<uint8_t,12> jointSites;
std::array<uint8_t,60> jointColours;

int joint_h(const S& s,int ci,bool other) {
    if(other)ci=jointSide[ci];
    int palette[12];
    for(int j=0;j<12;j++) {
        int v=other ? sideC[s[sideP[jointSites[j]]]] : s[jointSites[j]];
        palette[j]=jointColours[v];
        if(palette[j]>=4)throw std::runtime_error("palette");
    }
    int low=369600;
    for(int g:jointTies[ci]) {
        int code=0;
        for(int j=0;j<12;j++)code|=int(jointSC[g][palette[jointSP[g][j]]])<<(2*j);
        int rank=rank24[code];
        if(rank<0)throw std::runtime_error("rank");
        low=std::min(low,rank);
    }
    return jointDist[jointRID[jointRep[ci]]*369600+low];
}
struct JointResult {
    std::array<uint64_t,4> nodes{};
    uint64_t jointChecks=0,extraCuts=0,baselineChecks=0;
    double seconds=0,cpu=0;
};
void joint_dfs(const S& s,int ci,int last,int depth,int mode,JointResult& r) {
    r.nodes[depth-15]++;
    if(depth==18)return;
    int budget=23-depth;
    auto gate=[&]() {
        if(budget>=11)return false;
        ++r.jointChecks;
        if(joint_h(s,ci,false)>budget || joint_h(s,ci,true)>budget) {
            ++r.extraCuts;return true;
        }
        return false;
    };
    if(mode==2 && gate())return;
    if(reject(s,ci,budget,3,r.baselineChecks))return;
    if(mode==1 && gate())return;
    for(int m=0;m<16;m++)if(allowMove[16*last+m])
        joint_dfs(move_state(s,moves[m]),cornerMoves[ci][m],m,depth+1,mode,r);
}
void init_joint(const std::string& d,bool baseline=true) {
    moves=read<S>(d+"/moves");syms=read<S>(d+"/syms");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    for(int i=0;i<(int)cr.size();i++)corners.emplace(std::string((char*)cr[i].data(),24),i);
    auto sites=read<std::array<uint8_t,12>>(d+"/sites");edgeSites={sites.at(0)};colourSites={sites.at(1)};
    colour=read<decltype(colour)>(d+"/colours").at(0);
    allowMove=read<decltype(allowMove)>(d+"/allow").at(0);
    if(baseline) {
        edgeTable=read<uint8_t>(d+"/edge_center_pattern.bin");
        cornerTable=read<uint8_t>(d+"/corner_edge_colour_pattern.bin");
    }
    auto input=read<std::array<uint8_t,61>>(d+"/starts");
    for(auto x:input){Start s;std::copy_n(x.begin(),60,s.s.begin());s.last=x[60];starts.push_back(s);}
    if(moves.size()!=16||syms.size()!=32||corners.size()!=11520||
       (baseline && (edgeTable.size()!=132*369600||cornerTable.size()!=11520*12*220)))throw std::runtime_error("baseline tables");
    std::array<int,12> c={0,0,0,1,1,1,2,2,2,3,3,3};int i=0;
    do{int code=0;for(int j=0;j<12;j++)code|=c[j]<<(2*j);rank24[code]=i++;}
    while(std::next_permutation(c.begin(),c.end()));
    i=0;for(int m=0;m<4096;m++)if(__builtin_popcount((unsigned)m)==3)rank24[m]=i++;
    cornerMoves.resize(11520);cornerSyms.resize(11520);
    for(int k=0;k<11520;k++)for(int m=0;m<16;m++) {
        char buf[24];for(int j=0;j<24;j++)buf[j]=cr[k][moves[m][j]];
        cornerMoves[k][m]=corners.at(std::string(buf,24));
        for(int j=0;j<24;j++)buf[j]=syms[2*m+1][cr[k][syms[2*m][j]]];
        cornerSyms[k][m]=corners.at(std::string(buf,24));
    }
    jointCS=read<uint16_t>(d+"/joint-cs");jointSide=read<uint16_t>(d+"/joint-side");
    jointDist=read<uint8_t>(d+"/joint-dist");
    jointSP=read<std::array<uint8_t,12>>(d+"/joint-sp");
    jointSC=read<std::array<uint8_t,4>>(d+"/joint-sc");
    jointSites=read<decltype(jointSites)>(d+"/joint-sites").at(0);
    jointColours=read<decltype(jointColours)>(d+"/joint-colours").at(0);
    auto side=read<S>(d+"/joint-action");sideP=side.at(0);sideC=side.at(1);
    if(jointCS.size()!=11520*288||jointSide.size()!=11520||jointSP.size()!=288||jointSC.size()!=288)throw std::runtime_error("joint tables");
    jointRep.resize(11520);jointRID.assign(11520,-1);jointTies.resize(11520);
    int nrep=0;
    for(int c=0;c<11520;c++) {
        auto row=jointCS.begin()+c*288;
        jointRep[c]=*std::min_element(row,row+288);
        if(jointRep[c]==c)jointRID[c]=nrep++;
        for(int g=0;g<288;g++)if(row[g]==jointRep[c])jointTies[c].push_back(g);
    }
    if(jointDist.size()!=size_t(nrep)*369600)throw std::runtime_error("joint distances");
    auto controls=read<std::array<uint8_t,62>>(d+"/joint-controls");
    for(auto x:controls) {
        S s;std::copy_n(x.begin(),60,s.begin());
        int ci=corners.at(std::string((char*)s.data(),24));
        if(joint_h(s,ci,false)!=x[60]||joint_h(s,ci,true)!=x[61])
            throw std::runtime_error("independent joint control");
    }
}
#ifndef FTO_JOINT_LIBRARY
int main(int argc,char**argv) {
    if(argc!=2 && argc!=3)return 2;init_joint(argv[1]);
    std::cout<<"[";
    const int original[]={0,1,1,0,0,1}, reordered[]={0,1,2,2,1,0,0,1,2};
    const int* order=argc==3?reordered:original;
    int nruns=argc==3?9:6;
    for(int run=0;run<nruns;run++) {
        JointResult r;auto t=std::chrono::steady_clock::now();auto cpu=std::clock();
        for(auto& s:starts) {
            int ci=corners.at(std::string((char*)s.s.data(),24));
            joint_dfs(s.s,ci,s.last,15,order[run],r);
        }
        r.seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
        r.cpu=double(std::clock()-cpu)/CLOCKS_PER_SEC;
        if(run)std::cout<<",";
        std::cout<<"{\"joint\":"<<(order[run]?"true":"false")<<",\"order\":"<<order[run]<<",\"nodes\":["
                 <<r.nodes[0]<<","<<r.nodes[1]<<","<<r.nodes[2]<<","<<r.nodes[3]
                 <<"],\"baseline_checks\":"<<r.baselineChecks<<",\"joint_checks\":"<<r.jointChecks
                 <<",\"extra_cuts\":"<<r.extraCuts<<",\"seconds\":"<<r.seconds
                 <<",\"cpu_seconds\":"<<r.cpu<<"}";
    }
    std::cout<<"]\n";
}

#endif
