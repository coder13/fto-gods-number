// Verify the cover.bin transition factors against the native Lean tables.
// c++ -std=c++17 -O3 -Wall -Wextra upper/check_actions.cpp -o data/upper/check-actions
// data/upper/check-actions data/upper/cover.bin
// Run from the repository root. This checks the factors, independent of Rust/CUDA.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <regex>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace {
using U = uint32_t;
template <size_t N> using Row = std::array<U, N>;
constexpr U classes = 1396, ranks = 369600, frames = 24, all = 4095;
constexpr U cl = 1 + classes, em = cl + 16 * classes, rel = em + 16 * ranks,
            pos = rel + frames * ranks, bit = pos + frames * ranks, ref = bit + frames * 16,
            end = ref + ranks;

// EdgeSites.site and EdgeSites.flat. Piece identities are native labels.
constexpr Row<12> sites{29, 31, 30, 28, 35, 34, 33, 32, 25, 27, 26, 24};
constexpr Row<12> pieces{32, 26, 24, 35, 25, 27, 31, 28, 33, 29, 30, 34};
constexpr Row<12> centre_sites{36, 37, 38, 39, 40, 41, 42, 43, 44, 51, 52, 53};

void require(bool ok, std::string_view what, U i = 0, U j = 0) {
    if (!ok)
        throw std::runtime_error(std::string(what) + " [" + std::to_string(i) + ", " +
                                 std::to_string(j) + "]");
}

U find(const Row<12> &r, U x) {
    const auto at = std::find(r.begin(), r.end(), x);
    require(at != r.end(), "site/piece outside orbit", x);
    return static_cast<U>(at - r.begin());
}

struct Literal {
    std::string hex;

    U field(size_t start, U count) const {
        const auto digit = [this](size_t n) -> U {
            if (n >= hex.size())
                return 0;
            const char c = hex[hex.size() - 1 - n];
            return c <= '9' ? c - '0' : c - 'a' + 10;
        };
        uint64_t v = 0;
        for (U i = 0; i < (count + start % 4 + 3) / 4; ++i)
            v |= uint64_t(digit(start / 4 + i)) << (4 * i);
        return static_cast<U>((v >> (start % 4)) & ((uint64_t(1) << count) - 1));
    }
};

std::vector<Literal> literals(const std::string &path) {
    std::ifstream file(path);
    require(file.good(), "cannot open " + path);
    std::vector<Literal> found;
    const std::regex hex("0x([0-9a-f]+)");
    for (std::string line; std::getline(file, line);) {
        const auto comment = line.find("--");
        if (comment != std::string::npos)
            line.resize(comment);
        std::smatch m;
        if (std::regex_search(line, m, hex))
            found.push_back({m[1]});
    }
    return found;
}

Row<60> bytes(const Literal &x) {
    Row<60> out{};
    for (U i = 0; i < 60; ++i)
        out[i] = x.field(8 * i, 8);
    return out;
}

struct Frame {
    Row<60> pull{}, rename{};

    static Frame identity() {
        Frame out;
        std::iota(out.pull.begin(), out.pull.end(), 0);
        out.rename = out.pull;
        return out;
    }

    bool operator==(const Frame &other) const {
        return pull == other.pull && rename == other.rename;
    }

    Frame inverse() const {
        Frame out;
        for (U i = 0; i < 60; ++i) {
            require(pull[i] < 60 && rename[i] < 60, "frame map outside native sites", i);
            out.pull[pull[i]] = i;
            out.rename[rename[i]] = i;
        }
        require(after(out) == identity() && out.after(*this) == identity(), "non-invertible frame");
        return out;
    }

    // This frame applied after inner.
    Frame after(const Frame &inner) const {
        Frame out;
        for (U i = 0; i < 60; ++i) {
            out.pull[i] = inner.pull[pull[i]];
            out.rename[i] = rename[inner.rename[i]];
        }
        return out;
    }
};

template <size_t N> U parity(const Row<N> &p) {
    U out = 0;
    for (U i = 0; i < N; ++i)
        for (U j = i + 1; j < N; ++j)
            out ^= p[i] > p[j];
    return out;
}

struct Positions {
    Row<12> pull{};
    Row<4096> image{}, flip{};

