// Track the individual edge lifts admitting a shortest route to solver
// shape one or, optionally, all lifts of label eight. Run at the repository
// root, using audit_lift --shape-one and optionally --label-eight.
#define FTO_DESCENT_CODEC_ONLY
#include "native_descent.cpp"
#undef FTO_DESCENT_CODEC_ONLY
#include <chrono>
#include <map>
#include <memory>
#include <set>

namespace {
using W = uint64_t;
using Bits = __uint128_t;
using Pattern = std::array<uint8_t, 24>;
constexpr U powers[] = {1, 3, 9, 27};
constexpr U shortSet = 526334;
U pop(Bits v) { return __builtin_popcountll(W(v)) + __builtin_popcountll(W(v >> 64)); }
U first(Bits v) { return W(v) ? __builtin_ctzll(W(v)) : 64 + __builtin_ctzll(W(v >> 64)); }

// Lift h adds one of three cyclic offsets to each group, after the
// reversal bit has fixed the order of the last two members.
Pattern decode(U slot, U h, const Masks &masks, const Literal &centres) {
    U id = slot / 8, c = id / ranks, e = id % ranks;
    U b = complete(slot % 8, masks.reference[e]);
    Pattern out{};
    for (U i = 0; i < 12; ++i)
        out[12+i] = 36 + (4 + centres.field(96*c + 8*i, 8)) % 8;
    for (U g = 0; g < 4; ++g) {
        U k = 0;
        for (U s = masks.decoded[e][g]; s; s &= s-1) {
            U j = (h / powers[g] + k * (1 + (b >> g & 1))) % 3;
            out[sites[__builtin_ctz(s)] - 24] = pieces[3*g + j];
            ++k;
        }
    }
    return out;
}

Pattern act(const Frame &f, const Pattern &x) {
    Pattern y{};
    for (U i = 0; i < 12; ++i) {
        y[i] = f.rename[x[f.pull[24+i] - 24]];
        y[i+12] = f.rename[x[12+find(centre_sites, f.pull[centre_sites[i]])]];
    }
    return y;
}

std::array<Bits,27> goals(const char *path, const Masks &masks, const Literal &centres,
                         const std::array<Frame,288> &group, const std::vector<U> &seeds,
                         bool eight = false) {
    std::set<Pattern> patterns, seen;
    std::ifstream in(path, std::ios::binary);
    for (U i = 0; i < 7776; ++i) {
        Pattern x{};
        require(in.read(reinterpret_cast<char *>(x.data()), x.size()).good() &&
                    patterns.insert(x).second, "input patterns", i);
    }
    require(in.peek() == EOF, "pattern input size");
    std::array<Bits,27> result{};
    for (U i = 0; i < 27; ++i) {
        for (U j = 0; j < 81; ++j) {
            auto x = decode(seeds[i], j, masks, centres);
            bool hit = patterns.count(x);
            if (hit)
                result[i] |= Bits(1) << j;
            for (auto &f : group) {
                auto y = act(f, x);
                require(patterns.count(y) == hit, "seed invariance", i, j);
                if (hit)
                    seen.insert(y);
            }
        }
        U expected = eight ? (i == 8 ? 81 : 0) : (shortSet >> i & 1) * 3;
        require(pop(result[i]) == expected, "seed size", i, pop(result[i]));
        if (result[i]) {
            std::cout << "seed " << i << " lifts";
            for (Bits x = result[i]; x; x &= x-1)
                std::cout << " " << first(x);
            std::cout << std::endl;
        }
    }
    require(seen == patterns, "seed coverage");
    std::cout << "matched " << seen.size() << " patterns across 288 frames" << std::endl;
    return result;
}

// Compare every normalization's label with the frame orbit generated
// from the native slot. In particular the two numberings must agree
// before per-label costs can be used to select an entrance.
void matchLabels(const char *path, const Masks &masks, const Literal &centres,
                 const std::array<Frame,288> &group, const std::vector<U> &seeds) {
    std::map<Pattern,U> native;
    for (U i = 0; i < seeds.size(); ++i) {
        auto before = native.size();
        for (U e = 0; e < 81; ++e) {
            auto x = decode(seeds[i], e, masks, centres);
            for (auto &f : group)
                require(native.emplace(act(f,x),i).first->second == i, "label overlap", i);
        }
        std::cout << "label " << i << " patterns " << native.size() - before << '\n';
    }
    require(native.size() == 447120, "all frames");
    std::ifstream in(path, std::ios::binary);
    for (U i = 0; i < 447120; ++i) {
        Pattern x{};
        require(bool(in.read(reinterpret_cast<char *>(x.data()), x.size())), "tag record", i);
        auto it = native.find(x);
        require(it != native.end() && int(it->second) == in.get(), "solver label", i);
        native.erase(it);
    }
    require(native.empty() && in.peek() == EOF && in.eof(), "end of label map");
    std::cout << "matched 447120 labelled patterns across 288 frames" << std::endl;
}

// A line varies one of four edge trits freely. Every move on lifts
// permutes, optionally reverses, and translates the four coordinates.
// Therefore the pullback of a line is another line, among just 4*27.
using Byte = uint8_t;
// Use one extra code for the full fibre. Every lift action fixes it.
constexpr U lineCount = 109;
struct Lines {
    std::array<Bits, lineCount+1> bits{};
    Byte add[81][81]{}, signedShift[81][8]{};
    Lines() {
        U id = 0;
        for (U p : powers)
            for (U h = 0; h < 81; ++h)
                if (h / p % 3 == 0)
                    bits[++id] = (Bits(1) | (Bits(1) << p) | (Bits(1) << (2*p))) << h;
        bits[++id] = (Bits(1) << 81) - 1;
        require(id == lineCount, "line count");
        for (U h = 0; h < 81; ++h) {
            for (U j = 0; j < 81; ++j)
                for (U p : powers)
                    add[h][j] += p * ((h / p + j / p) % 3);
            for (U b = 0; b < 8; ++b)
                for (U t = 0; t < 4; ++t) {
                    U sign = 1 + ((complete(b, 0) >> t) & 1);
                    U p = powers[t];
                    signedShift[h][b] += p * ((sign * (h / p)) % 3);
                }
        }
    }
    U index(Bits b) const {
        auto i = std::find(bits.begin()+1, bits.end(), b);
        require(i != bits.end(), "not a coordinate line");
        return U(i - bits.begin());
    }
};

// When the first position of a sorted triple came from its kth site,
// the old lift equals the new lift (after undoing the label rename)
// minus k times the original orientation. Store the translation for
// lane zero at bits 22..28. Other lanes just change the corresponding signs.
struct LiftAction : Action {
    Byte pull[81][lineCount+1]{};
    Byte forward[81][81]{};
    U low(U e) const { return base[e] & ((1u<<22)-1); }
    U shift(const Lines &l, U e, U b) const { return l.signedShift[base[e] >> 22][b]; }
    void build(const Frame &f, const Masks &masks, const Lines &l) {
        init(f, masks);
        Positions p(f.pull);
        Labels name(f.rename);
        Row<12> back{};
        for (U i = 0; i < 12; ++i)
            back[name.rename[i]] = i % 3;
        Row<4096> origin{};
        for (U mask : masks.triples) {
            U original = p.pull[__builtin_ctz(p.image[mask])];
            require(mask & (1u << original), "site");
            origin[mask] = __builtin_popcount(mask & ((1u << original)-1));
        }
        for (U e = 0; e < ranks; ++e) {
            U h = 0;
            for (U t = 0; t < 4; ++t) {
                U sign = 1 + ((complete(0, masks.reference[e]) >> t) & 1);
                h += powers[t] * ((3 - sign * origin[masks.decoded[e][t]] % 3) % 3);
            }
            require(base[e] < (1u<<22), "base packing", e);
            base[e] |= h << 22;
        }
        Row<81> unname{};
        for (U h = 0; h < 81; ++h)
            for (U t = 0; t < 4; ++t)
                unname[h] += powers[t] * back[3*name.to[t] + h / powers[name.to[t]] % 3];
        for (U d = 0; d < 81; ++d) {
            for (U h = 0; h < 81; ++h)
                forward[d][l.add[d][unname[h]]] = h;
            for (U j = 1; j <= lineCount; ++j) {
                Bits x = 0;
                for (Bits b = l.bits[j]; b; b &= b-1)
                    x |= Bits(1) << l.add[d][unname[first(b)]];
                pull[d][j] = l.index(x);
            }
        }
    }
};

// Check the line arithmetic directly against the action on the twelve
// distinct pieces. Try every centre/move with every lift of one index,
// and each possible placement and ordering of each individual triple.
void checkMaps(const Masks &masks, const std::vector<Literal> &centre,
               const std::array<Frame,288> &group, const std::vector<Literal> &data,
               const LiftAction *moves, const LiftAction *frameset, const Lines &lines,
               bool includeFibre) {
    const U checked = includeFibre ? lineCount : lineCount-1;
    std::array<Row<4096>,4> witness{};
    for (U e = 0; e < ranks; ++e)
        for (U t = 0; t < 4; ++t)
            witness[t][masks.decoded[e][t]] = e;
    W full = 0, triples = 0;
    for (U c = 0; c < classes; ++c)
        for (U m = 0; m < 16; ++m) {
            U k = centre[1].field(20*(16*c+m),20), d = k & 2047, a = k >> 11;
            require(d < classes && a < 288, "centre action");
            const auto &f = frameset[a];
            auto turn = Frame{bytes(data[1+m]), Frame::identity().rename};
            auto action = group[a].after(turn);
            auto inverse = action.inverse();
            auto shift = [&](U e, U b) {
                U j = moves[m].low(e);
                return lines.add[moves[m].shift(lines,e,b)][f.shift(lines,j/8,(j%8)^b)];
            };
            U e = (c*3517 + m*983 + 1717) % ranks;
            U b = (c + m) % 8, x = 8*(ranks*c + e) + b;
            U j = moves[m].low(e) ^ b;
            U y = 8*ranks*d + (f.low(j/8) ^ f.delta[j%8]);
            std::array<Bits,81> back{};
            for (U h = 0; h < 81; ++h) {
                auto p = act(action, decode(x, h, masks, centre[0]));
                U target = 0;
                for (U t = 0; t < 4; ++t) {
                    U index = __builtin_ctz(masks.decoded[(y/8) % ranks][t]);
                    target += powers[t] * (find(pieces,p[sites[index]-24]) % 3);
                }
                require(p == decode(y, target, masks, centre[0]) && !back[target],
                        "labelled arc", c, m);
                require(f.forward[shift(e,b)][h] == target, "forward trit", c, m);
                back[target] = Bits(1) << h;
                ++full;
            }
            const Byte *map = f.pull[shift(e,b)];
            for (U r = 1; r <= checked; ++r) {
                Bits check = 0;
                for (Bits s = lines.bits[r]; s; s &= s-1)
                    check |= back[first(s)];
                require(check == lines.bits[map[r]], "line backtracking", c, m);
            }
            // For each triple, the observed translation of the first
            // moved piece must match the algebraic pullback at both
            // orientations. The other three triples can be arbitrary.
            for (U t = 0; t < 4; ++t)
                for (U mask : masks.triples) {
                    U rank = witness[t][mask];
                    require(masks.decoded[rank][t] == mask, "witness triple");
                    U start = 12, origin = 3, ord = 0;
                    for (U s = mask; s; s &= s-1, ++ord) {
                        U pos = find(sites, inverse.pull[sites[__builtin_ctz(s)]]);
                        if (pos < start) {
                            start = pos;
                            origin = ord;
                        }
                    }
                    for (U sign : {1u,2u}) {
                        U lane = t < 3 ? (sign-1) << t : ((sign-1) ^ masks.reference[rank]);
                        U q = shift(rank, lane) / powers[t] % 3;
                        for (U h = 0; h < 3; ++h) {
                            U raw = pieces[3*t + (h + sign*origin) % 3];
                            U image = action.rename[raw];
                            U old = find(pieces, inverse.rename[image]) % 3;
                            require((old+q)%3 == h, "trit pullback", c, m);
                            ++triples;
                        }
                    }
                }
        }
    std::cout << "verified " << full << " labelled moves, " << classes * 16 * checked
              << " line preimages and " << triples << " ordered triples" << std::endl;
}

struct Pack {
    U d, start;
    U level(U lane) const { return d >> (4*lane) & 15; }
    U index(U lane) const {
        U below = 0x88888888u & ~(d & ((d & 0x77777777u) + 0x77777777u));
        return start + __builtin_popcount(below & ((1u << (4*lane))-1));
    }
};
// Up to four lines inline. Longer lists live in the owning centre's
// arena for this depth, immutable throughout the following depth.
struct Union {
    Bits lines = 0;
    void merge(const Byte *map, U code, const std::vector<Byte> &spill) {
        if (code >> 31) {
            auto src = spill.data() + (code & 0x7fffffff);
            for (U i = 1; i <= src[0]; ++i)
                lines |= Bits(1) << map[src[i]];
        } else {
            do {
                lines |= Bits(1) << map[code & 255];
                code >>= 8;
            } while (code);
        }
    }
    Bits mask(const Lines &l) const {
        Bits out = 0;
        for (Bits x = lines; x; x &= x-1)
            out |= l.bits[first(x)];
        return out;
    }
    U pack(std::vector<Byte> &pool) const {
        if (lines >> lineCount) return lineCount;
        U n = pop(lines);
        if (n <= 4) {
            U code = 0;
            for (Bits x = lines; x; x &= x-1)
                code = (code << 8) | first(x);
            return code;
        }
        require(pool.size() < (1u<<31), "spill overflow");
        U code = U(pool.size()) | (1u<<31);
        pool.push_back(n);
        for (Bits x = lines; x; x &= x-1)
            pool.push_back(first(x));
        return code;
    }
};

std::string decimal(Bits x) {
    if (!x) return "0";
    std::string out;
    for (; x; x /= 10) out += char('0' + x % 10);
    std::reverse(out.begin(), out.end());
    return out;
}

// The checkerboard exchange acts on a full edge permutation, not on
// an arbitrarily chosen representative of its 81 cyclic lifts.
U swapEdge(U key, const Frame &swap, const Masks &m, const Literal &centre) {
    auto raw = decode(key/81, key%81, m, centre);
    Pattern moved{};
    Row<4> masks{}, head{};
    U h = 0, b = 0;
    for (U i = 0; i < 12; ++i) {
        U p = sites[i];
        U z = moved[p-24] = swap.rename[raw[swap.pull[p]-24]];
        U n = find(pieces,z), t = n/3;
        if (!masks[t]) {
            h += powers[t] * (head[t] = n%3);
        } else if (__builtin_popcount(masks[t]) == 1)
            b |= U((n%3+3-head[t])%3 == 2) << t;
        masks[t] |= 1u << i;
    }
    U q = m.rank(masks[0], masks[1], masks[2]);
    require(q < ranks && b == complete(b&7, m.reference[q]), "exchange parity");
    U x = 8*q+(b&7);
    auto check = decode(x,h,m,centre);
    require(std::equal(check.begin(), check.begin()+12, moved.begin()), "exchange codec");
    return x*81+h;
}

struct Join {
    struct Orbit {
        U size, rep, other;
        Row<5> count;
    };
    std::vector<Row<5>> byEdge;
    std::vector<U> id;
    std::vector<Orbit> orbits;
    std::vector<std::vector<U>> hits;
    explicit Join(bool enabled) : byEdge(enabled ? ranks * 8 : 0) {}
    void init(const Masks &m, const Literal &centre, const LiftAction *f, const Lines &l,
              U workers) {
        auto gen = literals("lean/Fto/Generators.lean");
        Frame swap{bytes(gen[5]),bytes(gen[11])};
        require(swap.after(swap) == Frame::identity(), "checkerboard involution");
        id.assign(8*ranks*81, ~0u);
        std::vector<U> cls(8*ranks, ~0u);
        std::vector<Row<5>> totals;
        W sum = 0;
        for (U x = 0; x < 8*ranks; ++x) {
            if (cls[x] != ~0u) continue;
            Row<5> count{};
            Row<288> cols{}, shifts{};
            U size = 0;
            for (U a = 0; a < 288; ++a) {
                U y = cols[a] = f[a].low(x/8) ^ f[a].delta[x%8];
                shifts[a] = f[a].shift(l,x/8,x%8);
                if (cls[y] == ~0u) {
                    cls[y] = totals.size();
                    ++size;
                    for (U j = 0; j < 5; ++j)
                        count[j] += byEdge[y][j];
                }
                require(cls[y] == totals.size(), "overlap in quotient");
            }
            for (auto &v : count) {
                require(v%size == 0, "centre mass");
                v /= size;
            }
            require(std::accumulate(count.begin(),count.end(),0u) == ranks, "all centres");
            totals.push_back(count);
            // The 81 lifts at a single representative intersect every
            // full orbit above this quotient orbit.
            for (U h = 0; h < 81; ++h) {
                if (id[x*81+h] != ~0u) continue;
                U tag = orbits.size(), n = 0;
                for (U a = 0; a < 288; ++a) {
                    auto &entry = id[81*cols[a]+f[a].forward[shifts[a]][h]];
                    if (entry == ~0u) {
                        entry = tag;
                        ++n;
                    }
                    require(entry == tag, "overlap in lift", tag);
                }
                require(n && 288%n == 0, "lift orbit size");
                orbits.push_back({n,x*81+h,0,count});
                sum += n;
            }
        }
        require(totals.size() == 10568 && sum == id.size(), "full partition");
        for (auto &o : orbits)
            o.other = id.at(swapEdge(o.rep,swap,m,centre));
        for (U i = 0; i < orbits.size(); ++i) {
            const auto &o = orbits[i];
            require(orbits.at(o.other).other == i && orbits[o.other].size == o.size, "orbit swap");
        }
        hits.assign(workers, std::vector<U>(orbits.size()));
        std::cout << "edge orbits " << totals.size() << " full " << orbits.size()
                  << " permutations " << sum << std::endl;
    }
    void report(W expected) const {
        std::vector<Row<6>> bins(orbits.size());
        W marked = 0;
        for (U i = 0; i < orbits.size(); ++i) {
            auto &a = bins[i];
            const auto &o = orbits[i];
            std::copy(o.count.begin(),o.count.end(),a.begin());
            W n = 0;
            for (auto &v : hits) n += v[i];
            require(n%o.size == 0 && n/o.size <= a[1], "solved orbit weight", i);
            a[5] = n/o.size;
            a[1] -= a[5];
            marked += n;
        }
        require(marked == expected, "covered lifts");
        std::array<std::array<Bits,6>,6> joint{};
        for (U i = 0; i < orbits.size(); ++i) {
            const auto &o = orbits[i];
            for (U j = 0; j < 6; ++j)
                for (U k = 0; k < 6; ++k)
                    joint[j][k] += Bits(o.size)*bins[i][j]*bins[o.other][k]*960;
        }
        Bits n = 0;
        for (U j = 0; j < 6; ++j) {
            std::cout << "joint " << j;
            for (U k = 0; k < 6; ++k) {
                require(joint[j][k] == joint[k][j], "joint symmetry");
                std::cout << " " << decimal(joint[j][k]);
                n += joint[j][k];
            }
            std::cout << std::endl;
        }
        require(n == Bits(ranks)*ranks*id.size()*960, "joint sum");
    }

