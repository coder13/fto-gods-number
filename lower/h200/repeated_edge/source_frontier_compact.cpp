// Experimental compact cache for source_stream's token-only frontier.
// Only word is consumed by Part::token; row and site are unused here.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
#include <sstream>

using namespace many;
#include "token_map.hpp"
const uint64_t magic = 0x46544f46524e5431ULL;
void put64(ostream& f,uint64_t x){
    for(int j=0;j<8;j++)f.put(char(x>>(8*j)));
    check(bool(f),"write");
}
uint64_t get64(istream& f){
    uint64_t x=0;
    for(int j=0;j<8;j++){int c=f.get();check(c!=EOF,"read");x|=uint64_t(c)<<(8*j);}
    return x;
}
void saveBall(const char* path){
    ofstream f(path,ios::binary);check(bool(f),"open snapshot");
    put64(f,magic);put64(f,N);
    for(auto& bucket:ball){
        put64(f,bucket.size());
        for(auto& x:bucket)put64(f,x.word);
    }
    f.flush();check(bool(f),"flush");
}
vector<L> packed[N];
void loadBall(const char* path){
    ifstream f(path,ios::binary);check(bool(f),"open snapshot");
    check(get64(f)==magic&&get64(f)==N,"snapshot header");
    uint64_t total=0;
    for(U e=0;e<N;e++){
        uint64_t n=get64(f);total+=n;check(total<=21531553,"snapshot size");
        packed[e].resize(n);
        // pathsFor only needs to know whether this bucket is empty.
        if(n)ball[e].push_back(Lift{});
        for(auto& word:packed[e]){
            word=get64(f);
            unsigned d=word>>60;
            check(d<=8 && ((word & ((L(1)<<60)-1)) >> (4*d)) < 12,"word");
        }
    }
    check(total==21531553&&f.peek()==EOF,"snapshot total");
}
int main(int argc,char** argv)try{
    check(argc==6,"model control prefix mode snapshot");
    auto* old=cout.rdbuf(cerr.rdbuf());
    threads=2;init(argv[1],argv[2],1);
    string mode=argv[4];
    if(mode=="make"||mode=="fresh"){
        build();
        if(mode=="make"){
            saveBall(argv[5]);
            for(auto& bucket:ball){vector<Lift> empty;bucket.swap(empty);}
            loadBall(argv[5]);
        }else check(false,"fresh unavailable");
    }else if(mode=="load")loadBall(argv[5]);
    else check(false,"mode");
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
                for(L word:packed[t.e]){
                    buffer[used++]=mapping.encode(word);
                    if(used==buffer.size())flush();
                }
            });
            flush();
            check(rs.flush().good(),"output");n++;
        }
        check(n>0&&in.eof(),"request");cout<<"DONE "<<n<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
