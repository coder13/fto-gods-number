// Rescore the retained depth-16 witnesses at bounds 22 and 23.
// Keys and ring IDs use long.cu's solver order (key / 369600).
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iterator>
#include <string>
#include <vector>
#include <cuda_runtime.h>

using U = uint32_t;
using W = unsigned long long;
constexpr U C = 11520, E = 81, H = C * E, M = 369600, N = 27 * M;
constexpr U Slots = 96, Batch = 32768, Threads = 128, Low = (1u << 20) - 1;
constexpr U Select = 26138916, Extend = 76929280;

#define CHECK(expr) do { if (!(expr)) { \
    fprintf(stderr, "check failed at line %d: %s\n", __LINE__, #expr); \
    exit(EXIT_FAILURE); \
} } while (0)
#define GPU(expr) do { cudaError_t error = (expr); if (error != cudaSuccess) { \
    fprintf(stderr, "CUDA: %s: %s\n", #expr, cudaGetErrorString(error)); \
    exit(EXIT_FAILURE); \
} } while (0)

template <class T> T *allocate(size_t count) {
    T *p;
    GPU(cudaMalloc(&p, count * sizeof(T)));
    return p;
}

struct Input {
    FILE *file;
    const std::string path;
    std::vector<char> buffer;

    explicit Input(const std::string &name) : file(fopen(name.c_str(), "rb")), path(name),
                                             buffer(1 << 20) {
        if (!file) {
            perror(path.c_str());
            exit(EXIT_FAILURE);
        }
        CHECK(setvbuf(file, buffer.data(), _IOFBF, buffer.size()) == 0);
    }

    template <class T> void read(T *out, size_t count) {
        if (fread(out, sizeof(T), count, file) != count) {
            fprintf(stderr, "%s: short read at byte %lld\n", path.c_str(),
                    static_cast<long long>(ftello(file)));
            exit(EXIT_FAILURE);
        }
    }

    void end() {
        CHECK(fgetc(file) == EOF && !ferror(file));
    }

    ~Input() { fclose(file); }
};

__host__ __device__ void mark(uint4 &v, U e) {
    U bit = 1u << (e % 32);
    if (e < 32)
        v.x |= bit;
    else if (e < 64)
        v.y |= bit;
    else
        v.z |= bit;
}

// Layout shared by the two budgets: remaining shell depth, witness edge,
// relative corner. Every set bit denotes an edge shift still uncovered.
__global__ void buildMasks(uint4 *masks, const uint8_t *dist) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= 6 * H)
        return;
    U remaining = 6 + i / H, a = i / C % E, c = i % C;
    uint4 mask{};
    for (U e = 0; e < E; ++e) {
        U diff = 0;
        for (U p = 1; p < E; p *= 3)
            diff += ((e / p % 3 + 3 - a / p % 3) % 3) * p;
        if (dist[E * c + diff] > remaining)
            mark(mask, e);
    }
    masks[i] = mask;
}

struct Witness {
    U cornerBase, maskBase;
};

struct Row {
    U key, offset, length;
};

struct Score {
    U missing22, select22, extend22;
    U missing23, select23, extend23;
};

__device__ U population(uint4 v, uint4 mask) {
    return __popc(v.x & mask.x) + __popc(v.y & mask.y) + __popc(v.z & mask.z);
}

__device__ void intersect(uint4 &target, uint4 mask) {
    target.x &= mask.x;
    target.y &= mask.y;
    target.z &= mask.z;
}

__device__ U warpSum(U x) {
    for (U gap = 16; gap; gap /= 2)
        x += __shfl_down_sync(0xffffffffu, x, gap);
    return x;
}

