// Verify every full key as well as every partial key against the recovered
// ORW1 trace. The independent Rust replay checks physical moves. This
// pass checks coverage, and equality to the original partial score lists.
#define main partial_rescore_main
#include "rescore.cu"
#undef main

int main(int argc, char **argv) {
    CHECK(argc == 5);
    U endian = 1;
    CHECK(*reinterpret_cast<unsigned char *>(&endian) == 1);
    Rescorer res(argv[1], argv[2]);
    Input counts(argv[3]), partial(std::string(argv[3]) + ".partial"), words(argv[4]);
    U h[4];
    partial.read(h, 3);
    CHECK(h[0] == 0x31545250 && h[1] == N && h[2] == Slots);
    words.read(h, 4);
    CHECK(h[0] == 0x3157524f && h[1] == N && h[2] == Slots);
    U top = h[3];
    CHECK(top >= 12 && top <= 16);
    Rescorer::Histogram hist{};
    W all = 0, shortKeys = 0, fullKeys = 0, partialKeys = 0, absent = 0, shared = 0;
    for (U i = 0; i < N; ++i) {
        uint4 v{};
        counts.read(&v, 1);
        U n;
        words.read(&n, 1);
        const Ring &ring = res.rings[i / M];
        CHECK(n <= Slots && v.x <= H && v.y <= v.x && v.z <= v.x);
        CHECK((n == 0) == (v.w == 17) && (v.x == H) == (n == 0));
        if (!n) {
            CHECK(v.y == ring.selected * C && v.z == ring.extended * C);
            ++absent;
            continue;
        }
        U raw[Slots];
        if (v.x) {
            partial.read(h, 2);
            CHECK(h[0] == i && h[1] == n && v.w >= 12);
            partial.read(raw, n);
            ++partialKeys;
            shared += n;
        } else {
            ++fullKeys;
        }
        if (v.w <= 11) {
            // Certified diameter eleven in the independently audited A shell.
            CHECK(n == 1 && !v.x);
            ++shortKeys;
        } else {
            res.rows.push_back({i, U(res.witnesses.size()), n});
            res.expected.push_back(v);
        }
        U prev = 0;
        for (U j = 0; j < n; ++j) {
            U entry[3];
            words.read(entry, 3);
            U score = entry[0], d = score >> 20, x = score & Low;
            CHECK(d <= top && x < H && (j ? prev < score : d == v.w));
            CHECK(!v.x || score == raw[j]);
            if (d >= 12)
                res.witnesses.push_back({(x % C) * C, (16 - d) * H + (x / C) * C});
            prev = score;
        }
        all += n;
        if (res.rows.size() == Batch)
            res.flush(hist, argv[3]);
    }
    res.flush(hist, argv[3]);
    counts.end();
    words.end();
    partial.end();
    W rescored = 0, solved = 0;
    for (const auto &ring : hist)
        for (const auto &r : ring) {
            rescored += r.keys;
            solved += r.full22;
        }
    CHECK(solved + shortKeys == fullKeys && rescored + shortKeys + absent == N);
    CHECK(fullKeys + partialKeys + absent == N);
    printf("depth %u keys %u words %llu full %llu short %llu partial %llu absent %llu "
           "matched_partial_words %llu rescored %llu\n",
           top, N, all, fullKeys, shortKeys, partialKeys, absent, shared, rescored);
}
