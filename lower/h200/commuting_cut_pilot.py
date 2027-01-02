"""Enumerate insertion cuts of commuting-equivalent solution scrambles."""
import argparse
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
from itertools import product
from time import perf_counter

from global_checker_target_ownership import Canonical
from model import moves, play, require, step, undo
from repeated_edge.dual_replay import DualVerifier
from shortlex_neighbor_pilot import decode, encode, reduce_word, rule_tables


def ideals(w, commute, limit=10000):
    pred = [sum(1 << j for j in range(i) if not commute[w[j]][w[i]])
            for i in range(len(w))]
    seen, queue = {0}, [0]
    for mask in queue:
        yield mask
        for i, p in enumerate(pred):
            bit = 1 << i
            if not mask & bit and mask & p == p:
                nxt = mask | bit
                if nxt not in seen:
                    require(len(seen) < limit, 'ideal limit')
                    seen.add(nxt)
                    queue.append(nxt)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('interior', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    start = perf_counter()
    raw = gzip.decompress((a.source / 'verified.tsv.gz').read_bytes())
    meta = json.loads((a.source / 'report.json').read_text())
    require(hashlib.sha256(raw).hexdigest() == meta['verified_sha256'], 'source digest')
    sources = [(bytes.fromhex(x), decode(w)) for _, x, w in
               (l.split() for l in raw.decode().splitlines())]
    previous = gzip.decompress((a.interior / 'witnesses.tsv.gz').read_bytes())
    report = json.loads((a.interior / 'report.json').read_text())
    require(hashlib.sha256(previous).hexdigest() == report['witness_sha256'], 'prior digest')
    old = {bytes.fromhex(l.split()[0]) for l in previous.decode().splitlines()}
    old.update(bytes.fromhex(l.split()[0]) for l in gzip.decompress(
        (a.interior.parent / 'shortlex-neighbor-v1/witnesses.tsv.gz').read_bytes()).decode().splitlines())
    can = Canonical()
    @lru_cache(maxsize=16384)
    def edge_frame(edge):
        s = bytes(24) + edge + bytes(24)
        vals = [bytes(get(s)).translate(c) for get, c in can.edge]
        low = min(vals)
        ids = [i for i, v in enumerate(vals) if v == low]
        return ids[0] if len(ids) == 1 else None
    def key(s):
        g = edge_frame(s[24:36])
        return can.apply(s, g) if g is not None else can.key(s)[0]
    old.update(key(x) for x, _ in sources)
    # Reconstruct the same boundary baseline used by interior_neighbor_pilot.
    pair, _ = rule_tables()
    for x, w in sources:
        for n in (1, 2):
            for ext in product(range(16), repeat=n):
                if n == 2 and ext[0] % 8 == ext[1] % 8:
                    continue
                reduced, _ = reduce_word(encode(undo(ext)) + encode(w), pair, {}, 23)
                if reduced is not None:
                    old.add(key(play(x, ext)))
    commute = [[step(x, y) == step(y, x) for y in moves] for x in moves]
    nsource = nideal = extra = attempts = 0
    hits = {}
    for i, (x, w) in enumerate(sources):
        if len(w) > 22:
            continue
        nsource += 1
        goal = play(x, w)
        prefixes = {(1 << j) - 1 for j in range(len(w) + 1)}
        for mask in ideals(w, commute):
            nideal += 1
            if mask in prefixes:
                continue
            extra += 1
            u = tuple(m for j, m in enumerate(w) if mask >> j & 1)
            v = tuple(m for j, m in enumerate(w) if not mask >> j & 1)
            require(play(x, u + v) == goal, 'commuting permutation')
            for m in range(16):
                attempts += 1
                w2 = u + (m,) + v
                y = play(goal, undo(w2))
                k = key(y)
                if k not in old and k not in hits:
                    hits[k] = (y, w2, i, mask, m)
    with DualVerifier(3) as verifier:
        for y, w, _, _, _ in hits.values():
            verifier.add(y, w)
        require(verifier.verify() == len(hits), 'dual replay')
    data = ''.join('\t'.join((k.hex(), y.hex(), encode(w), str(i), str(mask), format(m, 'x'))) + '\n'
                   for k, (y, w, i, mask, m) in sorted(hits.items())).encode()
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'witnesses.tsv.gz').write_bytes(gzip.compress(data, mtime=0))
    result = dict(sources=nsource, ideals=nideal, nonprefix_ideals=extra, attempts=attempts,
                  added=len(hits), bodies=len({k[24:] for k in hits}),
                  witness_sha256=hashlib.sha256(data).hexdigest(), seconds=perf_counter()-start,
                  scope='Vs interior, shortlex, boundary-extension and source baseline. No global credit.')
    (a.output / 'report.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
