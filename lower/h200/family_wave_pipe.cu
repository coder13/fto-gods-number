// Keep the same device tables across all selected lists in each mode.
#define WAVE_PIPELINE
#include "family_wave_device.cu"
#include <fstream>
int main(int argc,char** argv)try{
    using namespace wavegpu;
    check(argc>2);bool fast=string(argv[1])=="pipeline";
    check(fast||string(argv[1])=="baseline");
    auto start=sec();
    auto tables=load<Tables>("tables");check(tables.size()==1);
    Device<Tables> d(1);d.put(tables.data());
    Device<Replay> r(1);
    if(fast){
        auto host=load<Replay>("replay.bin");check(host.size()==1);r.put(host.data());
    }
    ifstream expected("edgekeys");check(bool(expected));
    printf("device_setup_s %.6f\n",sec()-start);
    for(int i=2;i<argc;i++){
        Word e;check(bool(expected>>e));
        double begin=sec();
        run(d.p,argv[i],1,fast?r.p:nullptr,e);
        printf("finished %s seconds %.6f\n",argv[i],sec()-begin);fflush(stdout);
    }
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