    Positions() = default;
    explicit Positions(const Row<60> &p) {
        Row<12> forward{};
        for (U i = 0; i < 12; ++i) {
            pull[i] = find(sites, p[sites[i]]);
            forward[pull[i]] = i;
        }
        auto sorted = pull;
        std::sort(sorted.begin(), sorted.end());
        for (U i = 0; i < 12; ++i)
            require(sorted[i] == i, "position bijection", i);
        for (U mask = 0; mask <= all; ++mask) {
            Row<3> dst{};
            U count = 0;
            for (U i = 0; i < 12; ++i) {
                if (!(mask & (1u << i)))
                    continue;
                image[mask] |= 1u << forward[i];
                if (count < 3)
                    dst[count] = forward[i];
                ++count;
            }
            if (count == 3)
                flip[mask] = parity(dst);
        }
    }
};

struct Labels {
    Row<12> rename{};
    Row<4> from{}, to{};
    U reversals = 0;

    Labels() = default;
    explicit Labels(const Row<60> &c) {
        for (U i = 0; i < 12; ++i)
            rename[i] = find(pieces, c[pieces[i]]);
        auto sorted = rename;
        std::sort(sorted.begin(), sorted.end());
        for (U i = 0; i < 12; ++i)
            require(sorted[i] == i, "piece bijection", i);
        for (U g = 0; g < 4; ++g) {
            Row<3> dst{rename[3 * g], rename[3 * g + 1], rename[3 * g + 2]};
            to[g] = dst[0] / 3;
            from[to[g]] = g;
            for (U x : dst)
                require(x / 3 == to[g], "label does not preserve a triple", g, x);
            reversals |= parity(dst) << to[g];
        }
    }

    U bits(U b) const {
        U out = reversals;
        for (U g = 0; g < 4; ++g)
            out ^= ((b >> g) & 1) << to[g];
        return out;
    }
};

struct Masks {
    std::vector<U> triples;
    Row<4096> colex{};
    std::vector<Row<4096>> compressed;
    std::vector<Row<4>> decoded;
    std::vector<U> reference;

    explicit Masks(const Literal &unshuffle) {
        for (U mask = 0; mask <= all; ++mask) {
            U count = 0;
            for (U bits = mask; bits; bits &= bits - 1)
                ++count;
            if (count != 3)
                continue;
            const U n = static_cast<U>(triples.size());
            colex[mask] = n;
            triples.push_back(mask);
            U picked = 0, rest = 3, sum = 0;
            for (U i = 0; i < 12; ++i) {
                const bool in = (mask >> i) & 1;
                require(unshuffle.field(64 * n + 4 * i, 4) == (in ? picked++ : rest++),
                        "Lean unshuffle pick", n, i);
                if (in)
                    sum += i;
            }
            require(unshuffle.field(64 * n + 48, 1) == ((sum - 3) & 1), "Lean unshuffle parity", n);
        }
        compressed.resize(triples.size());
        for (U t = 0; t < triples.size(); ++t) {
            for (U mask : triples) {
                U out = 0, k = 0;
                for (U i = 0; i < 12; ++i) {
                    if ((triples[t] >> i) & 1)
                        continue;
                    out |= ((mask >> i) & 1) << k++;
                }
                compressed[t][mask] = out;
            }
        }
        decoded.reserve(ranks);
        reference.reserve(ranks);
        for (U e = 0; e < ranks; ++e) {
            const U a = triples[e % 220], b = expand(triples[e / 220 % 84], all ^ a);
            const U d = expand(triples[e / (220 * 84)], all ^ a ^ b);
            const Row<4> ms{a, b, d, all ^ a ^ b ^ d};
            require(rank(a, b, d) == e, "multiset rank round trip", e);
            decoded.push_back(ms);
            Row<12> row{};
            for (U t = 0; t < 4; ++t) {
                U k = 0;
                for (U i = 0; i < 12; ++i)
                    if ((ms[t] >> i) & 1)
                        row[i] = 3 * t + k++;
            }
            // Lean EdgeNumber.last needs odd parity in piece-triple order.
            reference.push_back(1 ^ parity(row));
        }
    }

    static U expand(U mask, U available) {
        U out = 0, k = 0;
        for (U i = 0; i < 12; ++i)
            if ((available >> i) & 1)
                out |= ((mask >> k++) & 1) << i;
        return out;
    }

    U rank(U a, U b, U d) const {
        const U a0 = colex[a], b0 = compressed[a0][b];
        const U d0 = compressed[colex[b0]][compressed[a0][d]];
        return a0 + 220 * (colex[b0] + 84 * colex[d0]);
    }

