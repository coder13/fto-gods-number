// Draw a reproducible sample without replacement from each of the 225
// normalized long miss sets. Write one ordered BRF1 file per shape.
// Sampling is diagnostic. No part of the universal count uses these rows.
#define LONG31_LIBRARY
#include "normalize_long.cpp"

namespace {
constexpr std::array<U, 15> shapes{9,12,13,14,15,16,17,18,20,21,22,23,24,25,26};
constexpr std::array<U, 15> labels{11,12,13,14,15,16,17,18,20,21,22,23,24,25,26};

U draw(std::mt19937 &rng, U n) {
    check(n);
    W limit = (W(1) << 32) / n * n;
    U r;
    do r = rng(); while (r >= limit);
    return r % n;
}

void sample(const Probe &a, const std::vector<Counts> &counts, U s, U n, const std::string &path) {
    Group g(a, s);
    std::vector<U> active;
    for (U v = 0; v < M; ++v)
        if (counts[s*M+v].n)
            active.push_back(v);
    std::array<std::vector<U>, 27> offsets;
    for (U e = 0; e < 81; ++e)
        offsets.at(a.t[TABLE + 82*s + 1 + e]).push_back(e);
    std::array<std::set<W>, 15> chosen;
    std::array<W, 15> attempts{};
#pragma omp parallel for schedule(dynamic)
    for (U i = 0; i < labels.size(); ++i) {
        const auto &group = offsets[labels[i]];
        std::mt19937 rng(31000000 + 100*s + labels[i]);
        W calls = 0;
        // Every (offset, active key, corner) in this stratum has the
        // same proposal probability. Complete keys have no possible miss.
        while (chosen[i].size() < n) {
            check(++attempts[i] <= W(n)*1000);
            U e = group[draw(rng, group.size())];
            U v = active[draw(rng, active.size())];
            U c = draw(rng, C);
            if (!a.hit({g.pattern[e], c, a.bMap[v]}, 22, calls))
                chosen[i].insert((W(e)*M+v)*C+c);
        }
        check(calls == attempts[i]);
    }
    FILE *f = std::fopen((path + "/s" + std::to_string(s) + ".brf").c_str(), "wbx");
    check(f);
    U head[] = {0x31465242, s, 0, M, 22, n*U(labels.size())};
    check(std::fwrite(head, sizeof(U), 6, f) == 6);
    U total = 0;
    for (U e = 0; e < 81; ++e) {
        U j = a.t[TABLE + 82*s + 1 + e];
        auto it = std::find(labels.begin(), labels.end(), j);
        check(it != labels.end());
        const auto &rows = chosen[it-labels.begin()];
        std::vector<Pair> v;
        for (auto i = rows.lower_bound(W(e)*M*C); i != rows.end() && *i < W(e+1)*M*C; ++i)
            v.push_back({a.bMap[*i / C % M], U(*i % C)});
        U header[] = {g.pattern[e], U(v.size())};
        check(std::fwrite(header, sizeof(U), 2, f) == 2);
        if (!v.empty())
            check(std::fwrite(v.data(), sizeof(Pair), v.size(), f) == v.size());
        total += v.size();
    }
    check(!std::fclose(f) && total == head[5]);
    std::cout << "shape " << s << " active " << active.size() << " sample " << total
              << " attempts";
    for (U i = 0; i < labels.size(); ++i)
        std::cout << " " << labels[i] << "=" << attempts[i];
    std::cout << std::endl;
}
} // namespace

int main(int argc, char **argv) {
    if (argc != 5) {
        std::cerr << "long31_sample words.bin counts22.bin rowsPerLabelShape outputDir\n";
        return 2;
    }
    U n = std::stoul(argv[3]);
    check(n && n <= 65536);
    Probe a(argv[1], false);
    std::vector<Counts> counts(N);
    In f(argv[2]);
    f.read(counts.data(), N);
    f.end();
    for (U s : shapes)
        sample(a, counts, s, n, argv[4]);
}
