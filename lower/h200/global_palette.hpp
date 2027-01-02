// Included instead of the pinned worker's main in the CPU differential test.
#include <chrono>
using Clock = std::chrono::steady_clock;
template<class T> void load(const char* file,T& v){
    std::ifstream f(file,std::ios::binary);
    check(f.read((char*)&v,sizeof v)&&f.peek()==EOF,"load");
}
static double elapsed(Clock::time_point t){
    return std::chrono::duration<double>(Clock::now()-t).count();
}
int main(int argc,char** argv){
    check(argc==6,"depth radius fast count repeat");
    const U depth=arg(argv[1],23),radius=arg(argv[2],6),fast=arg(argv[3],1);
    const U n=arg(argv[4],576),repeat=arg(argv[5],500);
    check(depth>radius+2&&n&&repeat,"benchmark dimensions");
    Search s{};
    load("model",s.model);
    std::array<Row,576> roots;
    load("roots",roots);
    s.depth=depth;s.radius=radius;s.split=2;s.shards=1;s.batch=256;
    auto t=Clock::now();
    s.setup(fast);
    s.buildFilters();
    std::cerr<<"prepare "<<elapsed(t)<<std::endl;
    for(U j=0;j<repeat;j++){
        auto start=Clock::now();
        for(U k=0;k<n;k++){
            Node root{};root.s=roots[k];
            s.prefixes.clear();
            for(auto& v:s.shortHits)v.clear();
            s.partition(root,0);
            check(s.prefixes.size()==208,"prefix count");
            std::cout<<"body "<<k<<'\n';
            s.run(0);
        }
        std::cerr<<"search "<<elapsed(start)<<std::endl;
    }
}
