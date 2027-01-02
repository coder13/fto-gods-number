// CPU recheck of a shape from centre_tail.cu. Recover a physical
// non-corner configuration attaining the maximum and write every one
// of its corner arrangements in BRF1 format for a direct replay.
#define REPAIR_LIBRARY
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include "repair_front.cpp"
#include <omp.h>

int main(int argc, char **argv) {
    check(argc == 7);
    U shape = std::stoul(argv[4]), budget = std::stoul(argv[5]);
    check(shape < 27 && (budget == 21 || budget == 22));
    Probe a(argv[1], false);
    In file(argv[2]), map(argv[3]);
    std::vector<uint8_t> pull(C * 12);
    map.read(pull.data(), pull.size());
    map.end();
    for (U c = 0; c < C; ++c) {
        U seen = 0;
        for (U j = 0; j < 12; ++j) {
            U x = pull[12*c+j];
            check(x < 12);
            seen |= 1u << x;
        }
        check(seen == 4095);
    }
    std::vector<Counts> counts(M);
    file.f.seekg(16ull * shape * M);
    file.read(counts.data(), M);
    Masks masks(a);
    using Array = std::array<uint16_t,81>;
    std::vector<std::vector<Array>> perThread(omp_get_max_threads());
    W total = 0;
#pragma omp parallel reduction(+:total)
    {
        auto &v = perThread[omp_get_thread_num()];
        v.resize(M);
#pragma omp for schedule(dynamic,32)
        for (U j = 0; j < M; ++j) {
            if (!counts[j].n)
                continue;
            U n = 0, b = a.bMap[j];
            for (U c = 0; c < C; ++c) {
                Bits x = masks.missing(a,shape*M+j,c,budget);
                if (!x)
                    continue;
                U value = 0;
                for (U r = 0; r < 12; ++r)
                    value |= ((b >> (2*pull[12*c+r])) & 3) << (2*r);
                U rank = a.t[RANK + value];
                check(rank < M && a.bMap[rank] == value);
                auto &dest = v[rank];
                for (; x; x &= x-1) {
                    U e = W(x) ? __builtin_ctzll(W(x)) : 64 + __builtin_ctzll(W(x >> 64));
                    ++dest[e];
                    ++n;
                }
            }
            check(n == counts[j].n);
            total += n;
        }
    }
    U peak = 0, b = 0, offset = 0;
    std::vector<U> freq(C+1);
    W matched = 0;
    for (U j = 0; j < M; ++j) {
        std::array<U,81> row{};
        for (auto &v : perThread)
            if (!v.empty())
                for (U i = 0; i < 81; ++i)
                    row[i] += v[j][i];
        for (U i = 0; i < 81; ++i) {
            U n = row[i];
            check(n <= C);
            ++freq[n];
            matched += n;
            if (n > peak)
                peak = n, b = a.bMap[j], offset = i;
        }
    }
    check(total == matched && peak > 0);
    std::cout << "multiplicity " << shape;
    for (U j = 0; j <= C; ++j)
        if (freq[j]) std::cout << " " << j << "=" << freq[j];
    std::cout << std::endl;
    std::array<U,81> patterns;
    patterns.fill(Q);
    U unit = 24;
    for (U g = 0; g < 24; ++g) {
        bool ok = true;
        for (U k = 0; k < 16; ++k) ok &= a.t[3+16*g+k] == k;
        if (ok) {
            check(unit == 24);
            unit = g;
        }
    }
    check(unit < 24);
    for (U q = 0; q < Q; ++q) {
        U p = PAT + 58*q;
        if ((a.t[p] >> 8) != shape)
            continue;
        for (U r = 1; r <= (a.t[p]&255); ++r) {
            U z = a.t[p+r];
            if ((z >> 8) == unit) {
                check(patterns.at(z&255) == Q);
                patterns[z&255] = q;
            }
        }
    }
    std::cout << "shape " << shape << " budget " << budget << " misses " << matched
              << " peak " << peak << " ties " << freq[peak] << " edge " << offset
              << " pattern " << patterns[offset] << " physical XB " << b << std::endl;
    auto out = fopen(argv[6],"wbx");
    check(out);
    U header[] = {0x31465242u,shape,0,M,budget,C};
    check(fwrite(header,4,6,out) == 6);
    U open = 0;
    for (U i = 0; i < 81; ++i) {
        U h[] = {patterns[i],i == offset ? C : 0};
        check(h[0] < Q && fwrite(h,4,2,out) == 2);
        if (!h[1]) continue;
        for (U c = 0; c < C; ++c) {
            U code = 0;
            for (U r = 0; r < 12; ++r)
                code |= ((b >> (2*r)) & 3) << (2*pull[12*c+r]);
            U j = a.t[RANK+code];
            check(j < M && a.bMap[j] == code);
            open += (masks.missing(a,shape*M+j,c,budget) >> i) & 1;
            U row[] = {code,c};
            check(fwrite(row,4,2,out) == 2);
        }
    }
    check(open == peak && !fclose(out));
}
