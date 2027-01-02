// Compile beside the isolated deterministic family_wave_many.cpp source.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
#include <sstream>
#include <type_traits>
int main(int argc,char** argv)try{
    using namespace many;
    check(argc==4,"model control output-prefix");
    auto* old=cout.rdbuf(cerr.rdbuf());
    threads=2;init(argv[1],argv[2],1);build();
    cout.rdbuf(old);
    cout<<"READY"<<endl;
    string line;
    while(getline(cin,line)){
        istringstream in(line);U f;int n=0;
        while(in>>f){
            check(f<N,"edge");
            ofstream rs(string(argv[3])+to_string(f)+".right",ios::binary);
            L count=0;
            pathsFor(f,5,[&](const Part& t){
                for(const auto& x:ball[t.e]){
                    L token=t.token(x);rs.write((char*)&token,8);count++;
                }
            });
            check(rs.flush().good(),"output");n++;
            cerr<<"stream "<<f<<" tokens "<<count<<endl;
        }
        check(n>0&&in.eof(),"request");
        cout<<"DONE "<<n<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
