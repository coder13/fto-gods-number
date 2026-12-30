// Weighted hitting set on compatible pairs of endpoint masks. Run in results directory.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
using U = uint32_t;
using W = uint64_t;
const int cost[] = {12,  288, 288, 288, 288, 96, 288, 288, 96,  288, 288, 144, 288, 288,
                    288, 288, 288, 288, 144, 96, 36,  144, 144, 144, 288, 72,  72};
struct Orbit {
    U size;
    vector<U> adj;
    vector<pair<U, U>> rows;
};
vector<Orbit> o;
int pop(U m) { return __builtin_popcount(m); }
int total(U m) {
    int w = 0;
    for (; m; m &= m - 1)
        w += cost[__builtin_ctz(m)];
    return w;
}
void show(U s) {
    cout << "cost " << total(s) << " count " << pop(s) << " mask " << s << " targets";
    for (; s; s &= s - 1)
        cout << " " << __builtin_ctz(s);
    cout << endl;
}
void check(bool b) {
    if (!b)
        throw runtime_error("bad joint data");
}
set<U> clauses;
map<U,W> removed;
W visit(U choice, int limit) {
    vector<vector<pair<U, U>>> r(o.size());
    for (size_t i = 0; i < o.size(); ++i)
        for (auto [m, n] : o[i].rows)
            if (!(m & choice) && pop(m) <= limit)
                r[i].emplace_back(m, n);
    W miss = 0;
    map<U,W> found;
    for (size_t i = 0; i < o.size(); ++i)
        if (!r[i].empty())
            for (U j : o[i].adj)
                for (auto [a, b] : r[i])
                    for (auto [c, d] : r[j])
                        if (a | c) {
                            W weight = W(o[i].size) * 960 * b * d;
                            if (removed.count(a | c))
                                found[a | c] += weight;
                            else {
                                miss += weight;
                                clauses.insert(a | c);
                            }
                        }
    // At a partial cutoff subtracting a complete bucket is conservative.
    // In the final full pass the subtracted counts must all be present.
    for (auto [mask, count] : removed) {
        if (mask && !(mask & choice)) {
            auto n = found[mask];
            if (limit == 27)
                check(n >= count);
            if (n > count) {
                clauses.insert(mask);
                miss += n - count;
            }
        }
    }
    return miss;
}
vector<U> core;
void trim() {
    vector<U> a(clauses.begin(), clauses.end());
    sort(a.begin(), a.end(), [](U a, U b) { return pair(pop(a), a) < pair(pop(b), b); });
    core.clear();
    for (U m : a)
        if (none_of(core.begin(), core.end(), [=](U n) { return (m & n) == n; }))
            core.push_back(m);
    cout << "clauses " << clauses.size() << " core " << core.size() << endl;
}
U best;
int score;
bool unit;
void solveHitting(U s, U banned, int val) {
    if (val >= score)
        return;
    U pick = 0;
    int n = 28;
    for (U m : core)
        if (!(m & s)) {
            U z = m & ~banned;
            if (!z)
                return;
            if (pop(z) < n) {
                n = pop(z);
                pick = z;
                if (n == 1)
                    break;
            }
        }
    if (!pick) {
        best = s;
        score = val;
        return;
    }
    for (; pick; pick &= pick - 1) {
        U bit = pick & -pick;
        solveHitting(s | bit, banned, val + (unit ? 1 : cost[__builtin_ctz(bit)]));
        banned |= bit;
    }
}
// Lower bounds use only pairs where both masks have at most limit bits.
// Score promising selections exactly over the complete orbit data.
void frontier(int limit) {
    constexpr U N = 1u << 26;
    vector<W> a(N);
    vector<vector<pair<U, U>>> r(o.size());
    for (size_t i = 0; i < o.size(); ++i)
        for (auto [m, n] : o[i].rows)
            if (pop(m) <= limit)
                r[i].emplace_back(m >> 1, n);
    for (size_t i = 0; i < o.size(); ++i)
        if (!r[i].empty())
            for (U j : o[i].adj)
                for (auto [x, b] : r[i])
                    for (auto [y, d] : r[j])
                        if (x | y)
                            a[x | y] += W(o[i].size) * 960 * b * d;
    for (U k = 1; k < N; k *= 2)
        for (U i = 0; i < N; i += 2 * k)
            for (U j = i; j < i + k; j++)
                a[j + k] += a[j];
    vector<pair<W, U>> best(5509, {~W(0), 0});
    for (U i = 0; i < N; i++) {
        U s = ((N - 1) ^ i) << 1;
        int c = total(s);
        if (a[i] < best[c].first)
            best[c] = {a[i], s};
    }
    W bestExact = ~W(0), low = ~W(0);
    for (U i = 0; i <= 2448; i++) {
        auto [lower, choice] = best[i];
        if (lower >= low)
            continue;
        low = lower;
        if (i < 1300)
            continue;
        W exact = visit(choice, 27);
        if (exact < bestExact) {
            bestExact = exact;
            cout << "additional " << exact << " lower " << lower << " ";
            show(choice);
        }
    }
}

int main(int argc, char **argv) {
    ifstream f("joint.bin", ios::binary);
    auto get = [&]() {
        U x;
        f.read((char *)&x, 4);
        check(bool(f));
        return x;
    };
    o.resize(get());
    check(o.size() == 10568);
    for (auto &v : o) {
        v.size = get();
        U k = get();
        while (k--) {
            U m = get(), w = get();
            check(!(m & 1) && m < (1u << 27) && w);
            v.rows.emplace_back(m, w);
        }
        for (int i = 0; i < 81; i++) {
            U j = get();
            check(j < o.size());
            v.adj.push_back(j);
        }
    }
    check(f.peek() == EOF);
    if (argc == 2 && string(argv[1]) == "--removed") {
        ifstream file("removed.txt");
        W count, sum = 0;
        U m;
        while (file >> m >> count) {
            check(m < (1u << 27) && !(m & 1) && count && !removed.count(m));
            removed[m] = count;
            sum += count;
        }
        check(file.eof() && sum == 7476480 && removed.at(0) == 138240);
    } else if (argc == 2) {
        frontier(stoi(argv[1]));
        return 0;
    }
    visit(0, 9);
    for (unit = false;; unit = true) {
        while (true) {
            trim();
            score = 6000;
            solveHitting(0, 0, 0);
            show(best);
            auto n = visit(best, 27);
            cout << "additional uncovered " << n << endl;
            if (!n)
                break;
        }
        if (unit)
            break;
    }
    ofstream out(removed.empty() ? "joint-core.txt" : "remaining-core.txt");
    for (U m : core)
        out << m << "\n";
}