    // A rank-nine projection with no short entrance has 81 lifts.
    // At a fixed full edge permutation the opposite centre count depends
    // only on that edge orbit. Sort WITHIN each projection, then add.
    void widths() const {
        std::array<Row<81>, 2> width;
        std::array<std::array<W, 81>, 2> totals{};
        W starts = 0;
        for (U e = 0; e < 8 * ranks; ++e) {
            U mult = orbits.at(id[81 * e]).count[2];
            starts += mult;
            for (U h = 0; h < 81; ++h) {
                const auto &o = orbits.at(id[81 * e + h]);
                require(o.count[2] == mult, "lift population", e, h);
                const auto &b = orbits[o.other].count;
                width[1][h] = b[3] + b[4];
                width[0][h] = b[2] + width[1][h];
            }
            for (U side = 0; side < 2; ++side) {
                auto &row = width[side];
                std::sort(row.begin(), row.end(), std::greater<U>());
                for (U h = 0; h < 81; ++h)
                    totals[side][h] += W(mult) * row[h];
            }
        }
        require(starts == 56215569576ULL, "long starts");
        for (U side = 0; side < 2; ++side) {
            std::cout << "widths " << side << " starts " << starts;
            Bits full = 0;
            for (W n : totals[side]) {
                std::cout << ' ' << n;
                full += n;
            }
            std::cout << " positions " << decimal(full * 960) << std::endl;
        }
    }
};

void survey(const char *ordinary, const char *shortPath, U workers, const Masks &masks,
            const std::vector<Literal> &centre, const std::array<Frame,288> &group,
            const std::vector<U> &seeds, const std::array<Bits,27> &initial, bool joint = false,
            bool widths = false) {
    require(workers >= 1 && workers <= 16, "worker count");
    auto start = std::chrono::steady_clock::now();
    Lines lines;
    auto data = literals("lean/Fto/Data.lean");
    auto moves = std::make_unique<LiftAction[]>(16);
    auto frameset = std::make_unique<LiftAction[]>(288);
    for (U m = 0; m < 16; ++m)
        moves[m].build({bytes(data[m+1]), Frame::identity().rename}, masks, lines);
    for (U i = 0; i < 288; ++i)
        frameset[i].build(group[i], masks, lines);
    if (!ordinary) {
        checkMaps(masks, centre, group, data, moves.get(), frameset.get(), lines,
                  pop(initial[8]) == 81);
        return;
    }
    std::unordered_map<W,U> owners;
    Row<classes> mult{};
    for (U c = 0; c < classes; ++c) {
        auto prototype = decode(c * ranks * 8, 0, masks, centre[0]);
        for (auto &f : group) {
            auto moved = act(f, prototype);
            W key = 0;
            for (U j = 12; j < 24; ++j)
                key = 8 * key + moved[j] - 36;
            auto [it, fresh] = owners.emplace(key, c);
            require(it->second == c, "overlap");
            mult[c] += fresh;
        }
    }
    require(owners.size() == ranks, "centre partition");
    // Only r=s need storage. If a move decreases both at a parent
    // with r=s, the child also has equal ranks. A shortest short
    // entrance at such a parent must decrease both at every step.
    std::vector<Pack> rows(widths ? 0 : size_t(classes) * ranks);
    std::ifstream rd(ordinary, std::ios::binary), sd(shortPath, std::ios::binary);
    std::vector<U> r(ranks), s(ranks);
    W size = 0;
    Join join(joint);
    Counts target{};
    for (U c = 0; c < classes; ++c) {
        require(rd.read(reinterpret_cast<char*>(r.data()), 4*ranks).good() &&
                    sd.read(reinterpret_cast<char*>(s.data()), 4*ranks).good(), "rank input");
        for (U e = 0; e < ranks; ++e) {
            Pack scratch{};
            auto &x = widths ? scratch : rows[c*ranks + e];
            x.start = size;
            for (U b = 0; b < 8; ++b) {
                U v = r[e] >> (4*b) & 15, w = s[e] >> (4*b) & 15;
                require(v <= w && w <= 11, "rank order");
                if (joint) {
                    U bin = v < 9 ? 0 : v == 9 ? (w == 9 ? 1 : 2) : w == 10 ? 3 : 4;
                    join.byEdge[8*e+b][bin] += mult[c];
                }
                x.d |= (v == w ? v : 15) << (4*b);
                if (v == w) {
                    target[v] += mult[c];
                    size += v < 9;
                }
            }
        }
    }
    require(rd.peek() == EOF && sd.peek() == EOF && size < 1200000000 &&
                target[0] == 2592 && target[9] == 507184574268ULL, "rank masses");
    if (widths) {
        require(joint, "widths require the edge join");
        join.init(masks,centre[0],frameset.get(),lines,workers);
        join.widths();
        return;
    }
    std::vector<U> code(size);
    for (U j = 0; j < 27; ++j)
        if (initial[j]) {
            U i = seeds[j];
            require(!rows[i/8].level(i%8), "short goal");
            code.at(rows[i/8].index(i%8)) = lines.index(initial[j]);
        }
    std::cout << "stored " << size << " masks below nine" << std::endl;
    if (joint)
        join.init(masks,centre[0],frameset.get(),lines,workers);
    using Pools = std::array<std::vector<Byte>, classes>;
    Pools previous;
    for (U level = 1; level <= 9; ++level) {
        Pools fresh;
        std::array<W,82> hist{};
        std::atomic<U> next(0);
        auto worker = [&](U thread) {
            std::array<W,82> local{};
            for (;;) {
                U c = next.fetch_add(1);
                if (c >= classes) break;
                struct Arc { const Pack *to; const LiftAction *frame; U target; };
                std::array<Arc,16> arcs;
                for (U m = 0; m < 16; ++m) {
                    U k = centre[1].field(20*(16*c+m),20), d = k & 2047, a = k >> 11;
                    require(d < classes && a < 288, "centre action");
                    arcs[m] = {rows.data()+d*ranks, &frameset[a], d};
                }
                for (U e = 0; e < ranks; ++e) {
                    const auto &x = rows[c*ranks + e];
                    U z = x.d ^ (level * 0x11111111u);
                    U live = ~(z | ((z & 0x77777777u)+0x77777777u)) & 0x88888888u;
                    if (!live) continue;
                    std::array<Union,8> out{};
                    for (U m = 0; m < 16; ++m) {
                        auto &a = arcs[m];
                        auto &f = *a.frame;
                        U j = moves[m].low(e), k = f.low(j/8) ^ f.delta[j%8];
                        const auto &y = a.to[k/8];
                        U v = y.d ^ ((level-1) * 0x11111111u);
                        if (!((v-0x11111111u) & ~v & 0x88888888u)) continue;
                        for (U l = live; l; l &= l-1) {
                            U b = __builtin_ctz(l) >> 2;
                            U lane = (k & 7) ^ f.delta[b];
                            if (y.level(lane) != level-1) continue;
                            U d = lines.add[moves[m].shift(lines,e,b)][f.shift(lines,j/8,(j%8)^b)];
                            U id = code[y.index(lane)];
                            require(id != 0, "absent child", level);
                            out[b].merge(f.pull[d], id, previous[a.target]);
                        }
                    }
                    for (U l = live; l; l &= l-1) {
                        U b = __builtin_ctz(l) >> 2;
                        auto &v = out[b];
                        require(v.lines && !(v.lines & 1), "empty lift union", level, c);
                        if (level < 9)
                            code[x.index(b)] = v.pack(fresh[c]);
                        Bits covered = v.mask(lines);
                        local[pop(covered)] += mult[c];
                        if (joint && level == 9) {
                            const U *ids = join.id.data() + (8*e+b)*81;
                            auto &hits = join.hits[thread];
                            for (Bits q = covered; q; q &= q-1)
                                hits[ids[first(q)]] += mult[c];
                        }
                    }
                }
            }
            return local;
        };
        std::vector<std::future<std::array<W,82>>> tasks;
        for (U i = 0; i < workers; ++i)
            tasks.push_back(std::async(std::launch::async, worker, i));
        for (auto &t : tasks) {
            auto local = t.get();
            for (U i = 0; i <= 81; ++i) hist[i] += local[i];
        }
        previous = std::move(fresh);
        W spill = 0, total = 0, covered = 0;
        for (auto &v : previous) spill += v.size();
        std::cout << "lifts " << level;
        for (U i = 0; i <= 81; ++i) {
            if (hist[i]) std::cout << " " << i << "=" << hist[i];
            total += hist[i];
            covered += hist[i] * i;
        }
        require(total == target[level] && covered >= 3 * total, "histogram mass", level);
        std::cout << "\nrank " << level << " projections " << total << " covered " << covered
                  << " of " << 81 * total << " spill " << spill << " elapsed "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()
                  << std::endl;
        if (joint && level == 9)
            join.report(covered);
    }
}
} // namespace

