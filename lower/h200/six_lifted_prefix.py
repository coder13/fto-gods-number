"""Check the early stopping variant of the lifted-shell census.

python3 -B lower/h200/six_lifted_prefix.py
Use --lean to print the definitions checked in Fto.Lower.MixedPrefix.
This counts candidate rows, with no tests on their payloads.
"""
import argparse
from itertools import product
from six_lifted_shell import AXES, G, K, conjugate, require

BLOCKS = [tuple(i for i in uv if i != 16) for a, b in AXES
          for uv in product((a, a+8, 16), (b, b+8, 16)) if uv != (16, 16)]


def table(p):
    turn = conjugate(p)
    return tuple(BLOCKS.index(tuple(sorted((turn[i] for i in w), key=lambda j: j % 8)))
                 for w in BLOCKS)


def words():
    gens = [table(p) for p, _ in G[3:7]]
    routes = {tuple(range(32)): ()}
    queue = list(routes)
    for u in queue:
        for j, g in enumerate(gens):
            z = tuple(g[i] for i in u)
            if z not in routes:
                routes[z] = routes[u]+(j,)
                queue.append(z)
    require(len(routes) == 48 and set(routes) == {table(p) for p, _ in K}, 'stabilizer')
    require(max(map(len, routes.values())) == 5, 'route length')
    return gens, routes


def literal(seq, bits):
    values = list(seq)
    require(all(0 <= x < (1 << bits) for x in values), 'packing')
    return hex(sum(x << (bits*j) for j, x in enumerate(values)))


def defs():
    gens, routes = words()
    first = sorted({min((p[a], p[b]) for p in routes)
                    for a in range(32) for b in range(32) if a//8 != b//8})
    require(len(first) == 18, 'first two blocks')

    def code(a, b):
        if a//8 == b//8:
            return 0
        route = min((p[a], p[b], len(w), w) for p, w in routes.items())[-1]
        return sum((1+x) << (2*j) for j, x in enumerate(route))

    print('def block : Block → List Move')
    for i, w in enumerate(BLOCKS):
        print(f"  | {i if i != 31 else '_'} => {list(w)}")
    bits = literal((g[i] for g in gens for i in range(32)), 5)
    print(f'def movesTable : Nat := {bits}')
    bits = literal((code(a,b) for a in range(32) for b in range(32)), 11)
    print(f'def routes : Nat := {bits}')
    print(f'def starts : List (Block × Block) := {first}')


def stats():
    _, routes = words()
    suffix = [1, 12]
    for _ in range(6):
        suffix.append(12*(suffix[-1]+suffix[-2]))

    def count(prev, gs, d, depth):
        if not d or not depth or len(gs) == 1:
            return 1, suffix[d]
        total = cases = 0
        for i, w in enumerate(BLOCKS):
            if i//8 == prev or len(w) > d or min(g[i] for g in gs) != i:
                continue
            sub = [g for g in gs if g[i] == i]
            a, b = count(i//8, sub, d-len(w), depth-1)
            cases += a
            total += b
        return cases, total

    for depth in range(1, 5):
        n, rows = count(-1, list(routes), 8, depth)
        print('max blocks', depth, 'prefixes', n, 'depth-eight rows', rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean', action='store_true')
    defs() if parser.parse_args().lean else stats()