__global__ void rescore(const Row *rows, const Witness *witnesses, const uint16_t *relative,
                        const uint4 *masks, const uint4 *labels, Score *out) {
    const Row row = rows[blockIdx.x];
    U t = threadIdx.x;
    __shared__ Witness witnessesLocal[Slots];
    __shared__ Score reduction[Threads / 32];
    if (t < row.length)
        witnessesLocal[t] = witnesses[row.offset + t];
    __syncthreads();

    const uint4 all = {~0u, ~0u, (1u << 17) - 1, 0};
    const uint4 select = labels[2 * (row.key / M)];
    const uint4 extend = labels[2 * (row.key / M) + 1];
    Score result{};
    for (U c = t; c < C; c += Threads) {
        uint4 misses22 = all, misses23 = all;
        for (U j = 0; j < row.length; ++j) {
            Witness w = witnessesLocal[j];
            U index = w.maskBase + relative[w.cornerBase + c];
            intersect(misses22, masks[index]);
            if (!(misses22.x | misses22.y | misses22.z)) {
                misses23 = misses22;
                break;
            }
            if (misses23.x | misses23.y | misses23.z)
                intersect(misses23, masks[index + H]);
        }
        result.missing22 += population(misses22, all);
        result.select22 += population(misses22, select);
        result.extend22 += population(misses22, extend);
        result.missing23 += population(misses23, all);
        result.select23 += population(misses23, select);
        result.extend23 += population(misses23, extend);
    }
    result = {warpSum(result.missing22), warpSum(result.select22), warpSum(result.extend22),
              warpSum(result.missing23), warpSum(result.select23), warpSum(result.extend23)};
    if (t % 32 == 0)
        reduction[t / 32] = result;
    __syncthreads();
    if (t == 0) {
        result = {};
        for (const Score &r : reduction) {
            result.missing22 += r.missing22;
            result.select22 += r.select22;
            result.extend22 += r.extend22;
            result.missing23 += r.missing23;
            result.select23 += r.select23;
            result.extend23 += r.extend23;
        }
        out[blockIdx.x] = result;
    }
}

struct Ring {
    U weight = 0;
    U selected = 0, extended = 0;
    uint4 select{}, extend{};
};

using Rings = std::array<Ring, 27>;

Rings readRings(const char *path) {
    Input input(path);
    U header[3 + 24 * 16];
    input.read(header, std::size(header));
    CHECK(header[0] == 0x414e4331);
    Rings rings{};
    W total = 0, selected = 0, extended = 0;
    for (Ring &ring : rings) {
        U row[82];
        input.read(row, std::size(row));
        ring.weight = row[0];
        CHECK(ring.weight > 0 && ring.weight <= 81 * 27);
        for (U e = 0; e < E; ++e) {
            U label = row[e + 1];
            CHECK(label < 27);
            if ((Select >> label) & 1) {
                ++ring.selected;
                mark(ring.select, e);
            }
            if ((Extend >> label) & 1) {
                ++ring.extended;
                mark(ring.extend, e);
            }
        }
        total += ring.weight;
        selected += ring.weight * ring.selected;
        extended += ring.weight * ring.extended;
    }
    CHECK(total * M == 170016000ull);
    CHECK(selected * M * C == 70355755008000ull);
    CHECK(extended * M * C == 51387291648000ull);
    return rings;
}

void readRelative(const char *path, uint16_t *corners, uint4 *masks) {
    Input input(path);
    U magic;
    input.read(&magic, 1);
    CHECK(magic == 0x314c4552);
    std::vector<uint16_t> row(128 * C);
    input.read(row.data(), 24 * C);
    for (U i = 0; i < 24 * C; ++i)
        CHECK(row[i] < C);
    for (U start = 0; start < C; start += 128) {
        input.read(row.data(), row.size());
        for (U i = 0; i < row.size(); ++i) {
            U a = start + i / C, b = i % C, value = row[i];
            CHECK(value < C && (a != b || value == 0) && (a != 0 || value == b));
        }
        GPU(cudaMemcpy(corners + start * C, row.data(), row.size() * sizeof(uint16_t),
                       cudaMemcpyHostToDevice));
    }
    std::vector<uint8_t> distance(H);
    input.read(distance.data(), H);
    input.end();
    bool found11 = false;
    for (uint8_t d : distance) {
        CHECK(d <= 11);
        found11 |= d == 11;
    }
    CHECK(distance[0] == 0 && found11);
    auto *deviceDistance = allocate<uint8_t>(H);
    GPU(cudaMemcpy(deviceDistance, distance.data(), H, cudaMemcpyHostToDevice));
    buildMasks<<<(6 * H + Threads - 1) / Threads, Threads>>>(masks, deviceDistance);
    GPU(cudaGetLastError());
    GPU(cudaDeviceSynchronize());
    GPU(cudaFree(deviceDistance));
}

