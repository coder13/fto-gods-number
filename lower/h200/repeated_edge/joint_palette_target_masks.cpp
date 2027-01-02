// Compare necessary gates on every corner of selected frozen target bodies.
#define FTO_JOINT_LIBRARY
#include "joint_palette_real_bench.cpp"
int main(int argc,char**argv) {
    if(argc<2 || argc>5)return 2;
    std::string d=argv[1];init_joint(d);
    auto bodies=read<std::array<uint8_t,36>>(d+"/bodies");
    auto cr=read<std::array<uint8_t,24>>(d+"/corners");
    if(argc>=3 && std::string(argv[2])=="look") {
        auto controls=read<std::array<uint8_t,61>>(d+"/lookahead-controls");
        auto pass=[](const S& s,int ci,int k) {
            return joint_h(s,ci,false)<=k && joint_h(s,ci,true)<=k;
        };
        auto look=[&](const S& s,int ci,int k,uint64_t& children) {
            if(!pass(s,ci,k))return false;
            for(int m=0;m<16;m++) {
                ++children;
                S t=move_state(s,moves[m]);
                if(pass(t,cornerMoves[ci][m],k-1))return true;
            }
            return false;
        };
        uint64_t cc=0;
        for(auto row:controls) {
            S s;std::copy_n(row.begin(),60,s.begin());
            int ci=corners.at(std::string((char*)s.data(),24));
            if(!look(s,ci,row[60],cc))throw std::runtime_error("planted lookahead");
        }
        std::cout<<"[";
        for(int k=7;k<=9;k++) {
            uint64_t base=0,joint=0,both=0,lookjoint=0,lookboth=0,children=0,checks=0;
            auto t=std::chrono::steady_clock::now();
            for(auto b:bodies)for(int ci=0;ci<11520;ci++) {
                S s;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                std::copy(b.begin(),b.end(),s.begin()+24);
                bool j=pass(s,ci,k), a=!reject(s,ci,k,3,checks);
                bool l=j && look(s,ci,k,children);
                base+=a;joint+=j;both+=a&&j;lookjoint+=l;lookboth+=a&&l;
            }
            double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
            if(k!=7)std::cout<<",";
            std::cout<<"{\"budget\":"<<k<<",\"baseline\":"<<base<<",\"joint\":"<<joint
                <<",\"both\":"<<both<<",\"look_joint\":"<<lookjoint<<",\"look_both\":"<<lookboth
                <<",\"child_checks\":"<<children<<",\"seconds\":"<<sec<<"}";
        }
        std::cout<<"]\n";return 0;
    }
    if(argc==4) {
        auto ref=read<std::array<uint8_t,1440>>(d+"/reference");
        if(ref.size()!=bodies.size())throw std::runtime_error("reference size");
        uint64_t passed=0;
        for(size_t b=0;b<bodies.size();b++)for(int ci=0;ci<11520;ci++) {
            S s;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
            std::copy(bodies[b].begin(),bodies[b].end(),s.begin()+24);
            bool actual=joint_h(s,ci,false)<=8 && joint_h(s,ci,true)<=8;
            bool expected=(ref[b][ci/8]>>(ci%8))&1;
            if(actual!=expected)throw std::runtime_error("reference bit mismatch");
            passed+=actual;
        }
        std::cout<<passed<<"\n";return 0;
    }
    if(argc==3) {
        std::cout<<"[";
        const int order[]={0,1,2,3,3,2,1,0,0,1,2,3};
        for(int run=0;run<12;run++) {
            uint64_t count=0,checks=0;
            int mode=order[run];
            auto t=std::chrono::steady_clock::now();auto cpu=std::clock();
            for(auto b:bodies)for(int ci=0;ci<11520;ci++) {
                S s;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
                std::copy(b.begin(),b.end(),s.begin()+24);
                auto base=[&](){return !reject(s,ci,8,3,checks);};
                auto joint=[&](){return joint_h(s,ci,false)<=8 && joint_h(s,ci,true)<=8;};
                bool pass=mode==0 ? base() : mode==1 ? joint() :
                          mode==2 ? base() && joint() : joint() && base();
                count+=pass;
            }
            double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
            if(run)std::cout<<",";
            std::cout<<"{\"mode\":"<<mode<<",\"pass\":"<<count<<",\"checks\":"<<checks
                     <<",\"seconds\":"<<sec<<",\"cpu_seconds\":"<<double(std::clock()-cpu)/CLOCKS_PER_SEC<<"}";
        }
        std::cout<<"]\n";return 0;
    }
    std::cout<<"[";
    for(int budget=8;budget<=10;budget++) {
        uint64_t counts[2][2]={}, checks=0;
        auto t=std::chrono::steady_clock::now();
        for(auto b:bodies)for(int ci=0;ci<11520;ci++) {
            S s;std::copy(cr[ci].begin(),cr[ci].end(),s.begin());
            std::copy(b.begin(),b.end(),s.begin()+24);
            bool base=!reject(s,ci,budget,3,checks);
            bool joint=joint_h(s,ci,false)<=budget && joint_h(s,ci,true)<=budget;
            counts[base][joint]++;
        }
        double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
        if(budget!=8)std::cout<<",";
        std::cout<<"{\"budget\":"<<budget<<",\"neither\":"<<counts[0][0]
            <<",\"joint_only_pass\":"<<counts[0][1]<<",\"baseline_only_pass\":"<<counts[1][0]
            <<",\"both_pass\":"<<counts[1][1]<<",\"baseline_symmetry_checks\":"<<checks
            <<",\"seconds\":"<<seconds<<"}";
    }
    std::cout<<"]\n";
}
