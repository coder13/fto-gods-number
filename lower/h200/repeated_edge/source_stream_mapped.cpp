// Experimental compact cache for source_stream's token-only frontier.
// Only word is consumed by Part::token; row and site are unused here.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
#include <sstream>

using namespace many;
#include "token_map.hpp"
int main(int argc,char** argv)try{
    check(argc==4,"model control output-prefix");
    auto* old=cout.rdbuf(cerr.rdbuf());
    threads=2;init(argv[1],argv[2],1);
    build();
    cout.rdbuf(old);cout<<"READY"<<endl;
    string line;
    while(getline(cin,line)){
        istringstream in(line);U f;int n=0;
        while(in>>f){
            check(f<N,"edge");
            ofstream rs(string(argv[3])+to_string(f)+".right",ios::binary);
            array<L,8192> buffer{};size_t used=0;
            auto flush=[&](){
                if(used){rs.write((const char*)buffer.data(),used*sizeof(L));used=0;}
            };
            pathsFor(f,5,[&](const Part& t){
                TokenMap mapping(t);
                for(const auto& x:ball[t.e]){
#ifdef AUDIT_TOKEN_MAP
                    check(mapping.encode(x)==t.token(x),"token mapping");
#endif
                    buffer[used++]=mapping.encode(x);
                    if(used==buffer.size())flush();
                }
            });
            flush();check(rs.flush().good(),"output");n++;
        }
        check(n>0&&in.eof(),"request");cout<<"DONE "<<n<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
