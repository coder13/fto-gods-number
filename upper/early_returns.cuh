// Enumerate a return starting before the cut, retaining its full prefix.
// A jump can overrun CUT by up to four turns. Separate the roots by cost.
std::array<std::vector<Seed>, CUT + 5> early;
void crossing(const U *t, Pos x, U d, U stab, Word raw, bool used) {
    if (d >= CUT) {
        if (used)
            early.at(d).push_back({x, raw});
        return;
    }
#ifdef LONG_RETURN
    // Limit host memory by starting the long excursion at depths 0..4.
    // Normal steps after the jump can still be needed to reach CUT.
    if (!used) {
        if (d > 4)
            return;
        U code = t[CODE + x.q], row = code >> 8, e = code & 255;
        for (U i = t[OFF + row]; i < t[OFF + row + 1]; ++i) {
            U h = t[JUMPS + 2 * i], cost = h >> 16, word = t[JUMPS + 2 * i + 1];
            if (!canStart(t, x, word & 15))
                continue;
            U dst = t[LIFT + 81 * (h & 65535) + e];
            auto y = applyJump(t, x, {cost, dst, word});
            crossing(t, y, d + cost, 0, raw | (Word(word) << (4 * d)), true);
        }
    }
#else
    for (U i = t[INDEX + x.q]; i < t[INDEX + x.q + 1]; ++i) {
        auto j = jump(t, i);
        if (canStart(t, x, j.word & 15))
            crossing(t, applyJump(t, x, j), d + j.cost, 0, raw | (Word(j.word) << (4 * d)), true);
    }
#endif
    for (U s = pick(t, x); s;) {
        U m = lowBit(s);
        s &= s - 1;
        U next = 0;
        for (U k = stab; k; k &= k - 1) {
            U g = lowBit(k), n = t[3 + 16 * g + m];
            if (m == n)
                next |= 1u << g;
            else
                s &= ~(1u << n);
        }
        auto y = moveTo(t, x, m, t[PAT + 58 * x.q + 42 + m]);
        crossing(t, y, d + 1, next, raw | (Word(m) << (4 * d)), used);
    }
}

template <int R> __global__ void continueAfter(const U *t, Lookup a, const Seed *v, U n, U d) {
    U i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n)
        return;
    auto x = v[i];
    if (t[1] >> x.pos.last & 1)
        tryHit(t, a, x.pos, d, x.word);
    visit<R>(t, a, x.pos, d, x.word);
}

void earlyPass(const U *t, Lookup a, U top) {
    constexpr U chunk = 65536;
    Seed *tmp;
    GPU(cudaMalloc(&tmp, sizeof(Seed) * chunk));
    for (U d = CUT; d < early.size(); ++d) {
        auto &seeds = early[d];
        fprintf(stderr, "depth %u early seeds %zu\n", d, seeds.size());
        for (U k = 0; k < seeds.size(); k += chunk) {
            U n = std::min(chunk, U(seeds.size() - k));
            GPU(cudaMemcpy(tmp, seeds.data() + k, sizeof(Seed) * n, cudaMemcpyHostToDevice));
#define CONTINUE(nsteps)                                                                           \
    case nsteps:                                                                                   \
        continueAfter<nsteps><<<(n + 127) / 128, 128>>>(t, a, tmp, n, d);                          \
        break;
            switch (top - d) {
                CONTINUE(1)
                CONTINUE(2) CONTINUE(3) CONTINUE(4) CONTINUE(5) CONTINUE(6) CONTINUE(7)
                    CONTINUE(8) default : OK(false);
            }
#undef CONTINUE
            GPU(cudaGetLastError());
            GPU(cudaDeviceSynchronize());
        }
        std::vector<Seed>().swap(seeds);
    }
    GPU(cudaFree(tmp));
}
