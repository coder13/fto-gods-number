// At least one excursion after the depth-eight split. Continue normally
// after it. Earlier, repeated, and longer excursions remain independent options.
template <int Rem>
__device__ __forceinline__ void late(const U *t, Lookup a, Pos x, U d, Word raw) {
#ifdef LONG_RETURN
    if constexpr (Rem >= 6) {
        U code = t[CODE + x.q], row = code >> 8, e = code & 255;
        for (U i = t[OFF + row]; i < t[OFF + row + 1]; ++i) {
            U h = t[JUMPS + 2 * i], cost = h >> 16;
            if (cost > Rem)
                break;
            U word = t[JUMPS + 2 * i + 1];
            if (!canStart(t, x, word & 15))
                continue;
            U dst = t[LIFT + 81 * (h & 65535) + e];
            auto y = applyJump(t, x, {cost, dst, word});
            Word w = raw | (Word(word) << (4 * d));
            tryHit(t, a, y, d + cost, w);
            if constexpr (Rem > 6)
                if (cost == 6)
                    visit<Rem - 6>(t, a, y, d + 6, w);
            if constexpr (Rem > 7)
                if (cost == 7)
                    visit<Rem - 7>(t, a, y, d + 7, w);
        }
    }
#else
    for (U i = t[INDEX + x.q]; i < t[INDEX + x.q + 1]; ++i) {
        auto j = jump(t, i);
        if (j.cost > Rem)
            break;
        if (!canStart(t, x, j.word & 15))
            continue;
        auto y = applyJump(t, x, j);
        Word w = raw | (Word(j.word) << (4 * d));
        tryHit(t, a, y, d + j.cost, w);
        if constexpr (Rem > 3)
            if (j.cost == 3)
                visit<Rem - 3>(t, a, y, d + 3, w);
        if constexpr (Rem > 4)
            if (j.cost == 4)
                visit<Rem - 4>(t, a, y, d + 4, w);
        if constexpr (Rem > 5)
            if (j.cost == 5)
                visit<Rem - 5>(t, a, y, d + 5, w);
    }
#endif
#if defined(MIDDLE_RETURN)
    if constexpr (Rem > 6)
        if (d >= CUT - 1)
            return;
#endif
#ifdef LONG_RETURN
    if constexpr (Rem > 6)
#else
    if constexpr (Rem > 3)
#endif
        for (U s = pick(t, x); s; s &= s - 1) {
            U m = lowBit(s), dst = t[PAT + 58 * x.q + 42 + m];
            late<Rem - 1>(t, a, moveTo(t, x, m, dst), d + 1, raw | (Word(m) << (4 * d)));
        }
}
