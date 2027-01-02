#define main unused_overlap_main
#include "family_wave_mixed_overlap.cpp"
#undef main
int main(int argc,char** argv)try{
    require(argc>=4);setup(argv[1],argv[2]);init();prepare();
    for(int i=3;i<argc;i++){
        ifstream f(argv[i],ios::binary);L tok;Site first;U j=0,wrong=0;
        while(f.read((char*)&tok,8)){
            auto x=startToken(tok);
            if(!j)first=x;
            if(!equal(x.begin()+24,x.begin()+36,first.begin()+24))wrong++;
            j++;
        }
        cout<<argv[i]<<" tokens "<<j<<" differing_edges "<<wrong<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
