// Second traversal. Use three occupancy words per key to compress the
// 96-way hash table to just the scores actually needed. The same score
// can have several spellings. Select one whole word with a 64-bit atomic.
using RawWord = unsigned long long;
constexpr RawWord Missing = ~RawWord(0);
std::vector<U> prefixWords(N, ~0u);
__device__ uint4 *targetIndex;
__device__ RawWord *storedWords;

__device__ __forceinline__ void recover(const U *scores, U key, U slot, U score, W word) {
    uint4 a = targetIndex[key];
    U bits = slot < 32 ? a.x : slot < 64 ? a.y : a.z;
    U flag = 1u << (slot & 31);
    if (!(bits & flag))
        return;
    U i = a.w + __popc(bits & (flag - 1)) + (slot >= 32 ? __popc(a.x) : 0) +
          (slot >= 64 ? __popc(a.y) : 0);
    if (scores[i] == score)
        atomicMin(storedWords + i, RawWord(word));
}

struct Recovery {
    static constexpr U Batch = 8192;
    U total = 0;
    RawWord *words = nullptr;
    FILE *file = nullptr;

    void header(U top) {
        U h[5];
        OK(fread(h, 4, 5, file) == 5 && h[0] == 0x3153434f && h[1] == N && h[2] == MULTI &&
           h[3] == top && h[4] > 0 && h[4] <= N * MULTI);
        OK(total == 0 || total == h[4]);
        total = h[4];
    }

    // Build the same multiplicative hash as record(), in slot order.
    U read(U *row, U *order, uint4 &index, U offset, U top) {
        U len;
        OK(fread(&len, 4, 1, file) && len <= MULTI && offset + len <= total);
        OK(fread(row, 4, len, file) == len);
        U masks[3] = {};
        for (U j = 0; j < len; ++j) {
            U u = row[j], h = u & 0xfffffu;
            OK(h < H && (u >> 20) <= top && (!j || row[j - 1] < u));
            U slot = (W(h * 2654435761u) * MULTI) >> 32;
            U bit = 1u << (slot % 32);
            OK(!(masks[slot / 32] & bit));
            masks[slot / 32] |= bit;
            order[j] = slot;
        }
        index = {masks[0], masks[1], masks[2], offset};
        for (U j = 0; j < len; ++j) {
            U s = order[j];
            order[j] = pop(masks[s / 32] & ((1u << (s % 32)) - 1)) + (s >= 32 ? pop(masks[0]) : 0) +
                       (s >= 64 ? pop(masks[1]) : 0);
            OK(order[j] < len);
        }
        return len;
    }
    U *load(U top) {
        file = fopen("targets.bin", "rb");
        OK(file);
        header(top);
        size_t free, bytes;
        GPU(cudaMemGetInfo(&free, &bytes));
        size_t needed = size_t(total) * 12 + size_t(N) * sizeof(uint4);
        fprintf(stderr, "targets %u need %zu free %zu\n", total, needed, free);
        OK(free > needed + 192u * 1024 * 1024);
        U *scores;
        uint4 *index;
        GPU(cudaMalloc(&index, N * sizeof(uint4)));
        GPU(cudaMalloc(&scores, size_t(total) * sizeof(U)));
        GPU(cudaMalloc(&words, size_t(total) * sizeof(RawWord)));
        GPU(cudaMemset(words, 255, size_t(total) * sizeof(RawWord)));
        GPU(cudaMemcpyToSymbol(targetIndex, &index, sizeof(index)));
        GPU(cudaMemcpyToSymbol(storedWords, &words, sizeof(words)));
        std::vector<uint4> ids(Batch);
        std::vector<U> packed(Batch * MULTI);
        U offset = 0;
        for (U k = 0; k < N; k += Batch) {
            U n = std::min(Batch, N - k), start = offset;
            for (U j = 0; j < n; ++j) {
                U row[MULTI], order[MULTI];
                U len = read(row, order, ids[j], offset, top);
                for (U s = 0; s < len; ++s)
                    packed[offset - start + order[s]] = row[s];
                offset += len;
            }
            GPU(cudaMemcpy(index + k, ids.data(), n * sizeof(uint4), cudaMemcpyHostToDevice));
            if (offset != start)
                GPU(cudaMemcpy(scores + start, packed.data(), (offset - start) * sizeof(U),
                               cudaMemcpyHostToDevice));
        }
        OK(offset == total && fgetc(file) == EOF && !ferror(file));
        return scores;
    }
    void save(const std::vector<U> &prefix, U top) {
        OK(fseek(file, 0, SEEK_SET) == 0);
        header(top);
        FILE *out = fopen("words.tmp", "wb");
        U h[] = {0x3157524f, N, MULTI, top};
        OK(out && fwrite(h, 4, 4, out) == 4);
        std::vector<RawWord> batch(Batch * MULTI);
        U offset = 0, start = 0, end = 0, cpu = 0;
        for (U i = 0; i < N; ++i) {
            U row[MULTI], order[MULTI];
            uint4 index;
            U len = read(row, order, index, offset, top);
            OK(fwrite(&len, 4, 1, out));
            if (offset + len > end) {
                start = offset;
                end = std::min(total, start + Batch * MULTI);
                GPU(cudaMemcpy(batch.data(), words + start, (end - start) * sizeof(RawWord),
                               cudaMemcpyDeviceToHost));
            }
            for (U j = 0; j < len; ++j) {
                RawWord word = batch[offset + order[j] - start];
                if (row[j] == prefix[i]) {
                    OK(prefixWords[i] != ~0u);
                    word = prefixWords[i];
                    ++cpu;
                }
                if (word == Missing)
                    fprintf(stderr, "missing key %u score %u\n", i, row[j]);
                U d = row[j] >> 20;
                OK(word != Missing && (d == 16 || !(word >> (4 * d))));
                OK(fwrite(row + j, 4, 1, out) && fwrite(&word, 8, 1, out));
            }
            offset += len;
        }
        OK(offset == total && fgetc(file) == EOF && !ferror(file) && !fclose(file));
        OK(!fclose(out) && rename("words.tmp", "words.bin") == 0);
        printf("keys %u words %u CPU %u GPU %u\n", N, total, cpu, total - cpu);
    }
};
