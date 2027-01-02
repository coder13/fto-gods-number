// Independent BRF1 membership check. Do not use masks, orbit pruning,
// the count database or the frontier generator. Re-evaluate every row
// with the scalar anchor test and recover the pre-detour base histogram.
#define LONG31_LIBRARY
#include "normalize_long.cpp"
#include <memory>

int main(int argc, char **argv) {
    if (argc < 5) {
        std::cerr << "long31_audit words.bin centres.bin input.brf label ... [--stages paths.bin]\n";
        return 2;
    }
    Probe a(argv[1],false);
    std::vector<uint8_t> pull(C*12);
    In frame(argv[2]);
    frame.read(pull.data(),pull.size());
    frame.end();
    for (U c=0; c<C; ++c) {
        U seen = 0;
        for (U i=0; i<12; ++i) {
            U h = pull[12*c+i];
            check(h<12);
            seen |= 1u<<h;
        }
        check(seen==4095);
    }
    In f(argv[3]);
    U head[6];
    f.read(head,6);
    U s=head[1];
    check(head[0]==0x31465242 && s<27 && head[2]==0 && head[3]==M && head[4]==22);
    Group g(a,s);
    bool stages = argc>=7 && std::string(argv[argc-2])=="--stages";
    std::unique_ptr<In> plans;
    std::array<std::vector<U>,8> after;
    if (stages) {
        plans = std::make_unique<In>(argv[argc-1]);
        argc -= 2;
        for (auto &hist: after) hist.resize(C+1);
    }
    std::set<U> want;
    for (int i=4; i<argc; ++i)
        check(want.insert(std::stoul(argv[i])).second);
    std::array<std::vector<U>,27> bins;
    std::vector<Pair> rows;
    W size = 0;
    for (U e=0; e<81; ++e) {
        U q=f.word(), n=f.word(), j=a.t[TABLE+82*s+1+e];
        check(q==g.pattern[e] && j<27 && size+n<=head[5]);
        size += n;
        if (!want.count(j)) {
            check(n==0);
            continue;
        }
        bins[j].resize(C+1);
        rows.resize(n);
        f.read(rows.data(),n);
        std::vector<U> count(M);
        std::vector<W> codes;
        std::vector<std::array<U,8>> layers;
        if (stages) {
            codes.resize(n);
            plans->read(codes.data(),n);
            layers.resize(M);
        }
        W tests=0;
#pragma omp parallel for reduction(+ : tests) schedule(dynamic,1024)
        for (size_t i=0; i<n; ++i) {
            auto [b,c] = rows[i];
            check(b < (1u<<24) && c<C);
            U v = a.t[RANK+b];
            check(v<M && a.bMap[v]==b);
            if (i) {
                auto prev = rows[i-1];
                check(prev.b < (1u<<24) && W(a.t[RANK+prev.b])*C+prev.c < W(v)*C+c);
            }
            check(!a.hit({q,c,b},22,tests));
            U raw=0;
            for (U h=0; h<12; ++h)
                raw |= ((b>>(2*pull[12*c+h]))&3) << (2*h);
            U x=a.t[RANK+raw];
            check(x<M && a.bMap[x]==raw);
#pragma omp atomic update
            ++count[x];
            if (stages) {
                U d = codes[i]==~W(0) ? 8 : (codes[i]>>44)&15;
                check(d>=1 && d<=8 && (d!=8 || codes[i]==~W(0)));
#pragma omp atomic update
                ++layers[x][d-1];
            }
        }
        check(tests==n);
        for (U k : count) {
            check(k<=C);
            ++bins[j][k];
        }
        for (const auto &row: layers) {
            U alive=0;
            for (int d=7; d>=0; --d) {
                alive += row[d];
                check(alive<=C);
                ++after[d][alive];
            }
        }
    }
    f.end();
    if (plans) plans->end();
    check(size==head[5]);
    std::cout << "scalar " << s << ' ' << size << std::endl;
    for (U j: want) {
        check(j<27 && !bins[j].empty());
        std::cout << "corners " << s << ' ' << j;
        for (U k=0; k<=C; ++k)
            if (bins[j][k]) std::cout << ' ' << k << '=' << bins[j][k];
        std::cout << std::endl;
    }
    if (stages)
        for (U d=0; d<8; ++d) {
            std::cout << "remaining " << d;
            for (U k=0; k<=C; ++k)
                if (after[d][k]) std::cout << ' ' << k << '=' << after[d][k];
            std::cout << std::endl;
        }
}
