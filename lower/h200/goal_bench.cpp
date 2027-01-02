// Built against the disposable patched engine by sparse_bench.py.
// Compare every frame, changed bytes, all first-three-edge combinations,
// then use a deterministic random walk for isolated CPU timings.
#define main engine_main_for_test
#include <engine.cu>
#undef main
#include <chrono>
#include <random>

int main(int argc, char** argv) {
    check(argc==2,"model argument");
    Model model{};
    std::ifstream file(argv[1],std::ios::binary);
    check(bool(file.read(reinterpret_cast<char*>(&model),sizeof(Model))),"model read");
    const auto index=indexGoals(model);
    size_t tested=0;
    auto compare=[&](const Row& row) {
        check(goal(model,row)==directGoal(model,index,row),"goal mismatch");
        ++tested;
    };
    for (const Row& frame:model.frame) {
        compare(frame);
        for (U i=0; i<36; ++i) {
            for (U x=0; x<256; ++x) {
                Row row=frame;
                row.a[i]=B(x);
                compare(row);
            }
        }
        for (U i=0; i<12; ++i) for (U j=0; j<12; ++j) for (U k=0; k<12; ++k) {
            Row row=frame;
            row.a[0]=B(i);
            row.a[1]=B(j);
            row.a[2]=B(k);
            compare(row);
        }
    }
    std::mt19937 gen(417);
    std::vector<Row> sample(1u<<18);
    Node state{model.frame[0],{}};
    for (Row& row:sample) {
        state=child(model,state,0,gen()&15);
        row=state.s;
        compare(row);
    }
    constexpr U repeats=32;
    std::cout<<"Compared "<<tested<<" rows, "<<sample.size()*repeats<<" CPU goal calls per run\n";
    auto measure=[&](auto lookup) {
        using Clock=std::chrono::steady_clock;
        auto t=Clock::now();
        unsigned sum=0;
        for (U k=0; k<repeats; ++k)
            for (const Row& row:sample) sum+=1+lookup(row);
        double ms=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
        std::cout<<" "<<ms<<" ms";
        return sum;
    };
    auto reference=[&](const Row& row){ return goal(model,row); };
    auto direct=[&](const Row& row){ return directGoal(model,index,row); };
    for (U trial=0; trial<4; ++trial) {
        const bool swap=trial&1;
        std::cout<<(swap ? "direct / original" : "original / direct");
        auto first=swap ? measure(direct) : measure(reference);
        auto second=swap ? measure(reference) : measure(direct);
        check(first==second,"checksum mismatch");
        std::cout<<" sum "<<first<<std::endl;
    }
}
