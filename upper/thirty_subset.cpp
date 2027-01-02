// Filter the sorted, requested ORW1 keys in one sequential pass.
// Omitted lists are empty. Use on a little-endian machine.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>

int main(int argc, char **argv) {
    assert(argc == 3);
    std::ifstream words(argv[1], std::ios::binary), keys(argv[2]);
    std::array<uint32_t, 4> header;
    words.read(reinterpret_cast<char *>(header.data()), 16);
    assert(words && header[0] == 0x3157524f && header[1] == 9979200 &&
           header[2] == 96 && header[3] == 16);
    std::cout.write(reinterpret_cast<char *>(header.data()), 16);
    uint32_t next;
    keys >> next;
    assert(keys && next < header[1]);
    uint32_t entries = 0;
    for (uint32_t i = 0; i < header[1]; ++i) {
        uint32_t n;
        words.read(reinterpret_cast<char *>(&n), 4);
        assert(words && n <= 96);
        char data[96 * 12];
        words.read(data, n * 12);
        assert(words);
        if (i == next) {
            entries += n;
            if (keys >> next) {
                assert(next > i && next < header[1]);
            } else {
                assert(keys.eof());
                next = header[1];
            }
        } else {
            n = 0;
        }
        std::cout.write(reinterpret_cast<char *>(&n), 4);
        std::cout.write(data, n * 12);
    }
    std::cout.flush();
    assert(std::cout && words.peek() == EOF && next == header[1]);
    std::cerr << "entries " << entries << "\n";
}
