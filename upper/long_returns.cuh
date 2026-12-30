constexpr U CODE = WORDS + 2 * 4708368, LIFT = CODE + Q, OFF = LIFT + 81 * Q, JUMPS = OFF + 461;
void loadLong(std::vector<U> &host) {
    OK(host.size() == CODE);
#ifdef EIGHT
    constexpr U limit = 8;
    FILE *file = fopen("eight-jumps.bin", "rb");
#else
    constexpr U limit = 7;
    FILE *file = fopen("long-jumps.bin", "rb");
#endif
    U header[2];
    OK(file && fread(header, 4, 2, file) == 2 && header[0] == 0x46544f30 + limit);
    OK(header[1] == (limit == 7 ? 1985592u : 13949376u));
    host.resize(JUMPS + 2 * header[1]);
    U words = host.size() - CODE;
    OK(fread(host.data() + CODE, 4, words, file) == words && fgetc(file) == EOF && !fclose(file));
    for (U q = 0; q < Q; q++) {
        U v = host[CODE + q];
        OK((v >> 8) < 460 && (v & 255) < 81);
        for (U e = 0; e < 81; e++)
            OK(host[LIFT + 81 * q + e] < Q);
    }
    OK(host[OFF] == 0 && host[OFF + 460] == header[1]);
    for (U r = 0; r < 460; r++) {
        U a = host[OFF + r], b = host[OFF + r + 1], last = 6;
        OK(a <= b && b <= header[1]);
        for (U i = a; i < b; i++) {
            U h = host[JUMPS + 2 * i], len = h >> 16, w = host[JUMPS + 2 * i + 1];
            OK((h & 65535) < Q && len >= last && len <= limit && (len == 8 || !(w >> (4 * len))));
            OK((host[1] >> (w & 15) & 1) && (host[1] >> (w >> (4 * (len - 1))) & 1));
            last = len;
        }
    }
}
