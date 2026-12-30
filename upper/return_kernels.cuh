// With REPEAT the next excursion is allowed immediately upon returning.
// Otherwise descend() enforces the original one-excursion limit.
#ifdef REPEAT
#define AFTER_JUMP withReturn
#else
#define AFTER_JUMP descend
#endif
template <int Rem> __device__ __forceinline__ void withReturn(const U *t, U *r, Pos x, U depth) {
#ifdef SEVEN
    static_assert(Rem <= 8);
    if constexpr (Rem >= 6) {
        U code = t[CODE + x.q], row = longRow(code);
        for (U i = t[OFF + row]; i < t[OFF + row + 1]; ++i) {
            auto j = liftedJump(t, code, i);
            if (j.cost > Rem)
                break;
            if (!canStart(t, x, j.word & 15))
                continue;
            Pos y = applyJump(t, x, j);
            record(t, r, y, depth + j.cost);
            if constexpr (Rem > 6)
                if (j.cost == 6)
                    descend<Rem - 6>(t, r, y, depth + 6);
            if constexpr (Rem > 7)
                if (j.cost == 7)
                    descend<Rem - 7>(t, r, y, depth + 7);
        }
    }
#endif
    if constexpr (Rem >= 3) {
        for (U i = t[INDEX + x.q]; i < t[INDEX + x.q + 1]; ++i) {
            Jump j = jump(t, i);
            if (j.cost > Rem)
                break;
            if (!canStart(t, x, j.word & 15))
                continue;
            Pos y = applyJump(t, x, j);
            record(t, r, y, depth + j.cost);
            if constexpr (Rem > 3)
                if (j.cost == 3)
                    AFTER_JUMP<Rem - 3>(t, r, y, depth + 3);
            if constexpr (Rem > 4)
                if (j.cost == 4)
                    AFTER_JUMP<Rem - 4>(t, r, y, depth + 4);
            if constexpr (Rem > 5)
                if (j.cost == 5)
                    AFTER_JUMP<Rem - 5>(t, r, y, depth + 5);
        }
        for (U s = pick(t, x); s; s &= s - 1) {
            U m = lowBit(s), dst = t[PAT + 58 * x.q + 42 + m];
            Pos y = moveTo(t, x, m, dst);
            if (t[1] >> m & 1)
                record(t, r, y, depth + 1);
            withReturn<Rem - 1>(t, r, y, depth + 1);
        }
    } else
        descend<Rem>(t, r, x, depth);
}
template <int Rem> __global__ void afterReturn(const U *t, U *r, const Pos *v, U len, U cost) {
    U id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id >= len)
        return;
    Pos x = v[id];
    if (t[1] >> x.last & 1)
        record(t, r, x, cost);
    if constexpr (Rem > 0)
        AFTER_JUMP<Rem>(t, r, x, cost);
}
#undef AFTER_JUMP
void postprocess(const U *t, U *r, U top) {
    constexpr U batch = 65536;
    Pos *v;
    GPU(cudaMalloc(&v, batch * sizeof(Pos)));
    for (U d = CUT; d < crossed.size() && d <= top; d++) {
        auto &a = crossed[d];
        fprintf(stderr, "post-return depth %u seeds %zu\n", d, a.size());
        for (U k = 0; k < a.size(); k += batch) {
            U len = std::min(batch, U(a.size() - k));
            GPU(cudaMemcpy(v, a.data() + k, len * sizeof(Pos), cudaMemcpyHostToDevice));
#define POST(n)                                                                                    \
    case n:                                                                                        \
        afterReturn<n><<<(len + 127) / 128, 128>>>(t, r, v, len, d);                               \
        break;
            switch (top - d) {
                POST(0)
                POST(1) POST(2) POST(3) POST(4) POST(5) POST(6) POST(7) POST(8) default : OK(false);
            }
#undef POST
            GPU(cudaGetLastError());
            GPU(cudaDeviceSynchronize());
        }
        std::vector<Pos>().swap(a);
    }
    GPU(cudaFree(v));
}

