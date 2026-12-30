// One row per solver key. A complete key keeps the shortest initial
// segment used by the mask intersection across every corner row. An
// incomplete key retains its full score list for subsequent point tests.
void saveScores(const U *r, const std::vector<U> &prefix, const std::vector<uint4> &vals,
                const uint8_t *lengths, int top) {
    constexpr U batch = 32768;
    std::vector<U> scores(batch * MULTI);
    std::vector<uint8_t> used(N);
    GPU(cudaMemcpy(used.data(), lengths, N, cudaMemcpyDeviceToHost));
    FILE *f = fopen("targets.tmp", "wb");
    U header[] = {0x3153434f, N, MULTI, U(top), 0};
    OK(f && fwrite(header, 4, 5, f) == 5);
    U nonempty = 0, partial = 0;
    for (U k = 0; k < N; k += batch) {
        U n = std::min(batch, N - k);
        GPU(cudaMemcpy(scores.data(), r + k * MULTI, 4 * n * MULTI, cudaMemcpyDeviceToHost));
        for (U j = 0; j < n; ++j) {
            U i = k + j, len = used[i];
            uint4 v = vals[i];
            OK(len <= MULTI && (len == 0) == (v.w == 17));
            U *row = scores.data() + j * MULTI;
            if (prefix[i] != EMPTY)
                row[0] = prefix[i];
            std::sort(row, row + MULTI);
            if (len) {
                OK((row[0] >> 20) == v.w);
                ++nonempty;
                for (U a = 0; a < len; ++a) {
                    OK((row[a] & LOW) < H && (row[a] >> 20) <= U(top));
                    OK(!a || row[a - 1] < row[a]);
                }
                if (v.x) {
                    OK(len == MULTI || row[len] == EMPTY);
                    partial += len;
                }
            }
            OK(fwrite(&len, 4, 1, f) == 1 && fwrite(row, 4, len, f) == len);
            header[4] += len;
        }
    }
    OK(fseek(f, 0, SEEK_SET) == 0 && fwrite(header, 4, 5, f) == 5 && fclose(f) == 0);
    OK(rename("targets.tmp", "targets.bin") == 0);
    printf("nonempty %u targets %u partial targets %u\n", nonempty, header[4], partial);
}
