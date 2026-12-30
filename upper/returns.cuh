// Optional one-excursion extension to long.cu. All return words start and
// end with B. Temporarily leaving the target changes neither the corner
// move table nor the update rule for B colours indexed by corner stickers.
#ifndef MULTI
#error "The excursion traversal requires MULTI"
#endif
static_assert(CUT == 8, "use the depth-eight prefix split for excursions");
static_assert(RETURNS == 1 || RETURNS == 2);
constexpr U INDEX = END + 24 * C, WORDS = INDEX + Q + 1;
struct Jump {
    U cost, q;
#if defined(ORBIT_LEN) && ORBIT_LEN == 9
    W word;
#else
    U word;
#endif
};
HD Jump jump(const U *t, U i) {
    U h = t[WORDS + 2 * i];
    return {h >> 16, h & 65535, t[WORDS + 2 * i + 1]};
}
HD bool canStart(const U *t, Pos x, U first) {
    // Row 0 has all 16 moves available, so this tests the adjacent-face
    // convention without rejecting the first move outside the domain.
#ifdef OPEN_JUMP
    // A different shortest spelling of the preceding A block may move
    // a commuting turn inside the excursion. The longer excursion need
    // not be in the jump table. Keep the spelling at this boundary.
    return t[PAT + 25 + x.last] >> first & 1;
#else
    return (t[PAT + 25 + x.last] & t[TREE + 2 * x.run + 1]) >> first & 1;
#endif
}
HD Pos applyJump(const U *t, Pos x, Jump j) {
    for (U l = 0; l < j.cost; l++) {
        U m = (j.word >> (4 * l)) & 15;
        x.run = 0;
        x = moveTo(t, x, m, j.q);
    }
    return x;
}
struct ReturnRow {
    uint16_t start, cost, q, padding;
    U word, high;
};
static_assert(sizeof(ReturnRow) == 16);
void loadReturns(std::vector<U> &t) {
    OK(t.size() == INDEX);
    std::vector<std::vector<Jump>> by(Q);
    for (int a = 0; a < RETURNS; a++) {
        FILE *f = fopen(a ? "far5.bin" : "near5.bin", "rb");
        OK(f);
        ReturnRow row;
        U count = 0;
        while (fread(&row, sizeof(row), 1, f) == 1) {
            OK(row.start < Q && row.q < Q && row.cost >= 3 && row.cost <= 5);
            OK(!row.high && !row.padding && (row.word >> (4 * row.cost)) == 0);
            OK(t[1] >> (row.word & 15) & 1);
            OK(t[1] >> (row.word >> (4 * (row.cost - 1))) & 1);
            by[row.start].push_back({row.cost, row.q, row.word});
            count++;
        }
        OK(!ferror(f) && feof(f) && ftell(f) == 16L * count && !fclose(f));
        OK(count == (a ? 4443984u : 264384u));
    }
    t.resize(WORDS);
    t.reserve(WORDS + 2 * 4708368);
    for (U q = 0; q < Q; q++) {
        t[INDEX + q] = (t.size() - WORDS) / 2;
        auto &v = by[q];
        std::sort(v.begin(), v.end(), [](Jump a, Jump b) {
            return a.cost != b.cost ? a.cost < b.cost : a.word < b.word;
        });
        for (auto j : v) {
            t.push_back(j.q | (j.cost << 16));
            t.push_back(j.word);
        }
    }
    t[INDEX + Q] = (t.size() - WORDS) / 2;
}
// Prefixes that took their excursion before the split may straddle it.
// Group those by true path cost and continue with ordinary steps only.
std::array<std::vector<Pos>, CUT + 5> crossed;
