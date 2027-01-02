"""Check commuting-cut provenance and independently replay positive witnesses."""
import argparse
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
from time import perf_counter

from global_checker_target_ownership import Canonical
from model import moves, play, require, solved, step, undo
from repeated_edge.dual_replay import DualVerifier
from shortlex_neighbor_pilot import decode

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('pilot', type=Path)
    a = p.parse_args()
    start = perf_counter()
    raw = gzip.decompress((a.source / 'verified.tsv.gz').read_bytes())
    report = json.loads((a.pilot / 'report.json').read_text())
    sources = [(bytes.fromhex(x), decode(w)) for _, x, w in
               (l.split() for l in raw.decode().splitlines())]
    require(hashlib.sha256(raw).hexdigest() ==
            json.loads((a.source / 'report.json').read_text())['verified_sha256'], 'source hash')
    data = gzip.decompress((a.pilot / 'witnesses.tsv.gz').read_bytes())
    require(hashlib.sha256(data).hexdigest() == report['witness_sha256'], 'witness hash')
    indexed = {bytes.fromhex(s) for s in gzip.decompress(
        (a.source / 'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    manifest = (a.source / 'local-bundle-manifest.json').read_bytes()
    require(hashlib.sha256(manifest).hexdigest() ==
            json.loads((a.source / 'local-snapshot.json').read_text())['bundle_sha256'], 'bundle')
    can = Canonical()
    bodies = {can.key(solved[:24] + bytes.fromhex(v['body']))[0][24:]
              for v in json.loads(manifest).values()}
    universe = set(json.loads(gzip.decompress(
        (a.source / 'global-universe.json.gz').read_bytes()))['universe'])
    commutes = [[step(x, y) == step(y, x) for y in moves] for x in moves]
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
    seen = set()
    overlap = dict(indexed=0, complete_body=0, global_universe=0)
    with DualVerifier(3) as verifier:
        for line in data.decode().splitlines():
            k, y, w, i, mask, m = line.split()
            k, y, w = bytes.fromhex(k), bytes.fromhex(y), decode(w)
            i, mask, m = int(i), int(mask), int(m, 16)
            require(0 <= i < len(sources) and 0 <= m < 16, 'index')
            x, original = sources[i]
            require(0 < mask < (1 << len(original)) - 1, 'cut')
            for j, mj in enumerate(original):
                if mask >> j & 1:
                    require(all(mask >> h & 1 or commutes[original[h]][mj]
                                for h in range(j)), 'not an ideal')
            u = tuple(v for j, v in enumerate(original) if mask >> j & 1)
            v = tuple(v for j, v in enumerate(original) if not mask >> j & 1)
            require(w == u + (m,) + v and len(w) <= 23, 'insertion')
            require(play(x, u + v) == play(x, original), 'commutation')
            require(play(play(x, original), undo(w)) == y, 'state provenance')
            require(key(y) == k and k not in seen, 'canonical key')
            seen.add(k)
            verifier.add(y, w)
            overlap['indexed'] += k in indexed
            overlap['complete_body'] += k[24:] in bodies
            overlap['global_universe'] += hashlib.sha256(
                min(can.apply(k, g) for g in range(576))).hexdigest() in universe
        require(verifier.verify() == len(seen) == report['added'], 'count')
    print(json.dumps(dict(dual_verified=len(seen), frozen_overlap=overlap,
                          seconds=perf_counter()-start,
                          scope='Frozen pilot indexes only.'), indent=2))

if __name__ == '__main__':
    main()