int main(int argc, char **argv) {
    const char *eight = nullptr;
    if (argc >= 4 && std::string(argv[argc-2]) == "--label-eight") {
        eight = argv[argc-1];
        argc -= 2;
    }
    bool audit = argc == 3 && std::string(argv[2]) == "--audit";
    bool checkLabels = argc == 3 && !eight && std::string(argv[1]) == "--all-labels";
    bool widths = argc == 4 && !eight && std::string(argv[1]) == "--widths";
    bool joint = argc == 6 && std::string(argv[5]) == "--join";
    require(argc == 2 || argc == 5 || audit || joint || checkLabels || widths,
            "shape_lifts shape-one.bin [--audit | ranks.bin short.bin threads [--join]] "
            "[--label-eight patterns.bin] | --all-labels map.bin | --widths ranks.bin short.bin");
    auto gen = literals("lean/Fto/Generators.lean"), centre = literals("lean/Fto/CentreData.lean");
    Masks masks(literals("lean/Fto/UnshuffleData.lean").front());
    std::array<Frame, 5> generators;
    for (U g = 0; g < 5; ++g)
        generators[g] = {bytes(gen[g]), bytes(gen[6 + g])};
    std::array<Frame, 288> group;
    for (U a = 0; a < group.size(); ++a) {
        auto f = Frame::identity();
        for (U w = centre[2].field(32 * a, 32); w; w = (w - 1) / 5)
            f = f.after(generators[(w - 1) % 5]);
        group[a] = f;
    }
    // The opposite class of a whole edge orbit can be read off its
    // representative only if exchange normalizes the full frame action.
    Frame exchange{bytes(gen[5]), bytes(gen[11])};
    require(exchange.after(exchange) == Frame::identity(), "exchange order");
    for (U a = 0; a < group.size(); ++a) {
        auto last = group.begin() + a;
        require(std::find(group.begin(), last, group[a]) == last, "duplicate frame");
        auto member = [&](const Frame &f) {
            return std::find(group.begin(), group.end(), f) != group.end();
        };
        require(member(exchange.after(group[a]).after(exchange)), "exchange conjugate", a);
        for (auto &g : generators)
            require(member(g.after(group[a])), "frame closure", a);
    }
    std::cout << "exchange normalizes 288 distinct frames" << std::endl;
    auto seeds = readSeeds();
    if (widths) {
        survey(argv[2], argv[3], 1, masks, centre, group, seeds, {}, true, true);
        return 0;
    }
    if (checkLabels) {
        matchLabels(argv[2], masks, centre[0], group, seeds);
        return 0;
    }
    auto initial = goals(argv[1], masks, centre[0], group, seeds);
    if (eight) {
        auto full = goals(eight, masks, centre[0], group, seeds, true);
        initial[8] |= full[8];
    }
    if (argc == 5 || joint)
        survey(argv[2], argv[3], std::stoul(argv[4]), masks, centre, group, seeds, initial, joint);
    if (audit)
        survey(nullptr, nullptr, 1, masks, centre, group, seeds, initial);
}
