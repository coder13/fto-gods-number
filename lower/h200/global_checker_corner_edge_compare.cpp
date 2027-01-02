// Compare the existing projected gates with corner+edge radius membership.
#define FTO_RATIO_SEARCH_LIBRARY
#include "repeated_edge/joint_palette_ratio_mask.cpp"
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    std::string d=argv[1];init_joint(d);
    gmove=read<std::array<uint8_t,16>>(d+"/gm");
    smove=read<decltype(smove)>(d+"/sm").at(0);
    masks=read<uint32_t>(d+"/descent");ratioDist=read<uint8_t>(d+"/weighted-R");
    auto queries=read<S>(d+"/queries");
    std::cout<<"[";
    for(size_t i=0;i<queries.size();i++) {
        S s=queries[i];int ci=corners.at(std::string((char*)s.data(),24));
        int pass=0;
        for(int k=1;k<=8;k++){
            if(joint_h(s,ci,false)>k || joint_h(s,ci,true)>k)continue;
            auto a=project(s,ci,0),b=project(s,ci,1);
            if(!(allowed(a,k)&allowed(b,k)))continue;
            if(ratio_h(s,ci,false)+ratio_h(s,ci,true)>3*k)continue;
            uint64_t checks=0;
            if(reject(s,ci,k,3,checks))continue;
            pass|=1<<(k-1);
        }
        if(i)std::cout<<",";
        std::cout<<pass;
    }
    std::cout<<"]\n";
}
