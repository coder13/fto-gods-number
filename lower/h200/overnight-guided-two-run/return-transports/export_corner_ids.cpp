// Export the native corner numbering for independent sample replay.
#define GUIDE_LIBRARY
#include "../guided.cpp"
int main(int argc,char**argv)try{
    using namespace guide;
    check(argc==3,"model output.bin");threads=2;many::init(argv[1],"/dev/null",0);
    ofstream out(argv[2],ios::binary);check(bool(out),"output");
    for(U c=0;c<Cc;c++)out.write((const char*)corners[c].data(),24);
    check(bool(out),"write");
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