#ifdef SEVEN
// One block per source. Distinct threads enumerate disjoint subsequences
// of its row, which is sorted by cost, and continue after the long jump.
template <int Rem> __global__ void longCross(const U *t, U *r, const Pos *seeds, U d) {
    Pos x = seeds[blockIdx.x];
    U code = t[CODE + x.q], row = longRow(code);
    for (U i = t[OFF + row] + threadIdx.x; i < t[OFF + row + 1]; i += blockDim.x) {
        auto j = liftedJump(t, code, i);
        if (j.cost > Rem)
            break;
        if (!canStart(t, x, j.word & 15))
            continue;
        Pos y = applyJump(t, x, j);
        record(t, r, y, d + j.cost);
        if constexpr (Rem > 6)
            if (j.cost == 6)
                withReturn<Rem - 6>(t, r, y, d + 6);
        if constexpr (Rem > 7)
            if (j.cost == 7)
                withReturn<Rem - 7>(t, r, y, d + 7);
#if defined(EIGHT) || (defined(ORBIT_LEN) && ORBIT_LEN >= 8)
        if constexpr (Rem > 8)
            if (j.cost == 8)
                withReturn<Rem - 8>(t, r, y, d + 8);
#endif
#if defined(ORBIT_LEN) && ORBIT_LEN >= 9
        if constexpr (Rem > 9)
            if (j.cost == 9)
                withReturn<Rem - 9>(t, r, y, d + 9);
#endif
#if defined(ORBIT_LEN) && ORBIT_LEN == 10
        if constexpr (Rem > 10)
            if (j.cost == 10)
                withReturn<Rem - 10>(t, r, y, d + 10);
#endif
    }
}

#if defined(ORBIT_LEN) && ORBIT_LEN == 10
// A small number of early starts, each with a long list. Split each
// source across blocks. The host processed lengths six through nine.
constexpr U stripes = 256;
template <int After> __global__ void earlyTen(const U *t, U *r, const Pos *seeds, U d) {
    Pos x = seeds[blockIdx.x / stripes];
    U code = t[CODE + x.q], row = longRow(code);
    U start = t[OFF + row] + (blockIdx.x % stripes) * blockDim.x + threadIdx.x;
    for (U i = start; i < t[OFF + row + 1]; i += stripes * blockDim.x) {
        auto j = liftedJump(t, code, i);
        if (j.cost != 10 || !canStart(t, x, j.word & 15))
            continue;
        Pos y = applyJump(t, x, j);
        record(t, r, y, d + 10);
        if constexpr (After > 0)
            withReturn<After>(t, r, y, d + 10);
    }
}
#endif

void midPass(const U *t, U *r, U top) {
    constexpr U batch = 2048;
    Pos *v;
    GPU(cudaMalloc(&v, batch * sizeof(Pos)));
#if defined(ORBIT_LEN) && ORBIT_LEN == 10
    for (U d = 2; d <= 3 && d + 10 <= top; ++d) {
        auto &a = middle[d];
        OK(!a.empty() && a.size() <= batch);
        GPU(cudaMemcpy(v, a.data(), a.size() * sizeof(Pos), cudaMemcpyHostToDevice));
        U blocks = a.size() * stripes;
#define EARLY(n)                                                                                   \
    case n:                                                                                        \
        earlyTen<n><<<blocks, 128>>>(t, r, v, d);                                                  \
        break;
        switch (top - d - 10) { EARLY(0) EARLY(1) EARLY(2) EARLY(3) EARLY(4) default : OK(false); }
#undef EARLY
        GPU(cudaGetLastError());
        GPU(cudaDeviceSynchronize());
    }
#endif
    for (U d = 4; d < CUT && d + 6 <= top; ++d) {
        auto &a = middle[d];
        fprintf(stderr, "long starts depth %u seeds %zu\n", d, a.size());
        for (U k = 0; k < a.size(); k += batch) {
            U len = std::min(batch, U(a.size() - k));
            GPU(cudaMemcpy(v, a.data() + k, len * sizeof(Pos), cudaMemcpyHostToDevice));
#define CROSS(n)                                                                                   \
    case n:                                                                                        \
        longCross<n><<<len, 128>>>(t, r, v, d);                                                    \
        break;
            switch (top - d) {
                CROSS(6)
                CROSS(7) CROSS(8) CROSS(9) CROSS(10) CROSS(11) CROSS(12) default : OK(false);
            }
#undef CROSS
            GPU(cudaGetLastError());
            GPU(cudaDeviceSynchronize());
        }
        std::vector<Pos>().swap(a);
    }
    GPU(cudaFree(v));
}
#endif