struct Stats {
    W keys = 0, full22 = 0, full23 = 0;
    W missing22 = 0, select22 = 0, extend22 = 0;
    W missing23 = 0, select23 = 0, extend23 = 0;

    void add(Score s) {
        ++keys;
        full22 += s.missing22 == 0;
        full23 += s.missing23 == 0;
        missing22 += s.missing22;
        select22 += s.select22;
        extend22 += s.extend22;
        missing23 += s.missing23;
        select23 += s.select23;
        extend23 += s.extend23;
    }

    void accumulate(const Stats &other, U weight) {
        keys += weight * other.keys;
        full22 += weight * other.full22;
        full23 += weight * other.full23;
        missing22 += weight * other.missing22;
        select22 += weight * other.select22;
        extend22 += weight * other.extend22;
        missing23 += weight * other.missing23;
        select23 += weight * other.select23;
        extend23 += weight * other.extend23;
    }

    void print() const {
        printf(" keys %llu full22 %llu full23 %llu missing22 %llu missing23 %llu"
               " select22 %llu select23 %llu extend22 %llu extend23 %llu\n",
               keys, full22, full23, missing22, missing23,
               select22, select23, extend22, extend23);
    }
};

struct Rescorer {
    Rings rings;
    uint16_t *relative = allocate<uint16_t>(C * C);
    uint4 *masks = allocate<uint4>(6 * H);
    uint4 *labels = allocate<uint4>(54);
    Row *deviceRows = allocate<Row>(Batch);
    Witness *deviceWitnesses = allocate<Witness>(Batch * Slots);
    Score *deviceScores = allocate<Score>(Batch);
    std::vector<Row> rows;
    std::vector<Witness> witnesses;
    std::vector<uint4> expected;
    std::vector<Score> scores = std::vector<Score>(Batch);

    Rescorer(const char *relativePath, const char *anchorsPath) : rings(readRings(anchorsPath)) {
        uint4 ringLabels[54];
        for (U i = 0; i < rings.size(); ++i) {
            ringLabels[2 * i] = rings[i].select;
            ringLabels[2 * i + 1] = rings[i].extend;
        }
        GPU(cudaMemcpy(labels, ringLabels, sizeof(ringLabels), cudaMemcpyHostToDevice));
        readRelative(relativePath, relative, masks);
        rows.reserve(Batch);
        witnesses.reserve(Batch * Slots);
        expected.reserve(Batch);
    }

    ~Rescorer() {
        GPU(cudaFree(deviceScores));
        GPU(cudaFree(deviceWitnesses));
        GPU(cudaFree(deviceRows));
        GPU(cudaFree(labels));
        GPU(cudaFree(masks));
        GPU(cudaFree(relative));
    }

    using Histogram = std::array<std::array<Stats, 18>, 27>;

    void flush(Histogram &histogram, const char *path) {
        if (rows.empty())
            return;
        GPU(cudaMemcpy(deviceRows, rows.data(), rows.size() * sizeof(Row), cudaMemcpyHostToDevice));
        GPU(cudaMemcpy(deviceWitnesses, witnesses.data(), witnesses.size() * sizeof(Witness),
                       cudaMemcpyHostToDevice));
        rescore<<<rows.size(), Threads>>>(deviceRows, deviceWitnesses, relative, masks, labels,
                                           deviceScores);
        GPU(cudaGetLastError());
        GPU(cudaMemcpy(scores.data(), deviceScores, rows.size() * sizeof(Score),
                       cudaMemcpyDeviceToHost));
        for (U i = 0; i < rows.size(); ++i) {
            U key = rows[i].key;
            const uint4 e = expected[i];
            const Score s = scores[i];
            if (s.missing22 != e.x || s.select22 != e.y || s.extend22 != e.z ||
                s.missing23 > s.missing22 || s.select23 > s.select22 ||
                s.extend23 > s.extend22 || s.select23 > s.missing23 ||
                s.extend23 > s.missing23) {
                fprintf(stderr, "%s key %u: source22 %u/%u/%u recomputed22 %u/%u/%u"
                                " rescored23 %u/%u/%u\n", path, key, e.x, e.y, e.z,
                        s.missing22, s.select22, s.extend22,
                        s.missing23, s.select23, s.extend23);
                exit(EXIT_FAILURE);
            }
            histogram[key / M][e.w].add(s);
        }
        rows.clear();
        expected.clear();
        witnesses.clear();
    }

