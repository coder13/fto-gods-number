// The grouped CPU implementation has a different key sort and gap algorithm.
#define FAMILY_STRIP_SCAN_LIBRARY
#define WAVE_PANEL_ORACLE
#include "family_wave_strip_scan.cpp"
int main(int argc,char** argv)try{
    using namespace scan6;
    require(argc>=6);setup(argv[1],argv[2]);init();prepare();initSide();initTr();
    slice::compile();fold::setupFold();
    compileBook(argv[3],"checked.universal");readBook(argv[4]);
    for(int j=5;j<argc;j++){
        string id=argv[j];cout<<"group "<<id<<endl;
        search("g"+id+".right","oracle"+id);
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
