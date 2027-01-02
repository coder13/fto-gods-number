// One suffix table. Each lane has its own centre pattern and edge row.
// A 23-turn path occupies 92 of the 96 path bits. Keep the top four as a tag.
#include <chrono>
#ifndef __CUDACC__
#include <atomic>
#include <future>
#include <memory>
#include <sstream>
// Only the immutable filter and index pointers are shared. A CPU worker
// needs private scratch at forward levels and private receipt counters.
struct Local {
    Search s{};
    std::vector<Node> buf[MAX_D+1],hits;
    std::ostringstream out;
    explicit Local(const Search& source) {
        s.model=source.model;
        s.tables=source.tables;
        s.depth=source.depth;s.split=source.split;s.radius=source.radius;
        s.batch=source.batch;s.shards=1;
        for(U d=s.split;d<=s.depth;d++){
            buf[d].resize(17*s.batch);
            s.buf[d]=buf[d].data();
        }
        hits.resize(16*s.batch);
        s.hits=hits.data();
        s.output=&out;
    }
};
#endif
using Clock = std::chrono::steady_clock;
static double elapsed(Clock::time_point t) {
    return std::chrono::duration<double>(Clock::now()-t).count();
}
static void readExact(const char *path,void *dst,size_t size){
    std::ifstream f(path,std::ios::binary);
    check(f.read(static_cast<char*>(dst),size) && f.peek()==EOF,"input size");
}
struct Slice {
    std::vector<Node> prefixes;
    std::vector<Node> shortHits[6];
};
int main(int argc,char** argv) try {
    check(argc==10,"model roots lanes depth radius split shards batch fast");
    Search s{};
    readExact(argv[1],&s.model,sizeof(Model));
    U lanes=arg(argv[3],16);
    s.depth=arg(argv[4],23);
    s.radius=arg(argv[5],std::min(MAX_R,s.depth));
    s.split=arg(argv[6],std::min(6u,s.depth));
    U shards=arg(argv[7],10000000);
    s.batch=arg(argv[8],1<<20);
    bool fast=arg(argv[9],1);
    check(lanes && s.split && shards && s.batch && (fast || s.radius<=6),"settings");
    check(!s.radius || s.depth>s.radius+s.split,"gate must follow split");
    s.shards=1;
    std::vector<Row> roots(lanes);
    readExact(argv[2],roots.data(),lanes*sizeof(Row));
    std::vector<Slice> slices(lanes);
    for(U i=0;i<lanes;i++){
        Node root{};
        root.s=roots[i];
        unsigned freq[20]{};
        for(U j=0;j<36;j++){
            B v=root.s.a[j];
            check(j<12 ? v<12 : v>=12 && v<20,"bad label");
            ++freq[v];
        }
        for(U j=0;j<20;j++)check(freq[j]==(j<12?1:3),"bad multiplicity");
        root.path[11]=B(i<<4);
        s.partition(root,0);
        slices[i].prefixes.swap(s.prefixes);
        for(U d=0;d<s.split;d++)slices[i].shortHits[d].swap(s.shortHits[d]);
        check(slices[i].prefixes.size()==slices[0].prefixes.size(),"prefix count");
    }
    U size=U(slices[0].prefixes.size());
    check(size>=shards && size<=~0u/lanes,"prefix size");
    auto t=Clock::now();
#ifdef __CUDACC__
    cudaDeviceProp prop{};
    GPU(cudaGetDeviceProperties(&prop,0));
    std::cerr<<"device "<<prop.name<<'\n';
#endif
    s.setup(fast);
    s.buildFilters();
#ifdef __CUDACC__
    size_t freeBytes=0,total=0;
    GPU(cudaMemGetInfo(&freeBytes,&total));
    std::cerr<<"device_bytes "<<total-freeBytes<<" "<<total<<'\n';
#endif
    std::cerr<<"setup "<<elapsed(t)<<std::endl;
#ifndef __CUDACC__
    auto env=std::getenv("FTO_WAVE_THREADS");
    U workers=env?arg(env,16):1;
    check(workers && workers<=lanes,"worker count");
    std::vector<std::unique_ptr<Local>> team;
    if(workers>1){
        check(L(workers)*s.batch*(17*(s.depth-s.split+1)+16)*sizeof(Node)<=2ULL<<30,
              "CPU team scratch exceeds 2 GiB");
        for(U i=0;i<workers;i++)team.emplace_back(new Local(s));
    }
    std::cerr<<"threads "<<workers<<std::endl;
#endif
    std::cout<<"wave-v1 "<<lanes<<" "<<size<<std::endl;
    U width;
    while(std::cin>>width){
        U begin,end;
        check(bool(std::cin>>begin>>end) && width && width<=lanes && begin<end && end<=shards,"request");
        std::cout<<"scan "<<width<<" "<<begin<<" "<<end<<std::endl;
        t=Clock::now();
        s.calls=0;
        for(U shard=begin;shard<end;shard++){
            U a=U(L(size)*shard/shards),b=U(L(size)*(shard+1)/shards);
            auto runGroup=[&](Search& worker,U first){
                U lastLane=std::min(lanes,first+width);
                *worker.output<<"group "<<shard<<" "<<first<<" "<<lastLane<<'\n';
                worker.prefixes.clear();
                for(U d=0;d<worker.split;d++)worker.shortHits[d].clear();
                for(U i=first;i<lastLane;i++){
                    const auto& v=slices[i];
                    worker.prefixes.insert(worker.prefixes.end(),v.prefixes.begin()+a,v.prefixes.begin()+b);
                    if(!shard)for(U d=0;d<worker.split;d++)
                        worker.shortHits[d].insert(worker.shortHits[d].end(),v.shortHits[d].begin(),v.shortHits[d].end());
                }
                check(worker.prefixes.size()==(b-a)*(lastLane-first),"incomplete slice");
                worker.run(0);
            };
#ifndef __CUDACC__
            if(workers>1 && width<lanes){
                std::atomic<U> next{0};
                U groups=(lanes+width-1)/width;
                std::vector<std::string> output(groups);
                std::vector<std::future<L>> futures;
                for(U j=0;j<std::min(groups,workers);j++){
                    futures.emplace_back(std::async(std::launch::async,[&,j]()->L{
                        Local& local=*team[j];
                        local.s.calls=0;
                        for(U g=next++;g<groups;g=next++){
                            local.out.str("");local.out.clear();
                            runGroup(local.s,g*width);
                            output[g]=local.out.str();
                        }
                        return local.s.calls;
                    }));
                }
                for(auto& task:futures)s.calls+=task.get();
                for(auto& text:output)std::cout<<text;
                continue;
            }
#endif
            for(U first=0;first<lanes;first+=width)runGroup(s,first);
        }
        std::cout<<"finish "<<width<<" "<<s.calls<<" "<<elapsed(t)<<std::endl;
    }
    check(std::cin.eof() && bool(std::cout),"stream error");
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
