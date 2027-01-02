#include <chrono>
// CPU-only interleaving experiment. One suffix table, 1..16 tagged roots.
// The high nibble of path[11] is unused by searches of depth <= 23.
int main(int argc,char** argv) try {
    check(argc==7,"model roots depth radius templates interleave");
    Search s{};
    auto load=[](const char* file,void* dst,size_t size){
        std::ifstream f(file,std::ios::binary);
        check(f.read(static_cast<char*>(dst),size) && f.peek()==EOF,"input size");
    };
    load(argv[1],&s.model,sizeof(Model));
    std::array<Row,576> roots;
    load(argv[2],roots.data(),sizeof(roots));
    s.depth=arg(argv[3],23);
    s.radius=arg(argv[4],6);
    U n=arg(argv[5],16), mixed=arg(argv[6],5);
    check(n && s.depth>s.radius+2,"dimensions");
    s.split=2;s.shards=1;s.batch=256;
    auto prep=std::chrono::steady_clock::now();
    s.setup(true);
    s.buildFilters();
    std::cerr<<"prepare "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-prep).count()<<'\n';
    U repeat=mixed; // driver runs both modes in the same prepared process
    check(repeat>=1 && repeat<=5,"repeat");
    auto clear=[&](){
        s.prefixes.clear();
        for(auto& v:s.shortHits)v.clear();
    };
    for(U trial=0;trial<repeat;trial++) for(U turn=0;turn<2;turn++){
        U interleaved=turn^(trial&1);
        std::cout<<"mode "<<interleaved<<'\n';
        auto start=std::chrono::steady_clock::now();
        clear();
        for(U k=0;k<n;k++){
            Node root{};
            root.s=roots[k];
            root.path[11]=B(k<<4);
            s.partition(root,0);
            if(!interleaved){s.run(0);clear();}
        }
        if(interleaved)s.run(0);
        std::cerr<<"search "<<interleaved<<' '
                 <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    }
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
