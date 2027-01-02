// Count normalized move words from weighted center projections to selected palettes.
// Inputs and output are described by seed_extension_capacity.py.
#include <array>
#include <cstdint>
#include <functional>
#include <iostream>
#include <string>
#include <vector>

using namespace std;
using U = uint64_t;
using Wide = unsigned __int128;
string decimal(Wide n) {
    if (!n) return "0";
    string s;
    while (n) { s += char('0' + n % 10); n /= 10; }
    return string(s.rbegin(), s.rend());
}
int main() {
    array<array<int,12>,16> moves{};
    for (auto &m : moves) for (int &x : m) if (!(cin >> x)) return 1;
    int nt; cin >> nt;
    vector<int> targets(nt); for (int &x : targets) cin >> x;
    int nh; cin >> nh;
    struct Entry { int code, budget; U count; };
    vector<Entry> source(nh);
    int maxd = 0;
    for (auto &e : source) { cin >> e.code >> e.budget >> e.count;
        if (e.budget > maxd) maxd = e.budget; }
    if (!cin || maxd > 15) return 2;
    // At most 16 choices initially and 14 thereafter. No DP cell can
    // exceed this all-words bound, which fits in an unsigned 64-bit integer.
    Wide word_bound=1, layer=16;
    for (int d=1; d<=maxd; ++d) { word_bound+=layer; layer*=14; }
    if (word_bound > UINT64_MAX) return 8;
    const int space = 1 << 24;
    vector<int> rank(space, -1), codes;
    for (int x=0; x<space; ++x) {
        int count[4] = {};
        for (int i=0; i<12; ++i) ++count[(x >> (2*i)) & 3];
        if (count[0]==3 && count[1]==3 && count[2]==3 && count[3]==3) {
            rank[x] = int(codes.size()); codes.push_back(x);
        }
    }
    if (codes.size() != 369600) return 3;
    const int n = int(codes.size());
    vector<array<int,16>> next(n);
    for (int i=0; i<n; ++i) for (int m=0; m<16; ++m) {
        int y=0;
        for (int j=0; j<12; ++j) y |= ((codes[i] >> (2*moves[m][j])) & 3) << (2*j);
        next[i][m]=rank[y]; if (next[i][m]<0) return 4;
    }
    vector<unsigned char> goal(n, 0);
    for (int x : targets) { if (rank[x]<0) return 5; goal[rank[x]]=1; }
    // Last-face index 8 means no previous move. Every turn has face m mod 8.
    vector<array<U,9>> prev(n), cur(n);
    for (int i=0; i<n; ++i) prev[i].fill(goal[i]);
    // Independent direct recursion checks both the empty word and the
    // previous-face convention on a deterministic set of small controls.
    function<U(int,int,int)> brute = [&](int i, int last, int d) -> U {
        U z=goal[i];
        if (d) for (int m=0; m<16; ++m)
            if (m%8 != last) z += brute(next[i][m], m%8, d-1);
        return z;
    };
    vector<Wide> sums(maxd+1, 0);
    for (int d=0; d<=maxd; ++d) {
        if (d<=3) {
            vector<int> controls = {0, 12345, n/2, n-1};
            for (int x : targets) controls.push_back(rank[x]);
            for (int i : controls) for (int last=0; last<9; ++last)
                if (prev[i][last] != brute(i,last,d)) return 7;
        }
        for (const auto &e : source) if (e.budget==d) {
            if (rank[e.code]<0) return 6;
            sums[d] += Wide(e.count) * prev[rank[e.code]][8];
        }
        if (d==maxd) break;
        for (int i=0; i<n; ++i) {
            array<U,8> q{}; U total=0;
            for (int f=0; f<8; ++f) {
                q[f]=prev[next[i][f]][f]+prev[next[i][f+8]][f]; total+=q[f];
            }
            cur[i][8]=goal[i]+total;
            for (int f=0; f<8; ++f) cur[i][f]=goal[i]+total-q[f];
        }
        prev.swap(cur);
    }
    Wide total=0;
    cout << "[";
    for (int d=0; d<=maxd; ++d) {
        if (d) cout << ",";
        cout << '"' << decimal(sums[d]) << '"'; total+=sums[d];
    }
    cout << "]\n" << decimal(total) << "\n";
}
