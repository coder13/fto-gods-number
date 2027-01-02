// Build the production edge map once. Compare every entry while converting
// it in place, then replay the same walk with the two implementations.
#define main engine_main_for_test
#define FTO_CHECK_PACKED
#include <engine.cu>
#undef main
#include <reference.inc>
#include <chrono>
#include <random>

int main(int argc,char** argv) {
    check(argc==2,"model argument");
    Model model{};
    std::ifstream file(argv[1],std::ios::binary);
    check(bool(file.read(reinterpret_cast<char*>(&model),sizeof(Model))),"model read");
    Index index;
    index.build(model);
    auto map=[&]() {return Map{index.edge.data(),index.orbit.data(),index.stab.data()};};
    auto bytes=[&]() {return index.orbit.size()*sizeof(Orbit)+index.stab.size()*sizeof(uint16_t);};
    auto before=bytes();
    constexpr U n=1u<<19;
    std::vector<Row> rows(n);
    std::vector<L> expected(n);
    Node x{model.frame[0],{}};
    std::mt19937 g(7136);
    for (U i=0; i<n; ++i) {
        x=child(model,x,0,g()%16);
        rows[i]=x.s;
        expected[i]=reference(model,map(),x.s);
    }
    auto measure=[&](auto fn) {
        using Clock=std::chrono::steady_clock;
        const Map current=map();
        for (U run=0; run<4; ++run) {
            auto start=Clock::now();
            L sum=0;
            for (const Row& row:rows) sum+=fn(current,row);
            auto end=Clock::now();
            std::cout<<" "<<std::chrono::duration<double,std::milli>(end-start).count()<<" ms";
            check(sum==std::accumulate(expected.begin(),expected.end(),L(0)),"checksum mismatch");
        }
        std::cout<<std::endl;
    };
    std::cout<<"original";
    measure([&](Map m,const Row& row){return reference(model,m,row);});
    index.pack();
    L direct=0,large=0,tied=0;
    for (U i:index.edge) {
        if ((i>>10)<INDIRECT) ++direct;
        else if (lookupOrbit(map().orbit,i).count==1) ++large;
        else ++tied;
    }
    check(direct && large && tied && direct+large+tied==EDGES,"missing descriptor case");
    std::cout<<"Compared "<<EDGES<<" descriptors, direct "<<direct<<" large "<<large
             <<" tied "<<tied<<", metadata bytes "<<before<<" to "<<bytes()<<std::endl;
    U slow=0,rare=0,high=0;
    for (U i=0; i<n; ++i) {
        check(key(model,map(),rows[i])==expected[i],"packed key mismatch");
        U code=index.edge[rankEdge(rows[i].a)]>>10;
        if (code>=INDIRECT) {
            if (index.orbit[code-INDIRECT].count>1) ++rare;
            else ++high;
        } else if (i>=8192) continue;
        check(key(model,Map{},rows[i])==expected[i],"slow key mismatch");
        ++slow;
    }
    check(rare && high,"missing fallback");
    std::cout<<"Compared "<<n<<" keys, "<<slow<<" exhaustive including "
             <<rare<<" ties and "<<high<<" large singletons"<<std::endl<<"packed";
    measure([&](Map m,const Row& row){return key(model,m,row);});
}
