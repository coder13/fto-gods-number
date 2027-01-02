#define FAMILY_FAN_LIBRARY
#define main unused_dual_main
#include "family_wave_dual.cpp"
#undef main
using namespace slice;
int main(int argc,char** argv)try{
    require(argc==3);setup(argv[1],argv[2]);init();prepare();
    Site offset[T];offset[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];offset[t]=applyMove(offset[i],p);
        offset[t+unit[j]]=applyMove(offset[t],p);
    }
    vector<Site> g(H);
    for(U c=0;c<C;c++)for(U t=0;t<T;t++)g[c*T+t]=applyMove(core[c],offset[t]);
    unsigned long long mismatches=0;
    for(U c=0;c<C;c++)for(U t=0;t<T;t++)for(U j=0;j<8;j++){
        U d=arc[c][j]*T+nextT[t][j],m=faces[j%4]+8*(j/4);
        mismatches+=applyMove(g[c*T+t],a.moves[m])!=g[d];
    }
    cout<<"physical_transition_mismatches "<<mismatches<<" of "<<8ULL*H<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
