"""Intersect verified insertion witnesses with frozen target masks."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from time import perf_counter

from model import corner_tree, require

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pilot', type=Path)
    p.add_argument('panels', type=Path)
    a = p.parse_args()
    start = perf_counter()
    corners = {c: i for i, c in enumerate(sorted(corner_tree()))}
    out = {}
    panels = {}
    for label in ('independent', 'producer'):
        raw = gzip.decompress((a.panels / (label + '-bodies.tsv.gz')).read_bytes())
        bodies = [bytes.fromhex(l.split()[2]) for l in raw.decode().splitlines()]
        seen = gzip.decompress((a.panels / (label + '-seen.bin.gz')).read_bytes())
        proven = gzip.decompress((a.panels / (label + '-proven.bin.gz')).read_bytes())
        require(len(seen) == len(proven) == 1440 * len(bodies), 'mask length')
        require(len(set(bodies)) == len(bodies), 'duplicate body')
        panels[label] = (dict(zip(bodies, range(len(bodies)))), seen, proven)
        out[label] = dict(bodies=len(bodies), matches=0, already_proven=0, unseen=0,
                          bodies_with_matches=set(), body_sha256=hashlib.sha256(raw).hexdigest(),
                          seen_sha256=hashlib.sha256(seen).hexdigest(),
                          proven_sha256=hashlib.sha256(proven).hexdigest())
    raw = gzip.decompress((a.pilot / 'witnesses.tsv.gz').read_bytes())
    report = json.loads((a.pilot / 'report.json').read_text())
    require(hashlib.sha256(raw).hexdigest() == report['witness_sha256'], 'witness digest')
    for line in raw.decode().splitlines():
        k = bytes.fromhex(line.split()[0])
        c = corners[k[:24]]
        for label, (index, seen, proven) in panels.items():
            i = index.get(k[24:])
            if i is None:
                continue
            offset, bit = i * 1440 + c // 8, 1 << (c % 8)
            row = out[label]
            row['matches'] += 1
            row['already_proven'] += bool(proven[offset] & bit)
            row['unseen'] += not bool(seen[offset] & bit)
            row['bodies_with_matches'].add(k[24:])
    for row in out.values():
        row['bodies_with_matches'] = len(row['bodies_with_matches'])
        row['new_vs_proven'] = row['matches'] - row['already_proven']
    print(json.dumps(dict(panels=out, seconds=perf_counter()-start,
                          scope='Frozen panel masks only; no extrapolated global credit.'), indent=2))

if __name__ == '__main__':
    main()
