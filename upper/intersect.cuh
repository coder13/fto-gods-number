// Included by long.cu for -DMULTI=N, 1 <= N <= 128.
// Each slot retains one shortest solution using an exact subgroup index.
// Collisions can only discard witnesses. All reported misses are upper bounds.
static_assert(MULTI >= 1 && MULTI <= 128);
constexpr U SEL = 26138916, EXT = 76929280;
constexpr U EMPTY = ~0u, LOW = (1u << 20) - 1;
using Small = uint16_t;
struct Relative {
    std::vector<Small> corner;
    std::vector<uint8_t> dist;
    Relative(std::vector<U> &tables) : corner(C * C), dist(H) {
        FILE *f = fopen("relative.bin", "rb");
        OK(f);
        U magic;
        OK(fread(&magic, 4, 1, f) == 1 && magic == 0x314c4552);
        std::vector<Small> sym(C * 24);
        OK(fread(sym.data(), 2, sym.size(), f) == sym.size());
        OK(fread(corner.data(), 2, corner.size(), f) == corner.size());
        OK(fread(dist.data(), 1, H, f) == H && fgetc(f) == EOF);
        OK(!fclose(f));
        OK(*std::max_element(sym.begin(), sym.end()) < C);
        OK(*std::max_element(corner.begin(), corner.end()) < C);
        OK(*std::max_element(dist.begin(), dist.end()) == 11);
        for (U a = 0; a < C; ++a)
            OK(corner[a * C + a] == 0 && corner[a] == a);
        tables.insert(tables.end(), sym.begin(), sym.end());
    }
};
HD U subtractEdge(U a, U b) {
    U z = 0;
    for (U p = 1; p <= 27; p *= 3)
        z += ((a / p % 3 + 3 - b / p % 3) % 3) * p;
    return z;
}
HD void mark(uint4 &v, U i) {
    U b = 1u << (i & 31);
    if (i < 32)
        v.x |= b;
    else if (i < 64)
        v.y |= b;
    else
        v.z |= b;
}
HD U bitCount(uint4 a, uint4 b) { return pop(a.x & b.x) + pop(a.y & b.y) + pop(a.z & b.z); }
__global__ void makeMasks(uint4 *masks, const uint8_t *dist) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= 5 * H)
        return;
    U d = 12 + i / H, e = (i / C) % 81, c = i % C;
    uint4 v = {};
    for (U z = 0; z < 81; ++z)
        if (dist[81 * c + subtractEdge(z, e)] + d > 22)
            mark(v, z);
    masks[i] = v;
}
#ifdef TRACE_SCORES
__device__ uint8_t *traceLengths;
#endif
__global__ void intersect(const U *r, const U *prefixes, const Small *rel, const uint4 *mask,
                          const uint4 *labels, uint4 *result, U start) {
    U i = start + blockIdx.x, t = threadIdx.x;
    if (i >= N)
        return;
    __shared__ U score[128];
    __shared__ U acc[3];
    if (t < 3)
        acc[t] = 0;
    U x = t < MULTI ? r[i * MULTI + t] : EMPTY;
    if (t == 0 && prefixes[i] != EMPTY)
#ifdef TRACE_SCORES
        x = prefixes[i];
#else
        x = (prefixes[i] >> 8) << 20;
#endif
    score[t] = x;
    __syncthreads();
    // Sort short paths first. A whole warp can exit as soon as it has
    // covered all 81 offsets in each of its current corner rows.
    for (U k = 2; k <= 128; k *= 2) {
        for (U j = k / 2; j; j /= 2) {
            if (!(t & j)) {
                U a = score[t], b = score[t + j];
                score[t] = (t & k) ? max(a, b) : min(a, b);
                score[t + j] = (t & k) ? min(a, b) : max(a, b);
            }
            __syncthreads();
        }
    }
    U first = score[0], d = first == EMPTY ? 17 : first >> 20;
#ifdef TRACE_SCORES
    if (t == 0 && (d <= 11 || d == 17))
        traceLengths[i] = d <= 11 ? 1 : 0;
    __shared__ U consumed;
    if (t == 0)
        consumed = 0;
    U used = 0;
#endif
    if (d <= 11) {
        if (t == 0)
            result[i] = {0, 0, 0, d};
        return;
    }
    uint4 s = labels[2 * (i / M)], e = labels[2 * (i / M) + 1], all = {~0u, ~0u, 131071, 0};
    if (d == 17) {
        if (t == 0)
            result[i] = {H, C * bitCount(all, s), C * bitCount(all, e), d};
        return;
    }
#ifdef TRACE_SCORES
    __syncthreads();
#endif
    U a = 0, b = 0, f = 0;
    for (U c = t; c < C; c += 128) {
        uint4 v = all;
        for (U j = 0; j < MULTI; ++j) {
            U u = score[j];
            if (u == EMPTY)
                break;
#ifdef TRACE_SCORES
            used = max(used, j + 1);
#endif
            U h = u & LOW, rc = rel[(h % C) * C + c];
            uint4 w = mask[((u >> 20) - 12) * H + (h / C) * C + rc];
            v.x &= w.x;
            v.y &= w.y;
            v.z &= w.z;
            if (!(v.x | v.y | v.z))
                break;
        }
        a += bitCount(v, all);
        b += bitCount(v, s);
        f += bitCount(v, e);
    }
    for (U j = 16; j; j /= 2) {
#ifdef TRACE_SCORES
        used = max(used, __shfl_down_sync(~0u, used, j));
#endif
        a += __shfl_down_sync(~0u, a, j);
        b += __shfl_down_sync(~0u, b, j);
        f += __shfl_down_sync(~0u, f, j);
    }
    if (!(t & 31)) {
#ifdef TRACE_SCORES
        atomicMax(&consumed, used);
#endif
        atomicAdd(&acc[0], a);
        atomicAdd(&acc[1], b);
        atomicAdd(&acc[2], f);
    }
    __syncthreads();
#ifdef TRACE_SCORES
    if (!t)
        traceLengths[i] = consumed;
#endif
    if (!t)
        result[i] = {acc[0], acc[1], acc[2], d};
}
// Independently count 933,120 individual shifts for a deterministic sample.
// No GPU mask, trit subtraction, sorting, or early warp exit is reused.
void audit(const std::vector<U> &host, const Relative &rel, const U *r, U i, uint4 got, int top) {
    U row[MULTI];
    GPU(cudaMemcpy(row, r + i * MULTI, sizeof(row), cudaMemcpyDeviceToHost));
    std::vector<U> list;
    for (U x : row)
        if (x != EMPTY) {
            OK((x & LOW) < H && (x >> 20) >= 12 && (x >> 20) <= top);
            list.push_back(x);
        }
    OK(!list.empty());
    U ne[81][81];
    for (U a = 0; a < 81; a++)
        for (U b = 0; b < 81; b++)
            ne[a][plus(a, b)] = b;
    U missed = 0, sel = 0, ext = 0;
    for (U c = 0; c < C; c++)
        for (U e = 0; e < 81; e++) {
            bool solved = false;
            for (U u : list) {
                U h = u & LOW, rc = rel.corner[(h % C) * C + c];
                if (rel.dist[81 * rc + ne[h / C][e]] + (u >> 20) <= 22) {
                    solved = true;
                    break;
                }
            }
            if (!solved) {
                U l = host[ORB + (i / M) * 82 + 1 + e];
                missed++;
                sel += (SEL >> l) & 1;
                ext += (EXT >> l) & 1;
            }
        }
    OK(got.x == missed && got.y == sel && got.z == ext);
}
#ifdef KEEP_PARTIAL
// Retain the actual subgroup indices for pointwise tests on incomplete
// keys. The count file distinguishes absent keys from completely covered
// ones. No word is claimed here: replay still requires a prefix recovery.
void savePartial(const std::string &name, const U *r, const std::vector<uint4> &vals) {
    FILE *file = fopen((name + ".partial").c_str(), "wb");
    constexpr U batch = 32768;
    std::vector<U> scores(batch * MULTI);
    U h[] = {0x31545250, N, MULTI};
    OK(file && fwrite(h, 4, 3, file) == 3);
    W saved = 0, keys = 0;
    for (U k = 0; k < N; k += batch) {
        U n = std::min(batch, N - k);
        GPU(cudaMemcpy(scores.data(), r + k * MULTI, 4 * n * MULTI, cudaMemcpyDeviceToHost));
        for (U i = 0; i < n; ++i) {
            uint4 v = vals[k + i];
            if (!v.x || v.x == H)
                continue;
            U *row = scores.data() + i * MULTI;
            std::sort(row, row + MULTI);
            U len = std::lower_bound(row, row + MULTI, EMPTY) - row;
            OK(len && (row[0] >> 20) == v.w);
            U head[] = {k + i, len};
            OK(fwrite(head, 4, 2, file) == 2 && fwrite(row, 4, len, file) == len);
            saved += len;
            keys++;
        }
    }
    OK(fclose(file) == 0);
    fprintf(stderr, "partial keys %llu witnesses %llu\n", (unsigned long long)keys,
            (unsigned long long)saved);
}
#endif

