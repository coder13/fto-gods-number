// Factor each starting pattern into its representative, a symmetry of
// solved and a cyclic edge renaming. Only the symmetry changes move names.
static_assert(ORBIT_LEN >= 7 && ORBIT_LEN <= 10);
constexpr U CODE = WORDS + 2 * 4708368, LIFT = CODE + Q, IMAGE = LIFT + 81 * Q,
            RENAME = IMAGE + 24 * Q, OFF = RENAME + 24 * 256, JUMPS = OFF + 28;

HD U longRow(U code) { return code >> 16; }
HD Jump liftedJump(const U *t, U code, U i) {
    U h = t[JUMPS + 2 * i], w = t[JUMPS + 2 * i + 1], len = (h >> 16) & 15;
    U s = (code >> 8) & 255;
    U a = t[IMAGE + 24 * (h & 65535) + s];
    U q = t[LIFT + 81 * a + (code & 255)];
    const U *map = t + RENAME + 256 * s;
    U z = map[w & 255] | (map[(w >> 8) & 255] << 8) | (map[(w >> 16) & 255] << 16) |
          (map[w >> 24] << 24);
#if ORBIT_LEN >= 9
    W full = W(z) | (W(map[h >> 20]) << 32);
    return {len, q, full};
#else
    return {len, q, z};
#endif
}

void loadLong(std::vector<U> &host) {
    OK(host.size() == CODE);
    std::string path = "orbit-jumps" + std::to_string(ORBIT_LEN) + ".bin";
    FILE *file = fopen(path.c_str(), "rb");
    U h[3];
    OK(file && fread(h, 4, 3, file) == 3 && h[0] == 0x51465430 + ORBIT_LEN &&
       h[1] >= 110999 && h[1] < 100000000 && h[2] == 27);
    host.resize(JUMPS + 2 * h[1]);
    OK(fread(host.data() + CODE, 4, host.size() - CODE, file) == host.size() - CODE);
    OK(fgetc(file) == EOF && !fclose(file));
    std::array<U, 27> mult = {};
    for (U q = 0; q < Q; ++q) {
        U code = host[CODE + q], r = longRow(code);
        OK(r < h[2] && ((code >> 8) & 255) < 24 && (code & 255) < 81);
        ++mult[r];
        for (U j = 0; j < 81; ++j)
            OK(host[LIFT + 81 * q + j] < Q);
        for (U j = 0; j < 24; ++j)
            OK(host[IMAGE + 24 * q + j] < Q);
    }
    for (U s = 0; s < 24; ++s)
        for (U b = 0; b < 256; ++b)
            OK(host[RENAME + 256 * s + b] ==
               host[3 + 16 * s + (b & 15)] + 16 * host[3 + 16 * s + (b >> 4)]);
    OK(!host[OFF] && host[OFF + 27] == h[1]);
    std::array<W, 11> counts = {};
    for (U r = 0; r < 27; ++r) {
        U a = host[OFF + r], b = host[OFF + r + 1], last = 6;
        OK(mult[r] && mult[r] % 81 == 0 && a <= b && b <= h[1]);
        for (U i = a; i < b; ++i) {
            U p = host[JUMPS + 2 * i], len = (p >> 16) & 15;
            W w = host[JUMPS + 2 * i + 1] | (W(p >> 20) << 32);
            OK((p & 65535) < Q && len >= last && len <= ORBIT_LEN && !(w >> (4 * len)));
            OK((host[1] >> (w & 15) & 1) && (host[1] >> (w >> (4 * (len - 1))) & 1));
            last = len;
            counts[len] += mult[r] / 81;
        }
    }
    OK(counts[6] == 270936 && counts[7] == 1714656);
    if (ORBIT_LEN >= 8)
        OK(counts[8] == 11963784);
    if (ORBIT_LEN >= 9)
        OK(counts[9] == 77131176);
    if (ORBIT_LEN == 10)
        OK(counts[10] == 541459536);
}
