// c++ -O3 -std=c++17 upper/edge_route.cpp -o edge_route
// edge_route cover.bin centre move output.bin
// edge_route turn 0..15 output.bin  (from repository root)
// edge_route gen 0..4 output.bin
// 43 records in application order, each a little-endian uint32 distance
// followed by 2^19 bytes encoding the low endpoints, least significant bit first.
#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string_view>
#include <vector>

#define FTO_EDGE_CODEC_ONLY
#include "check_actions.cpp"
#undef FTO_EDGE_CODEC_ONLY

namespace {
using U = uint32_t;
using Bytes = std::vector<uint8_t>;
using Perm = std::vector<U>;
constexpr U C = 1396, M = 369600, live = M * 8, levels = 22, N = 1u << levels;
constexpr U CL = 1 + C, EM = CL + C * 16, REL = EM + M * 16, POS = REL + M * 24, BIT = POS + M * 24,
            REF = BIT + 24 * 16;
static_assert(N / 2 < live && live <= N);

void check(bool ok, const char *msg) {
    if (!ok)
        throw std::runtime_error(msg);
}

U argument(std::string_view s, U limit,
           const char *error = "expected centre 0..1395 and move 0..15") {
    U value;
    auto result = std::from_chars(s.begin(), s.end(), value);
    check(result.ec == std::errc{} && result.ptr == s.end() && value < limit, error);
    return value;
}

// Compose dest and bit from cover.cu. The centre component is constant
// across the fibre. Slot 8*e+b carries the three free reversal bits b.
Perm transition(const char *path, U c, U m) {
    std::ifstream in(path, std::ios::binary);
    Bytes raw(4 * (REF + M));
    check(bool(in.read(reinterpret_cast<char *>(raw.data()), raw.size())), "cannot read factors");
    auto t = [&](U i) {
        const auto *p = raw.data() + 4 * i;
        return U(p[0]) | U(p[1]) << 8 | U(p[2]) << 16 | U(p[3]) << 24;
    };
    U a = t(CL + 16 * c + m), g = (a >> 16) & 255, h = a >> 24;
    check((a & 65535) < C && g < 24 && h < 24, "invalid centre transition");
    std::cout << "destination centre " << (a & 65535) << ", frames " << g << ' ' << h << '\n';
    Perm perm(N);
    Bytes seen(live);
    constexpr U mask = 0xfffff;
    for (U e = 0; e < M; ++e) {
        U p = t(EM + m * M + e);
        check((p & mask) < M && (p >> 20) < 16 && t(REF + e) < 2, "invalid edge move");
        U l = t(REL + M * g + (p & mask));
        check(l < M, "invalid relabelling");
        U z = t(POS + M * h + l);
        check((z & mask) < M && (z >> 20) < 16, "invalid repositioning");
        U flip = (p >> 20) ^ (t(REF + e) << 3);
        for (U b = 0; b < 8; ++b) {
            U x = b | (((b ^ (b >> 1) ^ (b >> 2)) & 1) << 3);
            U y = t(BIT + 16 * g + (x ^ flip));
            check(y < 16, "invalid bit action");
            U j = 8 * (z & mask) + ((y ^ (z >> 20)) & 7);
            check(!seen[j], "duplicate destination");
            seen[j] = 1;
            perm[8 * e + b] = j;
        }
    }
    std::iota(perm.begin() + live, perm.end(), live);
    return perm;
}

// EdgeNumber.decode restores the fourth bit to make the full row odd.
U restore(U b, U reference) { return b | (((b ^ (b >> 1) ^ (b >> 2) ^ reference) & 1) << 3); }

Perm primitive(bool turn, U k) {
    static_assert(ranks == M);
    auto frame = Frame::identity();
    if (turn) {
        const auto data = literals("lean/Fto/Data.lean");
        check(data.size() == 29, "unexpected move table layout");
        frame.pull = bytes(data[1 + k]);
    } else {
        const auto data = literals("lean/Fto/Generators.lean");
        check(data.size() == 24, "unexpected generator table layout");
        frame.pull = bytes(data[k]);
        frame.rename = bytes(data[6 + k]);
    }
    const auto unshuffle = literals("lean/Fto/UnshuffleData.lean");
    check(unshuffle.size() == 1, "unexpected unshuffle table layout");
    const Masks masks(unshuffle.front());
    const Positions positions(frame.pull);
    const Labels labels(frame.rename);
    Perm perm(N);
    Bytes seen(live);
    for (U e = 0; e < M; ++e) {
        // Pull sites, then rename triples. Only parity survives cyclic offsets.
        Row<4> dst{};
        U flip = 0;
        for (U t = 0; t < 4; ++t) {
            U mask = masks.decoded[e][t];
            dst[labels.to[t]] = positions.image[mask];
            flip |= positions.flip[mask] << t;
        }
        U r = masks.rank(dst[0], dst[1], dst[2]);
        check(r < M, "invalid destination rank");
        for (U b = 0; b < 8; ++b) {
            U y = labels.bits(restore(b, masks.reference[e]) ^ flip);
            check(restore(y & 7, masks.reference[r]) == y, "invalid destination parity");
            U j = 8 * r + (y & 7);
            check(!seen[j], "duplicate destination");
            seen[j] = 1;
            perm[8 * e + b] = j;
        }
    }
    std::iota(perm.begin() + live, perm.end(), live);
    return perm;
}

struct Stage {
    U d = 0;
    Bytes mask = Bytes(N / 8);
    void set(U i) { mask[i / 8] |= 1u << (i % 8); }
};
using Network = std::array<Stage, 2 * levels - 1>;

void route(Perm p, Network &net) {
    Perm inv(N), next(N);
    Bytes side(N);
    for (U k = 0; k < levels - 1; ++k) {
        U d = 1u << k;
        auto &first = net[k], &last = net[net.size() - 1 - k];
        first.d = last.d = d;
        for (U i = 0; i < N; ++i)
            inv[p[i]] = i;
        // Alternate colours around cycles of output pairs and input pairs.
        // After the outer switches, input and output agree on bit k.
        std::fill(side.begin(), side.end(), 2);
        for (U i = 0; i < N; ++i) {
            U j = i;
            while (side[j] == 2) {
                side[j] = 0;
                side[j ^ d] = 1;
                j = inv[p[j ^ d] ^ d];
            }
        }
        for (U i = 0; i < N; ++i) {
            U j = p[i], lane = side[i] * d;
            if (!lane && (j & d))
                first.set(j ^ d);
            if (!lane && (i & d))
                last.set(i ^ d);
            next[(i & ~d) | lane] = (j & ~d) | lane;
        }
        p.swap(next);
    }
    auto &middle = net[levels - 1];
    middle.d = N / 2;
    for (U i = 0; i < N / 2; ++i)
        if (p[i] != i)
            middle.set(i);
}

void verify(const Network &net, const Perm &target) {
    Perm labels(N);
    std::iota(labels.begin(), labels.end(), 0u);
    for (const auto &s : net) {
        check(s.d && s.d < N && !(s.d & (s.d - 1)), "invalid distance");
        for (U i = 0; i < N; ++i)
            if ((s.mask[i / 8] >> (i % 8)) & 1) {
                // Stronger than disjointness: every high endpoint has bit d set.
                check(!(i & s.d), "invalid low endpoint");
                std::swap(labels[i], labels[i + s.d]);
            }
    }
    check(labels == target, "forward simulation failed");
}

void save(const char *path, const Network &net) {
    std::ofstream out;
    out.exceptions(std::ios::failbit | std::ios::badbit);
    out.open(path, std::ios::binary);
    for (const auto &s : net) {
        for (U k = 0; k < 32; k += 8)
            out.put(static_cast<char>((s.d >> k) & 255));
        out.write(reinterpret_cast<const char *>(s.mask.data()), s.mask.size());
    }
    out.close();
}
} // namespace

int main(int argc, char **argv) try {
    bool turn = argc == 4 && std::string_view(argv[1]) == "turn";
    bool gen = argc == 4 && std::string_view(argv[1]) == "gen";
    check(argc == 5 || turn || gen,
          "usage: edge_route (cover.bin centre move | turn 0..15 | gen 0..4) output.bin");
    using Clock = std::chrono::steady_clock;
    auto start = Clock::now();
    auto tick = [&](const char *what) {
        auto now = Clock::now();
        std::cout << what << " " << std::chrono::duration<double>(now - start).count() << " s\n";
        start = now;
    };
    auto p = turn || gen
                 ? primitive(turn, argument(argv[2], turn ? 16 : 5,
                                            turn ? "expected turn 0..15" : "expected gen 0..4"))
                 : transition(argv[1], argument(argv[2], C), argument(argv[3], 16));
    tick("read and check bijection");
    Network net;
    route(p, net);
    tick("route");
    verify(net, p);
    tick("verify all 4194304 labels");
    save(argv[argc - 1], net);
    tick("write");
} catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
}
