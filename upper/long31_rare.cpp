// Sparse follow-up. Keep the reference table resident while mixing
// shapes so every worker can continue through the last few positions.
#define LABEL_REPAIR_LIBRARY
#include "label_repair.cpp"

namespace {
void proposals(Probe &a, const char *path) {
    // These scores have no trusted witnesses. For every selected hit
    // recover an actual word separately with repair_bridge and replay it.
    In f(path);
    check(f.word() == 0x31545250 && f.word() == N && f.word() == 96);
    a.anchors.clear();
    U previous = 0;
    while (f.f.peek() != EOF) {
        U k = f.word(), n = f.word();
        check(k < N && previous <= k && n && n <= 96);
        while (previous <= k)
            a.offset[previous++] = a.anchors.size();
        for (U i = 0; i < n; ++i) {
            U score = f.word();
            check((score & 0xfffff) < H && (score >> 20) >= 10 && (score >> 20) <= 16);
            check(!i || score > a.anchors.back());
            a.anchors.push_back(score);
        }
    }
    f.end();
    while (previous <= N)
        a.offset[previous++] = a.anchors.size();
}
std::pair<U,U> candidate(const Probe &a, State x, U d, W plan) {
    for (U j = 0; j < d; ++j)
        x = a.step(x, plan >> (4*j) & 15, plan >> 48);
    check(x.q == (plan >> 48));
    U p = PAT + 58*x.q, v = a.t[RANK+x.b];
    for (U j = 1; j <= (a.t[p] & 255); ++j) {
        U tag = a.t[p+j], g = tag >> 8, e = tag & 255;
        U c = a.sym[24*x.c+g], key = M*(a.t[p] >> 8) + a.t[SYM+M*g+v];
        for (U i = a.offset[key]; i < a.offset[key+1]; ++i) {
            U score = a.anchors[i], h = score & 0xfffff;
            if (d + (score >> 20) + a.dist[81*a.rel[(h%C)*C+c] + a.sub[e][h/C]] <= 22)
                return {key, score};
        }
    }
    throw std::runtime_error("missing candidate");
}
}

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) {
        std::cerr << "long31_rare words.bin first last [orbit10.partial|--one] < rows.txt > traces.txt\n";
        return 2;
    }
    U lo = std::stoul(argv[2]), hi = std::stoul(argv[3]);
    check(lo <= hi && hi <= 12);
    Probe a(argv[1], true);
    bool one = argc == 5 && std::string(argv[4]) == "--one";
    if (argc == 5 && !one)
        proposals(a, argv[4]);
    extra::loadLong(a.t);
    std::vector<State> rows;
    State x{};
    while (std::cin >> x.q) {
        check(bool(std::cin >> x.c >> x.b) && x.q < Q && x.c < C && x.b < (1u<<24));
        U v = a.t[RANK+x.b];
        check(v < M && a.bMap[v] == x.b);
        rows.push_back(x);
    }
    check(std::cin.eof() && !rows.empty());
    if (one) {
        check(rows.size() == 1 && lo == hi);
        U p = PAT + 58*rows[0].q;
        // Reproducible even with fewer workers than permitted setups.
#pragma omp parallel for schedule(dynamic, 1)
        for (U m = 0; m < 16; ++m) {
            if (!(a.t[p+41] >> m & 1))
                continue;
            U q = a.t[p+42+m] & 65535;
            check(q < Q);
            State y = a.step(rows[0],m,q);
            W calls = 0;
            W word = findPath<true>(a,y,m,lo,0,21-lo,0,calls);
#pragma omp critical
            std::cout << m << ' ' << y.q << ' ' << y.c << ' ' << y.b << ' ' << lo << ' '
                      << word << ' ' << calls << std::endl;
        }
        return 0;
    }
    std::vector<W> plans(rows.size(), absent);
    std::vector<U> depth(rows.size());
    for (U d = lo; d <= hi; ++d) {
        auto t = std::chrono::steady_clock::now();
        W calls = 0, left = 0;
#pragma omp parallel for schedule(dynamic, 1) reduction(+ : calls, left)
        for (size_t i = 0; i < rows.size(); ++i) {
            if (plans[i] != absent)
                continue;
            W ans = findPath<true>(a, rows[i], 16, d, 0, 22-d, 0, calls);
            if (ans == absent) {
                ++left;
            } else {
                check((ans >> 48) < Q && ((ans & ((W(1)<<48)-1)) >> (4*d)) == 0);
                plans[i] = ans;
                depth[i] = d;
            }
        }
        std::cerr << "depth " << d << " left " << left << " probes " << calls << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()
                  << std::endl;
        if (!left) break;
    }
    for (size_t i = 0; i < rows.size(); ++i) {
        std::cout << rows[i].q << ' ' << rows[i].c << ' ' << rows[i].b << ' '
                  << depth[i] << ' ' << plans[i];
        if (argc == 5 && plans[i] != absent) {
            auto [key, score] = candidate(a, rows[i], depth[i], plans[i]);
            std::cout << ' ' << key << ' ' << score;
        }
        std::cout << '\n';
    }
    check(bool(std::cout.flush()));
}
