// Offline differential for the fast-map path, independent of a full GPU
// reverse build. Restrict the first three moved edges to a fixed prefix to
// fit the rank table in 181440 entries. The rank lookup and all symmetry
// tables are shared by both evaluators. Exercise both stabilizer branches.
#define main engine_main_for_test
#include <engine.cu>
#undef main
#include <chrono>
#include <random>

int main(int argc,char** argv) {
    check(argc==2,"model argument");
    Model model{};
    std::ifstream file(argv[1],std::ios::binary);
    check(bool(file.read(reinterpret_cast<char*>(&model),sizeof(Model))),"model read");
    auto goals=indexGoals(model);
    std::mt19937 rng(6527);
    constexpr U ranks=181440, n=1u<<17;
    std::vector<U> edges(ranks);
    std::vector<Orbit> orbits;
    std::vector<uint16_t> stabilizers;
    for (U i=0; i<512; ++i) {
        U count=i%8 ? 1 : 2+i%5;
        orbits.push_back({U(stabilizers.size()),count,U(rng()%EDGES)});
        for (U k=0; k<count; ++k) stabilizers.push_back(uint16_t(rng()%G));
    }
    for (U& edge:edges) edge=(rng()%512)*1024+rng()%G;
#ifdef FTO_PACKED_EDGE
    // These synthetic table indices all use the exception path. The
    // separate full-index test also exercises direct codes.
    for (U& edge:edges) edge+=INDIRECT<<10;
#endif
    Map map{edges.data(),orbits.data(),stabilizers.data()};
    std::vector<Node> parents(n);
    std::vector<U> moves(n);
    Node walk{model.frame[0],{}};
    U singleton=0;
    for (U i=0; i<n; ++i) {
        const U m=i%16;
        walk=child(model,walk,0,rng()%16);
        Node x=walk;
        std::iota(x.s.a,x.s.a+12,0);
        std::shuffle(x.s.a+3,x.s.a+12,rng);
        auto p=child(model,x,0,m^8);
        p.path[0]=0;
        parents[i]=p;
        moves[i]=m;
        MovedRow v{{p.s.a,model.move[m].a}};
        Node full=child(model,p,0,m);
        const U rank=rankEdge(full.s.a);
        check(rank<ranks && rank==rankEdge(v.a),"rank mismatch");
#ifdef FTO_PACKED_EDGE
        singleton+=lookupOrbit(map.orbit,edges[rank]).count==1;
#else
        singleton+=orbits[edges[rank]>>10].count==1;
#endif
        check(key(model,map,full.s)==key(model,map,v),"fast key mismatch");
        check(directGoal(model,goals,v)==goal(model,full.s),"frame mismatch");
        if (i<1024) check(key(model,Map{},full.s)==key(model,Map{},v),"slow key mismatch");
    }
    check(singleton && singleton<n,"missing stabilizer case");

    // Even a deliberately empty filter may not suppress the goal itself.
    Tables tables{};
    tables.t=&model;
    tables.goals=goals;
    U words[8]{};
    for (U probes:{4u,8u,16u}) for (auto& frame:model.frame) for (U m=0; m<16; ++m) {
        Node parent=child(model,Node{frame,{}},0,m^8);
        parent.path[0]=0;
        Node hit{},next{};
        for (U pass:{0u,1u,2u}) {
            std::fill_n(words,8,pass==1 ? ~0u : 0u);
            tables.f[1]={words,1,probes};
            Counters count{};
            expand(tables,parent,m,0,pass==2 ? 1 : 2,1,false,&count,&next,&hit);
            check(count.kept==(pass==1) && count.hits==1,"goal lost");
            Node expected=child(model,parent,0,m);
            check(!std::memcmp(&hit,&expected,sizeof(Node)),"wrong word or body");
            if (count.kept) check(!std::memcmp(&next,&hit,sizeof(Node)),"wrong continuation");
        }
        Counters count{};
        expand(tables,parent,m,0,1,1,true,&count,&next,&hit);
        check(!count.kept && !count.hits && bloom(tables.f[1],key(model,Map{},frame),false),
              "terminal reverse insertion");
    }
    std::cout<<"Compared "<<n<<" moved keys, singleton "<<singleton
             <<", tied "<<n-singleton<<"; all goal and reverse cases passed\n";
    auto measure=[&](auto lookup) {
        using Clock=std::chrono::steady_clock;
        auto t=Clock::now();
        L sum=0;
        for (U repeat=0; repeat<8; ++repeat)
            for (U i=0; i<n; ++i) sum+=lookup(parents[i],moves[i]);
        std::cout<<" "<<std::chrono::duration<double,std::milli>(Clock::now()-t).count()<<" ms";
        return sum;
    };
    auto full=[&](const Node& p,U m) {
        return key(model,map,child(model,p,0,m).s);
    };
    auto view=[&](const Node& p,U m) {
        return key(model,map,MovedRow{{p.s.a,model.move[m].a}});
    };
    for (U k=0; k<4; ++k) {
        std::cout<<(k%2 ? "view / materialized" : "materialized / view");
        L a=k%2 ? measure(view) : measure(full);
        L b=k%2 ? measure(full) : measure(view);
        check(a==b,"checksum mismatch");
        std::cout<<" sum "<<a<<std::endl;
    }
}
