"""Bounded exact decision-diagram experiment for the full colored move ball.

The diagram has four levels, one for each independently permuted site set.
This is a feasibility probe, not a depth-23 coverage algorithm.
"""
import argparse
from functools import cache
import json
from math import factorial
import resource
import time

from family_wave_mixed_incidence_verify import AS, BS
from model import corner_tree, moves, require, solved, step

PARTS = {"c": tuple(range(24)), "e": tuple(range(24, 36)),
         "a": tuple(AS), "b": tuple(BS)}


def run(depth, order, control):
    require(sorted(order) == sorted(PARTS) and 0 <= depth <= 5, "probe limits")
    parts = [PARTS[k] for k in order]
    require(sorted(i for part in parts for i in part) == list(range(60)), "partition")
    perms = [[[part.index(m[i]) for i in part] for part in parts] for m in moves]
    edge = tuple(range(24, 36))
    for m in moves:
        p = [m[i] - 24 for i in edge]
        require(sorted(p) == list(range(12)), "edge permutation")
        require(sum(p[i] > p[j] for i in range(12) for j in range(i+1, 12)) % 2 == 0,
                "even edge permutation")
    palette = factorial(12) // factorial(3)**4
    require(len(corner_tree()) == 11520 and palette == 369600, "factor sizes")
    # 14 + 28 + 19 + 19 = 80 bits. This is a possible rank layout,
    # not an implemented serializer.
    rank_bits = sum((n-1).bit_length() for n in (11520, factorial(12)//2, palette, palette))
    require(rank_bits == 80, "rank width")
    # Node 0 is empty and node 1 is the accepting terminal.
    nodes = [None, None]
    intern = {}

    def node(level, entries):
        if not entries:
            return 0
        key = (level, tuple(sorted(entries.items())))
        found = intern.get(key)
        if found is None:
            found = len(nodes)
            nodes.append(key)
            intern[key] = found
        return found

    @cache
    def union(a, b):
        if a == b or not b:
            return a
        if not a:
            return b
        require(a > 1 and b > 1, "terminal level")
        la, aa = nodes[a]
        lb, bb = nodes[b]
        require(la == lb, "level")
        entries = dict(aa)
        for k, v in bb:
            entries[k] = union(entries[k], v) if k in entries else v
        return node(la, entries)

    root = 1
    for level in reversed(range(4)):
        root = node(level, {bytes(solved[i] for i in parts[level]): root})

    def size_and_live(root):
        seen = set()
        levels = [0] * 4
        arcs = [0] * 4
        labels = [set() for _ in range(4)]

        @cache
        def size(i):
            if i < 2:
                return i
            level, entries = nodes[i]
            if i not in seen:
                seen.add(i)
                levels[level] += 1
                arcs[level] += len(entries)
                labels[level].update(value for value, _ in entries)
            return sum(size(child) for _, child in entries)

        total = size(root)
        symbols = [len(s) for s in labels]
        # Illustrative packed layout with 32-bit IDs and node offsets/counts.
        packed = (8 * sum(levels) + 8 * sum(arcs)
                  + sum(n * len(part) for n, part in zip(symbols, parts)))
        ranked_mdd = 8 * sum(levels) + 8 * sum(arcs)
        return total, levels, arcs, symbols, packed, ranked_mdd

    direct = {solved} if control else None
    result = []
    for d in range(1, depth + 1):
        started = time.monotonic()

        @cache
        def transform(i, m):
            if i < 2:
                return i
            level, entries = nodes[i]
            perm = perms[m][level]
            return node(level, {bytes(v[j] for j in perm): transform(child, m)
                                for v, child in entries})

        old = root
        for m in range(16):
            root = union(root, transform(old, m))
        count, levels, arcs, symbols, packed, ranked_mdd = size_and_live(root)
        if control:
            direct |= {step(s, m) for s in direct for m in moves}
            expected = {tuple(bytes(s[i] for i in part) for part in parts) for s in direct}

            def paths(i, prefix):
                if i == 1:
                    yield prefix
                elif i:
                    for value, child in nodes[i][1]:
                        yield from paths(child, prefix + (value,))

            require(set(paths(root, ())) == expected, "independent explicit ball")
            require(count == len(expected), "path count")
        result.append(dict(depth=d, states=count, live_nodes_by_level=levels,
                           live_arcs_by_level=arcs, live_symbols_by_level=symbols,
                           illustrative_packed_bytes=packed,
                           ranked_mdd_32bit_bytes=ranked_mdd,
                           explicit_rank_80bit_bytes=count * rank_bits // 8,
                           explicit_site_bytes=60*count, allocated_nodes=len(nodes),
                           seconds=round(time.monotonic()-started, 3)))
        transform.cache_clear()
        union.cache_clear()
    return dict(order=order, explicit_control=control, layers=result,
                peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                scope="Fixed solved orientation, full colored states, radius at most five. "
                      "Live arcs and nodes exclude transient construction storage. "
                      "No extrapolation to depth 23 is certified.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depth", type=int, default=4)
    p.add_argument("--order", default="cabe")
    p.add_argument("--no-control", action="store_true")
    a = p.parse_args()
    print(json.dumps(run(a.depth, a.order, not a.no_control), indent=2))