    void run(const char *path) {
        Input counts(path), partial(std::string(path) + ".partial");
        U header[3];
        partial.read(header, 3);
        CHECK(header[0] == 0x31545250 && header[1] == N && header[2] == Slots);
        Histogram histogram{};
        W partialKeys = 0, witnessCount = 0, absentKeys = 0;
        for (U key = 0; key < N; ++key) {
            uint4 v{};
            counts.read(&v, 1);
            U ringIndex = key / M;
            const Ring &ring = rings[ringIndex];
            CHECK(v.x <= H && v.y <= v.x && v.z <= v.x);
            CHECK(v.y <= ring.selected * C && v.z <= ring.extended * C);
            CHECK(v.w <= 17 && (v.w == 17) == (v.x == H) && (v.w > 11 || v.x == 0));
            if (v.x == H) {
                CHECK(v.y == ring.selected * C && v.z == ring.extended * C);
                ++absentKeys;
                histogram[ringIndex][v.w].add({v.x, v.y, v.z, v.x, v.y, v.z});
            } else if (v.x == 0) {
                histogram[ringIndex][v.w].add({});
            } else {
                U head[2], raw[Slots];
                partial.read(head, 2);
                if (head[0] != key || !head[1] || head[1] > Slots) {
                    fprintf(stderr, "%s: expected partial key %u, read key %u count %u\n",
                            path, key, head[0], head[1]);
                    exit(EXIT_FAILURE);
                }
                partial.read(raw, head[1]);
                CHECK((raw[0] >> 20) == v.w);
                rows.push_back({key, static_cast<U>(witnesses.size()), head[1]});
                expected.push_back(v);
                for (U j = 0; j < head[1]; ++j) {
                    U d = raw[j] >> 20, h = raw[j] & Low;
                    CHECK(d >= 12 && d <= 16 && h < H && (!j || raw[j - 1] < raw[j]));
                    witnesses.push_back({(h % C) * C, (16 - d) * H + (h / C) * C});
                }
                ++partialKeys;
                witnessCount += head[1];
                if (rows.size() == Batch)
                    flush(histogram, path);
            }
            if ((key + 1) % M == 0) {
                flush(histogram, path);
                fprintf(stderr, "%s: verified solver ring %u/27\n", path, ringIndex + 1);
            }
        }
        counts.end();
        partial.end();

        printf("input %s\n", path);
        puts("ring IDs use the zero-based solver shape order in anchors.bin; "
             "Lean ring IDs use their own order");
        printf("partial_keys_checked %llu retained_witnesses %llu\n", partialKeys, witnessCount);
        Stats total{}, weighted{};
        std::array<Stats, 18> weightedDepths{};
        for (U ring = 0; ring < rings.size(); ++ring) {
            Stats ringTotal{};
            const U weight = rings[ring].weight;
            for (U depth = 0; depth <= 17; ++depth) {
                const Stats &s = histogram[ring][depth];
                ringTotal.accumulate(s, 1);
                weightedDepths[depth].accumulate(s, weight);
                if (s.keys) {
                    printf("solver_ring %u weight %u depth %u", ring, weight, depth);
                    s.print();
                }
            }
            CHECK(ringTotal.keys == M);
            printf("solver_ring %u weight %u total", ring, weight);
            ringTotal.print();
            total.accumulate(ringTotal, 1);
            weighted.accumulate(ringTotal, weight);
        }
        CHECK(total.keys == N && weighted.keys == 170016000ull);
        CHECK(partialKeys + absentKeys + total.full22 == total.keys);
        for (U depth = 0; depth <= 17; ++depth) {
            printf("weighted depth %u", depth);
            weightedDepths[depth].print();
        }
        printf("unweighted total");
        total.print();
        printf("weighted total");
        weighted.print();
        fflush(stdout);
    }
};

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s relative.bin anchors.bin counts16-96.bin [counts16-96.bin ...]\n",
                argv[0]);
        return EXIT_FAILURE;
    }
    U endian = 1;
    CHECK(*reinterpret_cast<unsigned char *>(&endian) == 1);
    static_assert(sizeof(uint4) == 16);
    Rescorer scorer(argv[1], argv[2]);
    for (int i = 3; i < argc; ++i)
        scorer.run(argv[i]);
    return 0;
}