#ifdef TRACE_SCORES
#include "trace_scores.cuh"
#endif
void combine(const std::vector<U> &host, const Relative &rel, const U *t, const U *r,
             const std::vector<U> &shorts, int top) {
    std::vector<uint4> labels(54);
    W total[3] = {};
    for (U i = 0; i < 27; i++) {
        U p = ORB + 82 * i;
        for (U z = 0; z < 81; z++) {
            U j = host[p + 1 + z];
            OK(j < 27);
            W n = W(host[p]) * M * C;
            total[0] += n;
            if (SEL >> j & 1) {
                mark(labels[2 * i], z);
                total[1] += n;
            }
            if (EXT >> j & 1) {
                mark(labels[2 * i + 1], z);
                total[2] += n;
            }
        }
    }
    OK(total[0] == 158645329920000ull && total[1] == 70355755008000ull &&
       total[2] == 51387291648000ull);
#ifdef TRACE_SCORES
    uint8_t *lengths;
    GPU(cudaMalloc(&lengths, N));
    GPU(cudaMemset(lengths, 255, N));
    GPU(cudaMemcpyToSymbol(traceLengths, &lengths, sizeof(lengths)));
#endif
    auto pre = upload(shorts);
    auto a = upload(rel.corner);
    auto b = upload(rel.dist);
    auto l = upload(labels);
    uint4 *masks, *res;
    GPU(cudaMalloc(&masks, 5 * H * sizeof(uint4)));
    GPU(cudaMalloc(&res, N * sizeof(uint4)));
    makeMasks<<<(5 * H + 127) / 128, 128>>>(masks, b);
    GPU(cudaGetLastError());
    std::vector<uint4> vals(N);
    for (U i = 0; i < N; i += 32768) {
        intersect<<<32768, 128>>>(r, pre, a, masks, l, res, i);
        GPU(cudaGetLastError());
        if (i % 1048576 == 0) {
            GPU(cudaDeviceSynchronize());
            fprintf(stderr, "intersect %u/%u\n", i, N);
        }
    }
    GPU(cudaMemcpy(vals.data(), res, N * sizeof(uint4), cudaMemcpyDeviceToHost));
    W left[3] = {}, hist[18] = {}, full[18] = {}, misses[18] = {};
    for (U i = 0; i < N; i++) {
        uint4 v = vals[i];
        U w = host[ORB + 82 * (i / M)], d = v.w;
        OK(d == 17 || d <= top);
        OK(v.x <= H && v.y <= v.x && v.z <= v.x);
        OK(d > 11 || !v.x);
        OK((d == 17) == (v.x == H));
        hist[d] += w;
        full[d] += v.x == 0 ? w : 0;
        misses[d] += w * v.x;
        left[0] += w * v.x;
        left[1] += w * v.y;
        left[2] += w * v.z;
    }
    U tests[18] = {}, checked = 0;
    for (U n = 0; n < 500000; n++) {
        U i = (W(n) * 15485863) % N;
        auto v = vals[i];
        if (v.w >= 12 && v.w <= 16 && tests[v.w] < 6) {
            audit(host, rel, r, i, v, top);
            ++tests[v.w];
            checked++;
        }
    }
    printf("slots %d audited %u\n", MULTI, checked);
    W seen = 0, complete = 0;
    for (U d = 0; d <= 17; d++) {
        seen += hist[d];
        complete += full[d];
#ifdef BEAM
        // The breadth-limited branch can lose witnesses even at depth nine.
        if (d == 8)
            OK(seen == 688762);
#elif defined(REPEAT) && defined(RETURNS)
        if (d == 11)
            OK(seen >= (RETURNS == 1 ? 21508685ull : 23737223ull));
        if (d == 12)
            OK(seen >= (RETURNS == 1 ? 47103860ull : 51555896ull));
#elif defined(RETURNS)
        if (d == 11)
            OK(seen == (RETURNS == 1 ? 21508685ull : 23737223ull));
        if (d == 12)
            OK(seen == (RETURNS == 1 ? 47103860ull : 51555896ull));
#else
        if (d == 10)
            OK(seen == 6858526);
        if (d == 11 && top >= 11)
            OK(seen == 18958765);
        if (d == 12 && top >= 12)
            OK(seen == 40159092);
        if (d == 13 && top >= 13)
            OK(seen == 73229997);
#endif
        if (hist[d])
            printf("depth %u orbits %llu full %llu missed %llu\n", d, (unsigned long long)hist[d],
                   (unsigned long long)full[d], (unsigned long long)misses[d]);
    }
    OK(seen == 170016000);
#if defined(REPEAT) && defined(RETURNS)
    // Repeated jumps permit additional endpoints beyond the CPU reference.
#elif defined(RETURNS)
    if (top == 12)
        OK(left[0] >= (RETURNS == 1 ? 114692157943872ull : 110537905435572ull));
#else
    if (top == 12)
        OK(left[0] >= 121172373812532ull);
    if (top == 13)
        OK(left[0] >= 90349367946226ull);
#endif
    printf("complete %llu partial %llu absent %llu\n", (unsigned long long)complete,
           (unsigned long long)(seen - complete - hist[17]), (unsigned long long)hist[17]);
    U sets[3] = {(1u << 27) - 1, SEL, EXT};
    for (U j = 0; j < 3; j++)
        printf("mask %u total %llu covered %llu left %llu\n", sets[j], (unsigned long long)total[j],
               (unsigned long long)(total[j] - left[j]), (unsigned long long)left[j]);
    std::string name = "counts" + std::to_string(top) + "-" + std::to_string(MULTI) + ".bin";
#ifdef RETURNS
    name = (RETURNS == 1 ? "near-" : "away-") + name;
#endif
#ifdef REPEAT
    name = "repeat-" + name;
#endif
#ifdef BEAM
    name = "beam" + std::to_string(FRONT) + "-p" + std::to_string(PRIME) + "-j" +
           std::to_string(EXTRA) + "-" + name;
#endif
#ifdef ORBIT_LEN
    name = "orbit" + std::to_string(ORBIT_LEN) + "-" + name;
#elif defined(EIGHT)
    name = "eight-" + name;
#elif defined(SEVEN)
    name = "seven-" + name;
#endif
#ifdef OPEN_JUMP
    name = "open-" + name;
#endif
    FILE *f = fopen(name.c_str(), "wb");
    OK(f && fwrite(vals.data(), sizeof(uint4), N, f) == N && fclose(f) == 0);
#ifdef KEEP_PARTIAL
    savePartial(name, r, vals);
#endif
#ifdef TRACE_SCORES
    saveScores(r, shorts, vals, lengths, top);
#endif
}