    U moved(const Positions &p, const Row<4> &ms) const {
        const U e = rank(p.image[ms[0]], p.image[ms[1]], p.image[ms[2]]);
        U flip = 0;
        for (U t = 0; t < 4; ++t)
            flip |= p.flip[ms[t]] << t;
        return e | (flip << 20);
    }
};

} // namespace

#ifndef FTO_EDGE_CODEC_ONLY
namespace {
using Centre = Row<12>;

Centre centre_step(const Centre &s, const Row<60> &pull, const Row<60> &rename) {
    Centre out{};
    for (U i = 0; i < 12; ++i)
        out[i] = rename[s[find(centre_sites, pull[centre_sites[i]])]];
    return out;
}

uint64_t centre_key(const Centre &s) {
    uint64_t k = 0;
    for (U label : s) {
        require(36 <= label && label < 44, "centre label out of range", label);
        k = (k << 3) | (label - 36);
    }
    return k;
}

std::vector<U> read_cover(const char *path) {
    std::ifstream file(path, std::ios::binary);
    require(file.good(), "cannot open cover.bin");
    std::vector<U> out(end);
    std::array<unsigned char, 1 << 16> raw{};
    for (size_t first = 0; first < out.size();) {
        const size_t count = std::min(raw.size() / 4, out.size() - first);
        file.read(reinterpret_cast<char *>(raw.data()), 4 * count);
        require(file.good(), "truncated transition factors", static_cast<U>(first));
        for (size_t i = 0; i < count; ++i)
            out[first + i] = U(raw[4 * i]) | U(raw[4 * i + 1]) << 8 | U(raw[4 * i + 2]) << 16 |
                             U(raw[4 * i + 3]) << 24;
        first += count;
    }
    require(out[0] == 0x46544f32, "invalid magic");
    return out;
}

void check(const std::vector<U> &table) {
    const auto data = literals("lean/Fto/Data.lean");
    const auto gen_data = literals("lean/Fto/Generators.lean");
    const auto centre = literals("lean/Fto/CentreData.lean");
    const auto unshuffle = literals("lean/Fto/UnshuffleData.lean");
    require(data.size() == 29 && gen_data.size() == 24 && centre.size() == 5 &&
                unshuffle.size() == 1,
            "unexpected Lean table layout");

    std::array<Row<60>, 16> move{};
    for (U m = 0; m < move.size(); ++m)
        move[m] = bytes(data[1 + m]);
    std::array<Frame, 5> generators{};
    for (U g = 0; g < 5; ++g) {
        generators[g].pull = bytes(gen_data[g]);
        generators[g].rename = bytes(gen_data[6 + g]);
    }
    std::array<Frame, 288> words{};
    std::vector<Positions> word_positions;
    std::vector<Labels> word_labels;
    word_positions.reserve(words.size());
    word_labels.reserve(words.size());
    for (U a = 0; a < words.size(); ++a) {
        U word = centre[2].field(32 * a, 32), length = 0;
        auto frame = Frame::identity();
        while (word != 0) {
            require(++length <= 12, "centre witness exceeded Lean decoder length", a);
            frame = frame.after(generators[(word - 1) % 5]);
            word = (word - 1) / 5;
        }
        for (U i = 0; i < 12; ++i) {
            require(centre[3].field(80 * a + 4 * i, 4) ==
                        find(centre_sites, frame.pull[centre_sites[i]]),
                    "centre witness pullback", a, i);
        }
        for (U i = 0; i < 8; ++i) {
            require(36 + centre[3].field(80 * a + 4 * (12 + i), 4) == frame.rename[36 + i],
                    "centre witness relabel", a, i);
        }
        words[a] = frame;
        word_positions.emplace_back(frame.pull);
        word_labels.emplace_back(frame.rename);
    }
    require(std::find(words.begin(), words.end(), Frame::identity()) != words.end(),
            "no identity witness");
    for (U a = 0; a < words.size(); ++a) {
        require(std::find(words.begin(), words.begin() + a, words[a]) == words.begin() + a,
                "duplicate frame witness", a);
        for (U k = 0; k < generators.size(); ++k)
            require(std::find(words.begin(), words.end(), generators[k].after(words[a])) !=
                        words.end(),
                    "frame group not closed under generator", a, k);
    }
    std::vector<Centre> reps(classes);
    for (U c = 0; c < classes; ++c)
        for (U i = 0; i < 12; ++i)
            reps[c][i] = 36 + (4 + centre[0].field(96 * c + 8 * i, 8)) % 8;
    const auto initial = bytes(data[0]);
    for (U i = 0; i < 12; ++i)
        require(reps[0][i] == initial[centre_sites[i]], "solved centre representative", i);
    for (U m = 0; m < 16; ++m)
        for (U i = 0; i < 12; ++i)
            require(centre[4].field(48 * m + 4 * i, 4) ==
                        find(centre_sites, move[m][centre_sites[i]]),
                    "centre physical pullback", m, i);

    Row<12> solver_piece_order{};
    for (U i = 0; i < 12; ++i) {
        solver_piece_order[i] = find(sites, pieces[i]);
        if (i % 3 != 0)
            require(solver_piece_order[i - 1] < solver_piece_order[i],
                    "triple is not in solver piece order", i);
    }
    require(parity(solver_piece_order) == 1, "solver triple order must be odd");
    const Masks mset(unshuffle.front());
    std::array<Positions, frames> positions{};
    std::array<Labels, frames> labels{};
    for (U i = 0; i < frames; ++i) {
        bool found_pos = false, found_label = false;
        for (size_t a = 0; a < words.size(); ++a) {
            const auto &p = word_positions[a];
            const auto &l = word_labels[a];
            bool match_pos = true, match_label = true;
            for (U e = 0; e < 127; ++e) {
                const U q = (e * 31337) % ranks;
                const auto &ms = mset.decoded[q];
                match_pos &= table[pos + i * ranks + q] == mset.moved(p, ms);
                match_label &= table[rel + i * ranks + q] ==
                               mset.rank(ms[l.from[0]], ms[l.from[1]], ms[l.from[2]]);
            }
            if (match_pos) {
                require(!found_pos || positions[i].pull == p.pull, "ambiguous POS frame", i);
                positions[i] = p;
                found_pos = true;
            }
            if (match_label) {
                require(!found_label || labels[i].rename == l.rename, "ambiguous REL frame", i);
                labels[i] = l;
                found_label = true;
            }
        }
        require(found_pos && found_label, "no physical frame for factor", i);
        for (U j = 0; j < i; ++j) {
            require(positions[i].pull != positions[j].pull, "duplicate position factor", i, j);
            require(labels[i].rename != labels[j].rename, "duplicate relabel factor", i, j);
        }
    }

    // Internal face and wide turns match a physical turn followed by one
    // of the twelve solved orientations. Match candidate edge pullbacks on
    // samples here, then check the chosen rows exhaustively below.
    const auto identity = Frame::identity();
    std::array<Frame, 16> move_frame{};
    Row<16> move_index{}, move_rotation{};
    std::array<Positions, 16> internal_positions{};
    for (U m = 0; m < 16; ++m) {
        bool found = false;
        for (U n = 0; n < 16; ++n) {
            for (U r = 0; r < 12; ++r) {
                const Frame rotation{bytes(data[17 + r]), identity.rename};
                const Frame physical{move[n], identity.rename};
                const auto effective = rotation.after(physical);
                const Positions p(effective.pull);
                bool matches = true;
                for (U e = 0; e < 127 && matches; ++e) {
                    const U q = (e * 31337) % ranks;
                    matches = table[em + m * ranks + q] == mset.moved(p, mset.decoded[q]);
                }
                if (!matches)
                    continue;
                require(!found, "ambiguous physical turn and rotation", m);
                found = true;
                move_frame[m] = rotation;
                move_index[m] = n;
                move_rotation[m] = r;
                internal_positions[m] = p;
            }
        }
        require(found, "no physical turn for EM", m);
        for (U i = 0; i < m; ++i)
            require(move_index[i] != move_index[m], "repeated physical turn", m, i);
    }
    std::cout << "Internal move order as (physical move, rotation)";
    for (U m = 0; m < 16; ++m)
        std::cout << " (" << move_index[m] << ',' << move_rotation[m] << ')';
    std::cout << '\n';

    U same_witness = 0;
    for (U c = 0; c < classes; ++c) {
        for (U m = 0; m < 16; ++m) {
            const U n = move_index[m], code = centre[1].field(20 * (16 * c + n), 20);
            const U a = code >> 11, d = code & 2047;
            require(a < words.size() && d < classes, "invalid Lean transition", c, m);
            const U entry = table[cl + 16 * c + m], g = (entry >> 16) & 255, t = entry >> 24;
            require(g < frames && t < frames && (entry & 65535) == d,
                    "CL centre destination or frame index", c, m);
            const Frame *canonical = nullptr;
            for (size_t k = 0; k < words.size(); ++k) {
                if (word_positions[k].pull != positions[t].pull ||
                    word_labels[k].rename != labels[g].rename)
                    continue;
                require(canonical == nullptr, "ambiguous CL witness", c, m);
                canonical = &words[k];
            }
            require(canonical != nullptr, "missing CL witness", c, m);
            require(parity(positions[t].pull) == parity(labels[g].rename),
                    "frame changes edge parity", c, m);
            const auto effective = canonical->after(move_frame[m]);
            const auto moved = centre_step(reps[c], move[n], identity.rename);
            require(centre_step(moved, effective.pull, effective.rename) == reps[d],
                    "CL physical centre transition", c, m);
            require(centre_step(moved, words[a].pull, words[a].rename) == reps[d],
                    "CentreGraph physical centre transition", c, m);
            require(std::find(words.begin(), words.end(), effective) != words.end(),
                    "CL effective witness outside frame group", c, m);
            if (effective == words[a]) {
                ++same_witness;
            } else {
                const auto stabilizer = effective.after(words[a].inverse());
                require(std::find(words.begin(), words.end(), stabilizer) != words.end() &&
                            centre_step(reps[d], stabilizer.pull, stabilizer.rename) == reps[d],
                        "CL witness difference is not a centre stabilizer", c, m);
                std::cout << "Witness differs at centre " << c << ", Lean move " << n
                          << ", destination " << d << '\n';
            }
        }
    }
    std::cout << same_witness << " CL entries use the exact CentreGraph witness; "
              << 16 * classes - same_witness << " differ by a centre stabilizer\n";

    // Enumerate each representative's centre orbit using the 288 physical
    // words, then verify the disjoint-orbit partition and census weights.
    std::unordered_map<uint64_t, U> owners;
    owners.reserve(ranks);
    for (U c = 0; c < classes; ++c) {
        U weight = 0;
        for (const auto &frame : words) {
            const auto state = centre_step(reps[c], frame.pull, frame.rename);
            const auto inserted = owners.emplace(centre_key(state), c);
            require(inserted.first->second == c, "overlapping centre orbits", c);
            weight += inserted.second;
        }
        require(weight == table[1 + c], "centre orbit weight", c, weight);
    }
    require(owners.size() == ranks, "incomplete centre orbits");
    std::cout << "CL and CentreGraph verified for " << 16 * classes << " transitions, " << classes
              << " orbit weights and " << words.size() << " witnesses\n";

    for (U e = 0; e < ranks; ++e)
        require(table[ref + e] == mset.reference[e], "REF fourth reversal", e);
    for (U m = 0; m < 16; ++m) {
        const Positions &p = internal_positions[m];
        require(parity(p.pull) == 0, "physical move changes edge parity", m);
        for (U e = 0; e < ranks; ++e)
            require(table[em + m * ranks + e] == mset.moved(p, mset.decoded[e]), "EM rank/flip", m,
                    e);
    }
    for (U g = 0; g < frames; ++g) {
        const auto &l = labels[g];
        for (U b = 0; b < 16; ++b)
            require(table[bit + 16 * g + b] == l.bits(b), "BIT relabelling parity", g, b);
        for (U e = 0; e < ranks; ++e) {
            const auto &ms = mset.decoded[e];
            require(table[rel + g * ranks + e] ==
                        mset.rank(ms[l.from[0]], ms[l.from[1]], ms[l.from[2]]),
                    "REL rank", g, e);
        }
    }
    for (U t = 0; t < frames; ++t)
        for (U e = 0; e < ranks; ++e)
            require(table[pos + t * ranks + e] == mset.moved(positions[t], mset.decoded[e]),
                    "POS rank/flip", t, e);
    // The move and reposition flip masks are parities of the destination
    // order on each triple. Relabelling changes the triple number and XORs
    // the parity of the renamed pieces in triple order. All are independent
    // of cyclic offset, which is even. Thus the three tested factors compose
    // on every rank and set of reversals as in cover.cu's dest/bit.
    std::cout << "Verified all " << 16ull * ranks << " EM, " << 24ull * ranks << " REL, "
              << 24ull * ranks << " POS, " << 24 * 16 << " BIT and " << ranks << " REF entries\n";
}
} // namespace

int main(int argc, const char *argv[]) {
    if (argc != 2) {
        std::cerr << "Usage: check-actions path/to/cover.bin\n";
        return 2;
    }
    try {
        check(read_cover(argv[1]));
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
#endif // FTO_EDGE_CODEC_ONLY
