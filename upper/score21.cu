// Score the same ORW1 words at 21 turns. Recheck the 22-turn counts
// concurrently, including the keys which have only one length-11 word.
#define main rescore_main
#include "rescore.cu"
#undef main

__global__ void layerFive(uint4 *out, const uint8_t *dist) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= H)
        return;
    U a = i / C, c = i % C;
    uint4 mask{};
    for (U e = 0; e < E; ++e) {
        U diff = 0;
        for (U p = 1; p < E; p *= 3)
            diff += ((e / p % 3 + 3 - a / p % 3) % 3) * p;
        if (dist[E * c + diff] > 5)
            mark(mask, e);
    }
    out[i] = mask;
}

int main(int argc, char **argv) {
    CHECK(argc == 6);
    Rescorer res(argv[1], argv[2]);
    auto masks = allocate<uint4>(7 * H);
    GPU(cudaMemcpy(masks + H, res.masks, 6ull * H * sizeof(uint4), cudaMemcpyDeviceToDevice));
    FILE *rel = fopen(argv[1], "rb");
    CHECK(rel && !fseek(rel, -long(H), SEEK_END));
    std::vector<uint8_t> dist(H);
    CHECK(fread(dist.data(), 1, H, rel) == H && !fclose(rel));
    auto table = allocate<uint8_t>(H);
    GPU(cudaMemcpy(table, dist.data(), H, cudaMemcpyHostToDevice));
    layerFive<<<(H + 255) / 256, 256>>>(masks, table);
    GPU(cudaGetLastError());
    Input counts(argv[3]), words(argv[4]);
    U hdr[4];
    words.read(hdr, 4);
    CHECK(hdr[0] == 0x3157524f && hdr[1] == N && hdr[2] == Slots && hdr[3] == 16);
    std::vector<uint4> output(N);
    auto flush = [&]() {
        U n = res.rows.size();
        if (!n)
            return;
        GPU(cudaMemcpy(res.deviceRows, res.rows.data(), n * sizeof(Row), cudaMemcpyHostToDevice));
        GPU(cudaMemcpy(res.deviceWitnesses, res.witnesses.data(),
                       res.witnesses.size() * sizeof(Witness), cudaMemcpyHostToDevice));
        // Earlier field ('missing22') now means 21. Later field means 22.
        rescore<<<n, Threads>>>(res.deviceRows, res.deviceWitnesses, res.relative, masks,
                                res.labels, res.deviceScores);
        GPU(cudaGetLastError());
        GPU(cudaMemcpy(res.scores.data(), res.deviceScores, n * sizeof(Score),
                       cudaMemcpyDeviceToHost));
        for (U i = 0; i < n; ++i) {
            auto &v = output[res.rows[i].key];
            auto r = res.scores[i];
            CHECK(v.x == r.missing23 && v.y == r.select23 && v.z == r.extend23);
            CHECK(r.missing22 >= v.x && r.missing22 <= H && r.select22 >= v.y && r.extend22 >= v.z);
            if (v.w == 11)
                CHECK(r.missing22 == 32);
            v = make_uint4(r.missing22, r.select22, r.extend22, v.w);
        }
        res.rows.clear();
        res.witnesses.clear();
    };
    W hit = 0, entries = 0;
    for (U i = 0; i < N; ++i) {
        auto &v = output[i];
        counts.read(&v, 1);
        U n;
        words.read(&n, 1);
        CHECK(n <= Slots && (n == 0) == (v.w == 17) && (n == 0) == (v.x == H));
        if (!n)
            continue;
        if (v.w < 11)
            CHECK(!v.x && !v.y && !v.z && n == 1);
        if (v.w >= 11)
            res.rows.push_back({i, U(res.witnesses.size()), n});
        U prev = 0;
        for (U j = 0; j < n; ++j) {
            U triple[3];
            words.read(triple, 3);
            U s = triple[0], d = s >> 20, x = s & Low;
            CHECK(x < H && d <= 16 && (j ? prev < s : d == v.w));
            if (d >= 11)
                res.witnesses.push_back({(x % C) * C, (16 - d) * H + (x / C) * C});
            prev = s;
        }
        hit += v.x == 0;
        entries += n;
        if (res.rows.size() == Batch)
            flush();
    }
    flush();
    counts.end();
    words.end();
    CHECK(hit == 8298487 && entries == 160324319);
    printf("matched at 22 keys %u complete %llu witnesses %llu\n", N, hit, entries);
    W complete = 0, missing = 0;
    for (U k = 0; k < 27; k++) {
        W a = 0, b = 0;
        for (U j = 0; j < M; j++) {
            auto v = output[k * M + j];
            a += v.x == 0;
            b += v.x;
        }
        printf("shape %u complete %llu missing %llu weight %u\n", k, a, b, res.rings[k].weight);
        complete += a;
        missing += b * res.rings[k].weight;
    }
    printf("budget 21 complete %llu of %u weighted missing %llu of 158645329920000\n", complete, N,
           missing);
    FILE *f = fopen(argv[5], "wbx");
    CHECK(f && fwrite(output.data(), sizeof(uint4), N, f) == N && !fclose(f));
    return 0;
}
