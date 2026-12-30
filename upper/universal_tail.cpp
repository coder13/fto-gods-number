// Exact MITM over all 60 labeled sites, with a free final rotation.
// From the repository root, use universal_tail.py to prepare the input, then run
//   c++ -O3 -std=c++17 upper/universal_tail.cpp -o data/upper/universal_tail
//   gtimeout 180 data/upper/universal_tail data/upper/universal_tail.dat 5
// Pass depth 6 for the tail-plus-B inputs.
#include <algorithm>
#include <string>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

using Perm = std::array<uint8_t, 60>;
using Sample = std::array<uint8_t, 8>;
// The sample filters joins. A candidate must still match all 60 sites.
constexpr Sample sites{0, 16, 24, 29, 33, 36, 46, 54};
constexpr size_t capacity = 1 << 21;

std::array<Perm, 16> moves, reverse_moves;
std::array<Perm, 12> rotations, reverse_rotations;
std::array<int, 60> normalizer;
Perm identity, target;
std::vector<uint64_t> keys(capacity);
std::vector<uint32_t> words(capacity);
std::vector<bool> filter(1 << 25);
bool found;
uint64_t tested;

Perm product(const Perm &a, const Perm &b) {
    Perm out;
    for (int i = 0; i < 60; ++i)
        out[i] = a[b[i]];
    return out;
}

Perm inverse(const Perm &a) {
    Perm out;
    for (int i = 0; i < 60; ++i)
        out[a[i]] = i;
    return out;
}

Perm evaluate(uint32_t word) {
    Perm p = identity;
    std::array<int, 8> sequence;
    int n = 0;
    for (; word > 1; word >>= 4)
        sequence[n++] = word & 15;
    while (n > 0)
        p = product(p, moves[sequence[--n]]);
    return p;
}

uint32_t conjugated_inverse(uint32_t word, int rot) {
    uint32_t out = 1;
    for (; word > 1; word >>= 4) {
        auto step =
            product(rotations[rot], product(reverse_moves[word & 15], reverse_rotations[rot]));
        int m = 0;
        while (m < 16 && step != moves[m])
            ++m;
        assert(m < 16);
        out = (out << 4) | m;
    }
    return out;
}

size_t hash(uint64_t key) {
    key ^= key >> 27;
    key *= 0x3c79ac492ba7b653ULL;
    key ^= key >> 33;
    return key;
}

Sample sample(const Perm &inverse_p) {
    Sample out;
    for (int i = 0; i < 8; ++i)
        out[i] = inverse_p[sites[i]];
    return out;
}

void join(uint32_t prefix, uint32_t suffix) {
    auto u = evaluate(prefix);
    // The second DFS visits W from T. If U R = T W, then
    // T = U (R W^-1 R^-1) R, and conjugation preserves face-turn length.
    auto tw = product(target, evaluate(suffix));
    for (int r = 0; r < 12; ++r) {
        if (product(u, rotations[r]) != tw)
            continue;
        uint32_t rest = conjugated_inverse(suffix, r);
        assert(product(product(u, evaluate(rest)), rotations[r]) == target);
        std::cout << " witness " << std::hex << prefix << ' ' << rest << std::dec << " rot " << r
                  << std::flush;
        found = true;
        return;
    }
}

template <bool build> void search(const Sample &sample, uint32_t word, int depth, int prev) {
    ++tested;
    // Right multiplication by a rotation acts on the sampled inverse images.
    // Site 0 chooses the unique rotation taking it to its current inverse image.
    const auto &canon = reverse_rotations[normalizer[sample[0]]];
    uint64_t key = 0;
    for (const auto point : sample)
        key = (key << 6) | canon[point];
    const size_t h = hash(key);
    const size_t bit = h & ((1 << 25) - 1);
    if (build) {
        filter[bit] = true;
        size_t i = h & (capacity - 1);
        while (words[i])
            i = (i + 1) & (capacity - 1);
        words[i] = word;
        keys[i] = key;
    } else if (filter[bit]) {
        for (size_t i = h & (capacity - 1); words[i]; i = (i + 1) & (capacity - 1)) {
            if (keys[i] == key)
                join(words[i], word);
            if (found)
                return;
        }
    }
    if (!depth)
        return;
    for (int m = 0; m < 16; ++m) {
        // Two consecutive turns of the same face combine or cancel.
        if ((m & 7) == prev)
            continue;
        Sample next;
        for (int j = 0; j < 8; ++j)
            next[j] = reverse_moves[m][sample[j]];
        search<build>(next, (word << 4) | m, depth - 1, m & 7);
        if (found)
            return;
    }
}

int main(int argc, char **argv) {
    if (argc != 3 || (std::string(argv[2]) != "5" && std::string(argv[2]) != "6"))
        return 2;
    const int depth = std::stoi(argv[2]);
    std::ifstream file(argv[1], std::ios::binary);
    if (!file)
        return 2;
    for (int i = 0; i < 60; ++i)
        identity[i] = i;
    auto read = [&](Perm &p) {
        if (!file.read(reinterpret_cast<char *>(p.data()), 60)) {
            if (file.eof() && !file.gcount())
                return false;
            std::cerr << "Failed to read a complete permutation\n";
            std::exit(2);
        }
        Perm sorted = p;
        std::sort(sorted.begin(), sorted.end());
        if (sorted != identity)
            std::exit(2);
        return true;
    };
    for (int i = 0; i < 16; ++i) {
        if (!read(moves[i]))
            return 2;
        reverse_moves[i] = inverse(moves[i]);
    }
    normalizer.fill(-1);
    for (int i = 0; i < 12; ++i) {
        if (!read(rotations[i]))
            return 2;
        reverse_rotations[i] = inverse(rotations[i]);
        int point = rotations[i][sites[0]];
        assert(normalizer[point] == -1);
        normalizer[point] = i;
    }
    for (const auto &m : moves) {
        for (int i = 0; i < 60; ++i)
            assert((normalizer[i] == -1) == (normalizer[m[i]] == -1));
    }
    search<true>(sample(identity), 1, 5, -1);
    std::cout << "built " << tested << '\n' << std::flush;
    int count = 0;
    int hits = 0;
    while (read(target)) {
        found = false;
        tested = 0;
        std::cout << "target " << count++ << std::flush;
        search<false>(sample(inverse(target)), 1, depth, -1);
        if (!found && tested != (depth == 5 ? 661937 : 9267121))
            return 2;
        hits += found;
        std::cout << " tested " << tested << '\n' << std::flush;
    }
    if (!count)
        return 2;
    std::cout << "targets " << count << " hits " << hits << '\n';
}
