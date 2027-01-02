// All 15,400 separate ordinary palette queries, one suffix table.
#include <chrono>
int main(int argc,char** argv) try {
    check(argc==5,"model roots depth radius");
    Search s{};
    std::ifstream model(argv[1],std::ios::binary),in(argv[2],std::ios::binary);
    check(model.read((char*)&s.model,sizeof(Model)) && model.peek()==EOF,"model");
    s.depth=arg(argv[3],23);
    s.radius=arg(argv[4],6);
    check(s.depth>s.radius+2,"split");
    s.split=2;s.shards=1;s.batch=256;
    using Clock=std::chrono::steady_clock;
    auto start=Clock::now();
    s.setup(true);s.buildFilters();
    std::cout<<"setup "<<std::chrono::duration<double>(Clock::now()-start).count()<<'\n';
    start=Clock::now();
    for(U i=0;i<15400;i++){
        Node root{};
        check(bool(in.read((char*)&root.s,sizeof(Row))),"root");
        s.prefixes.clear();
        for(auto& row:s.shortHits)row.clear();
        s.partition(root,0);
        check(s.prefixes.size()==208,"prefixes");
        std::cout<<"template "<<i<<'\n';
        s.run(0);
    }
    check(in.peek()==EOF,"extra roots");
    std::cout<<"seconds "<<std::chrono::duration<double>(Clock::now()-start).count()<<'\n';
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
