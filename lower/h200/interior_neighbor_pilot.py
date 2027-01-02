"""Test interior insertion into known solutions, with positive-only dual replay."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import random
from time import perf_counter

from global_checker_target_ownership import Canonical
from model import play, require, undo
from shortlex_neighbor_pilot import decode, encode, reduce_word, rule_tables
from repeated_edge.dual_replay import DualVerifier

def run(snapshot, previous, output, sample):
    start = perf_counter()
    raw = gzip.decompress((snapshot / 'verified.tsv.gz').read_bytes())
    meta = json.loads((snapshot / 'report.json').read_text())
    require(hashlib.sha256(raw).hexdigest() == meta['verified_sha256'], 'source digest')
    sources = [(bytes.fromhex(x), decode(w)) for _, x, w in
               (line.split() for line in raw.decode().splitlines())]
    can = Canonical()
    @lru_cache(maxsize=16384)
    def edge_frame(edge):
        s = bytes(24) + edge + bytes(24)
        values = [bytes(get(s)).translate(c) for get, c in can.edge]
        low = min(values)
        ties = [i for i, v in enumerate(values) if v == low]
        return ties[0] if len(ties) == 1 else None
    def key(s):
        g = edge_frame(s[24:36])
        return can.apply(s, g) if g is not None else can.key(s)[0]
    # Compare against the complete original pilot, including its shortlex gains.
    old = {key(x) for x, _ in sources}
    pair, _ = rule_tables()
    for x, w in sources:
        for n in (1, 2):
            for ext in product(range(16), repeat=n):
                if n == 2 and ext[0] % 8 == ext[1] % 8:
                    continue
                candidate = encode(undo(ext)) + encode(w)
                reduced, _ = reduce_word(candidate, pair, {}, 23)
                if reduced is not None:
                    old.add(key(play(x, ext)))
    prior = gzip.decompress((previous / 'witnesses.tsv.gz').read_bytes())
    for line in prior.decode().splitlines():
        old.add(bytes.fromhex(line.split()[0]))
    setup = perf_counter() - start
    eligible = [i for i, (_, w) in enumerate(sources) if len(w) <= 22]
    selected = sorted(random.Random(230033).sample(eligible, min(sample, len(eligible))))
    hits = {}
    attempts = 0
    for i in selected:
        x, w = sources[i]
        goal = play(x, w)
        require(play(goal, undo(w)) == x, 'source inverse')
        for pos in range(1, len(w)):
            for m in range(16):
                attempts += 1
                w2 = w[:pos] + (m,) + w[pos:]
                y = play(goal, undo(w2))
                k = key(y)
                if k not in old and k not in hits:
                    hits[k] = (y, w2, i, pos, m)
    search = perf_counter() - start - setup
    with DualVerifier(3) as verifier:
        for y, w, _, _, _ in hits.values():
            verifier.add(y, w)
        require(verifier.verify() == len(hits), 'dual replay')
    data = ''.join('\t'.join((k.hex(), y.hex(), encode(w), str(i), str(pos), format(m, 'x'))) + '\n'
                   for k, (y, w, i, pos, m) in sorted(hits.items())).encode()
    output.mkdir(parents=True, exist_ok=False)
    (output / 'witnesses.tsv.gz').write_bytes(gzip.compress(data, mtime=0))
    report = dict(source_sha256=hashlib.sha256(raw).hexdigest(), selected=len(selected),
                  eligible=len(eligible), attempts=attempts, prior_positions=len(old),
                  added=len(hits), bodies=len({k[24:] for k in hits}),
                  setup_seconds=setup, search_seconds=search,
                  total_seconds=perf_counter()-start, witness_sha256=hashlib.sha256(data).hexdigest(),
                  scope='Positive-only interior insertion vs local extension pilot; no global credit.')
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot', type=Path)
    p.add_argument('previous', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--sample', type=int, default=64)
    a = p.parse_args()
    require(a.sample > 0, 'sample')
    print(json.dumps(run(a.snapshot, a.previous, a.output, a.sample), indent=2))
