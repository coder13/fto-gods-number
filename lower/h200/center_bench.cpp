// The ordinary CPU shard differential uses the small, map-free path.
// Exercise the singleton centre hash directly, including edge transports.
#define main engine_main_for_test
#include <engine.cu>
#undef main
#include <chrono>
#include <random>

L original(const Sym& a,const Row& x) {
    L h0=0,h1=0,h2=0,h3=0;
    for (U j=0; j<6; ++j) {
        h0=31*h0+image(a,x.a,12+j);
        h1=31*h1+image(a,x.a,18+j);
        h2=31*h2+image(a,x.a,24+j);
        h3=31*h3+image(a,x.a,30+j);
    }
    constexpr L q=887503681ULL;
    return ((h0*q+h1)*q+h2)*q+h3;
}

int main(int argc,char** argv) {
    check(argc==2,"model argument");
    Model model{};
    std::ifstream file(argv[1],std::ios::binary);
    check(bool(file.read(reinterpret_cast<char*>(&model),sizeof(Model))),"model read");
    size_t tested=0;
    auto compare=[&](const Sym& a,const Row& x) {
        L h=0;
        for (U i=12; i<36; ++i) h=31*h+image(a,x.a,i);
        check(h==original(a,x) && h==centerPolynomial(a,x),"polynomial mismatch");
        ++tested;
    };
    for (const auto& a:model.g) {
        for (U i=0; i<36; ++i)
            check(a.pos.a[i]<36 && a.col.a[i]<36,"symmetry labels");
        for (const auto& x:model.frame) compare(a,x);
        for (U c=0; c<36; ++c) {
            Row x{};
            std::fill_n(x.a,36,B(c));
            compare(a,x);
        }
    }
    constexpr U n=1u<<18,repeats=16;
    std::vector<Row> rows(n);
    std::vector<U> transforms(n);
    std::mt19937 gen(555);
    Node state{model.frame[0],{}};
    for (U i=0; i<n; ++i) {
        state=child(model,state,0,gen()&15);
        rows[i]=state.s;
        transforms[i]=gen()%G;
        compare(model.g[transforms[i]],rows[i]);
    }
    std::cout<<"Compared "<<tested<<" polynomial values, "<<n*repeats<<" CPU lookups per run\n";
    auto measure=[&](auto polynomial) {
        using Clock=std::chrono::steady_clock;
        auto t=Clock::now();
        L sum=0;
        for (U k=0; k<repeats; ++k)
            for (U i=0; i<n; ++i) sum+=polynomial(model.g[transforms[i]],rows[i]);
        std::cout<<" "<<std::chrono::duration<double,std::milli>(Clock::now()-t).count()<<" ms";
        return sum;
    };
    for (U k=0; k<4; ++k) {
        const bool swap=k&1;
        std::cout<<(swap ? "narrow / original" : "original / narrow");
        L a=swap ? measure(centerPolynomial<Row>) : measure(original);
        L b=swap ? measure(original) : measure(centerPolynomial<Row>);
        check(a==b,"sum mismatch");
        std::cout<<" sum "<<a<<std::endl;
    }
}
