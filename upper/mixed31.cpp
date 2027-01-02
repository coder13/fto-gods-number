// Independent host baseline for mixed31.cu. One byte per (base, corner),
// bits 0..3 = A9, B9, A10, B10 successes. A zero must be investigated.
#define BACKFILL_LIBRARY
#include "backfill.cpp"
#include "finish31_pack.hpp"
#include <chrono>
#include <cstring>
#include <filesystem>
#include <numeric>
#include <string>
#ifdef __CUDACC__
#define MIX_HD __host__ __device__
#else
#define MIX_HD
#endif
namespace {
using Time = std::chrono::steady_clock;
struct Route31 {
    uint16_t q, rot;
    U xb;
    W word;
};
struct Base31 {
    uint8_t facelets[72];
    Route31 route[4];
};
static_assert(sizeof(Route31) == 16 && sizeof(Base31) == 136);
constexpr U fixedC = 960;
struct Moves31 {
    uint16_t swap[fixedC], step[fixedC][16], spatial[C];
    uint8_t inv[C][12];
    MIX_HD State point(const Route31 &r, U j, U i) const {
        U c = (j & 1) ? swap[i] : i;
        for (U k = 0; k < 9 + j / 2; k++)
            c = step[c][(r.word >> (4 * k)) & 15];
        return landing(r,c);
    }
    MIX_HD State landing(const Route31 &r, U i) const {
        U c = spatial[r.rot * fixedC + i];
        U b = 0;
        for (U k = 0; k < 12; k++)
            b |= ((r.xb >> (2 * inv[c][k])) & 3) << (2 * k);
        return {r.q, c, b};
    }
};
struct Input31 {
    Moves31 moves;
    std::vector<Base31> base;
    Input31(const char *path, const Probe &a) {
        In f(path);
        check(f.word() == 0x0131334d);
        U n = f.word();
        check(n > 0);
        check(std::filesystem::file_size(path) == 8 + sizeof(moves) + W(n) * sizeof(Base31));
        base.resize(n);
        f.read(&moves, 1);
        f.read(base.data(), n);
        f.end();
        for (auto x : moves.swap)
            check(x < fixedC);
        for (auto &r : moves.step)
            for (auto x : r)
                check(x < fixedC);
        for (auto x : moves.spatial)
            check(x < C);
        for (auto &r : moves.inv) {
            U seen = 0;
            for (U x : r) {
                check(x < 12);
                seen |= 1u << x;
            }
            check(seen == 4095);
        }
        for (auto &row : base) {
            for (auto x : row.facelets)
                check(x < 8);
            U present = 0;
            for (U j = 0; j < 4; ++j) {
                auto r = row.route[j];
                if (r.q == 65535) {
                    check(r.rot == 65535 && r.xb == ~U(0) && r.word == ~W(0));
                    continue;
                }
                ++present;
                check(r.q < Q && r.rot < 12 && r.xb < (1u << 24) && !(r.word >> (4 * (9 + j / 2))));
                U v = a.t[RANK + r.xb];
                check(v < M && a.bMap[v] == r.xb);
                U s = a.t[PAT + 58 * r.q] >> 8;
                check(s < 27 && (j < 2 || s <= 8 || s == 10 || s == 11 || s == 19));
            }
            check(present);
        }
    }
};
std::vector<uint8_t> baseline(const Probe &a, const Input31 &in) {
    std::vector<uint8_t> out(in.base.size() * fixedC);
#pragma omp parallel for schedule(dynamic, 2)
    for (size_t b = 0; b < in.base.size(); b++) {
        W calls = 0;
        for (U i = 0; i < fixedC; i++) {
            U h = 0;
            for (U j = 0; j < 4; ++j) {
                auto r = in.base[b].route[j];
                if (r.q == 65535)
                    continue;
                State x = in.moves.point(r, j, i);
                if (a.hit(x, 22 - j / 2, calls))
                    h |= 1u << j;
            }
            out[b * fixedC + i] = h;
        }
    }
    return out;
}
// The certificate checker replays exactly the lowest successful bit.
// Re-evaluate this short circuit from the raw scores, measuring how many
// reads of each family a production pass would actually need.
void firstSuccess(const Probe &a, const Input31 &in, const std::vector<uint8_t> &all) {
    auto start = Time::now();
    W n9 = 0, n10 = 0, tried = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : n9, n10, tried)
    for (size_t b = 0; b < in.base.size(); b++) {
        auto &row = in.base[b];
        for (auto r : row.route)
            if (r.q != 65535)
                tried += fixedC;
        for (U i = 0; i < fixedC; ++i) {
            U got = 0;
            for (U j = 0; j < 4; ++j) {
                auto r = row.route[j];
                if (r.q != 65535 &&
                    a.hit(in.moves.point(r, j, i), 22 - j / 2, j < 2 ? n9 : n10)) {
                    got = 1u << j;
                    break;
                }
            }
            U gold = all[b * fixedC + i];
            check(got == (gold & -gold));
        }
    }
    std::cout << "first seconds " << std::chrono::duration<double>(Time::now() - start).count()
              << " all " << tried << " nine " << n9 << " ten " << n10 << " probes " << n9 + n10
              << " mismatches 0" << std::endl;
}
// Enumerate the first entrance in terminal corner order. Only misses
// require moving a corner back through the entrance to its source frame.
// The all-route result is used exclusively as a postcondition.
struct Inverse31 {
    uint16_t swap[fixedC]{}, step[fixedC][16]{};
    explicit Inverse31(const Moves31 &f) {
        for (U i = 0; i < fixedC; ++i) {
            swap[f.swap[i]] = i;
            for (U m = 0; m < 16; ++m)
                step[f.step[i][m]][m] = i;
        }
        for (U i = 0; i < fixedC; ++i) {
            check(swap[f.swap[i]] == i);
            for (U m = 0; m < 16; ++m)
                check(step[f.step[i][m]][m] == i);
        }
    }
    MIX_HD U start(const Route31 &r, U j, U i) const {
        for (U k = 9 + j / 2; k > 0; --k)
            i = step[i][(r.word >> (4 * (k-1))) & 15];
        return (j & 1) ? swap[i] : i;
    }
};
void sparseSuccess(const Probe &a, const Input31 &in, const std::vector<uint8_t> &all) {
    auto start = Time::now();
    const Inverse31 inverse(in.moves);
    W pulls = 0, probes = 0, live = 0, n = 0;
    U peak = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : pulls, probes, live, n) reduction(max : peak)
    for (size_t b = 0; b < in.base.size(); ++b) {
        const auto &row = in.base[b];
        U j = 0;
        while (j < 4 && row.route[j].q == 65535)
            ++j;
        check(j < 4);
        const auto &r = row.route[j];
        std::array<uint8_t, fixedC> first;
        first.fill(1u << j);
        U count = 0;
        for (U z = 0; z < fixedC; ++z) {
            ++n;
            if (a.hit(in.moves.landing(r,z), 22 - j / 2, probes))
                continue;
            ++count;
            U i = inverse.start(r,j,z);
            check(first[i] == (1u << j));
            first[i] = 0;
            for (U k = j+1; k < 4; ++k) {
                const auto &v = row.route[k];
                if (v.q != 65535 && a.hit(in.moves.point(v,k,i), 22 - k / 2, probes)) {
                    first[i] = 1u << k;
                    break;
                }
            }
        }
        pulls += count;
        live += count > 0;
        peak = std::max(peak, count);
        for (U i = 0; i < fixedC; ++i) {
            U gold = all[b * fixedC + i];
            check(first[i] == (gold & -gold));
        }
    }
    std::cout << "sparse seconds " << std::chrono::duration<double>(Time::now() - start).count()
              << " terminal " << n << " pullbacks " << pulls << " bases " << live
              << " peak " << peak << " probes " << probes << " mismatches 0" << std::endl;
}
void report(const Input31 &in, const std::vector<uint8_t> &out, const char *path) {
    check(out.size() == in.base.size() * fixedC);
    W hist[16]{}, empty9 = 0, empty10 = 0, both = 0, bases = 0, peak = 0;
    for (size_t b = 0; b < in.base.size(); b++) {
        W left = 0;
        for (U i = 0; i < fixedC; i++) {
            auto x = out[b * fixedC + i];
            check(x < 16);
            ++hist[x];
            empty9 += !(x & 3);
            empty10 += !(x & 12);
            left += !x;
        }
        both += left;
        bases += left > 0;
        peak = std::max(peak, left);
    }
    std::cout << "hits";
    for (W x : hist)
        std::cout << " " << x;
    std::cout << "\nbases " << in.base.size() << " fixed " << out.size() << " missed9 " << empty9
              << " missed10 " << empty10 << " missedBoth " << both << " unresolvedBases " << bases
              << " peak " << peak << std::endl;
    std::ofstream f(path, std::ios::binary);
    f.exceptions(std::ios::badbit | std::ios::failbit);
    f.write(reinterpret_cast<const char *>(out.data()), out.size());
    f.close();
}
} // namespace
#ifndef __CUDACC__
int main(int argc, char **argv) {
    if (argc != 4) {
        std::cerr << "mixed31 words.bin input.m31 output.bits\n";
        return 2;
    }
    Probe a(argv[1], false);
    Input31 in(argv[2], a);
    auto start = Time::now();
    auto out = baseline(a, in);
    std::cout << "baseline seconds " << std::chrono::duration<double>(Time::now() - start).count()
              << std::endl;
    report(in, out, argv[3]);
    firstSuccess(a, in, out);
    sparseSuccess(a, in, out);
}
#endif
