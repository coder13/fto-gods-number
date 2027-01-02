// Estimate the usefulness of an exact histogram at budgets 19 and 20.
// Sample physical non-corner configurations independently within each
// short shape. For each sample enumerate every corner, using the
// identity normalization only. The sample does not supply a proof.
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include <omp.h>

int main(int argc, char **argv) {
    check(argc == 4);
    U trials = std::stoul(argv[3]);
    check(trials >= 1 && trials <= M);
    Probe a(argv[1], false);
    In f(argv[2]);
    std::vector<uint8_t> pull(C * 12);
    f.read(pull.data(), pull.size());
    f.end();
    for (U c = 0; c < C; ++c) {
        U seen = 0;
        for (U i = 0; i < 12; ++i) {
            U x = pull[c * 12 + i];
            check(x < 12);
            seen |= 1u << x;
        }
        check(seen == 4095);
    }
    std::mt19937 rng(290920);
    std::uniform_int_distribution<U> pick(0, 81*M-1);
    std::cout << "diagnostic seed 290920 trials " << trials << " corners " << C << std::endl;
    for (U shape : {1,2,3,4,5,6,7,8,10,11,19}) {
        std::vector<U> keys(trials);
        for (U &k : keys)
            k = pick(rng);
        std::vector<std::array<U,4>> misses(trials);
#pragma omp parallel for schedule(dynamic)
        for (U j = 0; j < trials; ++j) {
            U e = keys[j] / M, b = a.bMap[keys[j] % M];
            for (U c = 0; c < C; ++c) {
                U code = 0;
                for (U i = 0; i < 12; ++i)
                    code |= ((b >> (2*i)) & 3) << (2*pull[c*12+i]);
                U k = shape*M + a.t[RANK+code];
                check(k < (shape+1)*M && a.bMap[k%M] == code);
                U best = 23;
                for (U i = a.offset[k]; i < a.offset[k+1] && best > 19; ++i) {
                    U s = a.anchors[i], h = s & 0xfffff;
                    U d = (s >> 20) + a.dist[81*a.rel[(h%C)*C+c] + a.sub[e][h/C]];
                    best = std::min(best, d);
                }
                for (U t = 19; t < best; ++t)
                    ++misses[j][t-19];
            }
        }
        U weight = a.t[3+24*16+82*shape];
        for (U i = 0; i < 4; ++i) {
            W total = 0;
            std::vector<U> samples;
            for (auto row : misses) {
                samples.push_back(row[i]);
                total += row[i];
            }
            std::sort(samples.begin(), samples.end());
            std::cout << "shape " << shape << " weight " << weight << " budget " << i+19
                      << " open " << total << " min " << samples.front()
                      << " median " << samples[trials/2] << " max " << samples.back()
                      << " fraction " << double(total) / C / trials << std::endl;
        }
    }
}
