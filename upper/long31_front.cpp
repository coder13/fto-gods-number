// Materialize a slice of the exact normalized 22-turn misses of a long
// shape. Keep every selected edge offset, group in increasing (v,c) order,
// and write a standard BRF1 frontier including the empty groups.
// Full ranges can be partitioned at arbitrary key boundaries.
#define LONG31_LIBRARY
#include "normalize_long.cpp"

namespace {
constexpr U maxOffsets = 16;
using Bucket = std::array<std::vector<uint16_t>,maxOffsets>;
void frontier(const Probe &a, const Masks &bits, const std::vector<Counts> &counts, U s,
              U lo, U hi, const char *path, const std::set<U> &labels) {
    Group g(a,s);
    Bits selected = 0;
    U id[81]{}, n = 0;
    std::set<U> found;
    for (U e = 0; e < 81; ++e) {
        U j = a.t[TABLE + 82*s + 1 + e];
        if (labels.count(j)) {
            selected |= Bits(1) << e;
            id[e] = n++;
            found.insert(j);
        }
    }
    check(n && n <= maxOffsets && found == labels);
    std::vector<Orbit> work;
    std::vector<bool> visited(hi-lo);
    W covered = 0;
    for (U v = lo; v < hi; ++v) {
        if (visited[v-lo]) continue;
        Orbit o(a,g,v);
        bool live = true;
        for (U i = 0; i < o.size; ++i) {
            U u = o.key[i];
            check(counts[s*M+u].n <= H);
            live &= counts[s*M+u].n != 0;
            if (lo <= u && u < hi) {
                check(!visited[u-lo]);
                visited[u-lo] = true;
                ++covered;
            }
        }
        // If a normalization has no missing shifts, all the other
        // members are fully solvable too. This uses the audited count file.
        if (live) work.push_back(o);
    }
    check(covered == hi-lo);
    std::vector<Bucket> rows(hi-lo);
    W total = 0, probes = 0;
#pragma omp parallel reduction(+ : total, probes)
    {
        std::vector<Bits> store(C * g.ways.size());
#pragma omp for schedule(dynamic,8)
        for (U i=0; i<work.size(); ++i) {
            const auto &o = work[i];
            for (U h=0; h<o.size; ++h) {
                U k = s*M+o.key[h], raw = 0;
                for (U c=0; c<C; ++c) {
                    Bits m = bits.missing(a,k,c,22);
                    store[h*C+c] = m;
                    raw += count(m);
                }
                check(raw == counts[k].n);
            }
            for (U h=0; h<o.size; ++h) {
                U v = o.key[h];
                if (v < lo || v >= hi) continue;
                auto &dest = rows[v-lo];
                for (U c=0; c<C; ++c) {
                    Bits m = selected & store[h*C+c];
                    for (U t=1; t<g.ways.size() && m; ++t) {
                        const auto &way = g.ways[t];
                        U c1 = a.sym[24*c+way.g];
                        m &= way.transform(store[o.at[h][t]*C+c1]);
                    }
                    if (c % 1531 == 0) {
                        for (Bits test=selected; test; test &= test-1) {
                            U e = first(test);
                            check(a.hit({g.pattern[e],c,a.bMap[v]},22,probes) != bool(m>>e & 1));
                        }
                    }
                    for (; m; m &= m-1) {
                        dest[id[first(m)]].push_back(c);
                        ++total;
                    }
                }
            }
        }
    }
    check(total <= ~0u);
    FILE *out = std::fopen(path,"wbx");
    U head[] = {0x31465242,s,lo,hi,22,U(total)};
    check(out && fwrite(head,4,6,out)==6);
    std::vector<Pair> buf;
    std::array<W,27> sums{};
    W written = 0;
    for (U e=0; e<81; ++e) {
        U m = 0;
        bool keep = (selected>>e)&1;
        if (keep)
            for (const auto &item: rows) m += item[id[e]].size();
        U entry[] = {g.pattern[e],m};
        check(fwrite(entry,4,2,out)==2);
        if (!keep) continue;
        sums[a.t[TABLE+82*s+1+e]] += m;
        auto flush = [&]() {
            if (buf.empty()) return;
            check(fwrite(buf.data(),sizeof(Pair),buf.size(),out)==buf.size());
            written += buf.size();
            buf.clear();
        };
        for (U v=lo; v<hi; ++v) {
            for (U c : rows[v-lo][id[e]]) buf.push_back({a.bMap[v],c});
            if (buf.size() >= 65536) flush();
        }
        flush();
    }
    check(!fclose(out) && written==total);
    std::cout << "shape " << s << " keys " << lo << ' ' << hi << " rows " << total
              << " offsets " << n << " scalar " << probes;
    for (U j: labels) std::cout << " label " << j << ' ' << sums[j];
    std::cout << std::endl;
}
} // namespace

int main(int argc, char **argv) {
    if (argc < 8) {
        std::cerr << "long31_front words.bin counts22.bin shape firstKey endKey output.brf label ...\n";
        return 2;
    }
    U s=std::stoul(argv[3]), lo=std::stoul(argv[4]), hi=std::stoul(argv[5]);
    check(s<27 && lo<hi && hi<=M);
    std::set<U> labels;
    for (int i=7; i<argc; ++i) {
        U j=std::stoul(argv[i]);
        check(j>=11 && j<27 && j!=19 && labels.insert(j).second);
    }
    Probe a(argv[1],false);
    Masks bits(a);
    std::vector<Counts> counts(N);
    In file(argv[2]);
    file.read(counts.data(),N);
    file.end();
    frontier(a,bits,counts,s,lo,hi,argv[6],labels);
}
