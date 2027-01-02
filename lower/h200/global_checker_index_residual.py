"""Reconcile the frozen near-family gap index with bounded constructive hits.

The original non-gap census is an input assumption. This checks every supplied
hit against both physical models, and counts stabilizer orbits at each body.
It does not certify the non-gap census or establish a global diameter.
"""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

from extend23 import check
from global_checker_body_union import body_keys
from model import corner_tree, frames, group_actions, play, require

ROOT = Path(__file__).resolve().parents[2]
TOP = ROOT / 'upper/construct23'
GAPS = ROOT / 'lower/h200/results/global-return-gaps.tsv'


def digest(data):
    return sha256(data).hexdigest()


def reconcile(cutoff):
    rows = [l.split() for l in GAPS.read_text().splitlines()]
    corners = sorted(corner_tree())
    require(len(corners) == 11520, 'corner count')
    actions = [(p, c + bytes(196)) for p, c in group_actions()]
    require(len(actions) == 576, 'action count')
    ci = {c: i for i, c in enumerate(corners)}
    files = [TOP / n for n in ('wave_direct.tsv', 'wave_gaps.tsv', 'extend_gaps.tsv')]
    for f in sorted(TOP.glob('*_hits.tsv')):
        m = re.fullmatch(r'round(\d+)_hits.tsv', f.name)
        if not m or int(m[1]) <= cutoff:
            files.append(f)
    # Each gap is already the least corner in its body stabilizer orbit.
    gaps, bodies, ties = [], [], []
    unique_bodies = set()
    for r, row in enumerate(rows):
        b = bytes.fromhex(row[0])
        low, fix = body_keys(b, actions)
        require(low == b and len(fix) == int(row[1]), f'body {r}')
        require(b not in unique_bodies, 'duplicate canonical body')
        unique_bodies.add(b)
        missing = set(map(int, row[3:]))
        require(len(missing) == len(row[3:]) <= int(row[2]), f'gaps {r}')
        for i in missing:
            require(0 <= i < len(corners), 'corner range')
            c0 = corners[i]
            require(all(ci[bytes(c[c0[j]] for j in p[:24])] >= i
                        for p,c in (actions[g] for g in fix)), 'noncanonical gap')
        raw_missing = 0
        for i in missing:
            c0 = corners[i]
            orbit = {bytes(c[c0[j]] for j in p[:24]) for p,c in
                     (actions[g] for g in fix)}
            raw_missing += len(orbit)
        require(raw_missing == int(row[2]), f'raw gap mass {r}')
        gaps.append(missing)
        bodies.append(b)
        ties.append(fix)
    hits = {}
    stats = []
    for f in files:
        fresh = 0
        for line in f.open():
            r, i, word = line.split()
            r, i = int(r), int(i)
            require(0 <= r < len(rows) and i in gaps[r], 'hit outside gap')
            s = corners[i] + bodies[r]
            w = tuple(int(c,16) for c in word)
            require(len(w) <= 23 and play(s,w) in frames, 'native witness')
            check(s,w)
            k = (r,i)
            if k not in hits:
                fresh += 1
            if k not in hits or (len(word),word) < (len(hits[k]),hits[k]):
                hits[k] = word
        stats.append(dict(file=f.name, sha256=digest(f.read_bytes()), new=fresh))
    remaining = [(r,i) for r,g in enumerate(gaps) for i in sorted(g) if (r,i) not in hits]
    closed = [r for r,g in enumerate(gaps) if all((r,i) in hits for i in g)]
    def weight(r,i):
        c0 = corners[i]
        stabilizer = sum(bytes(c[c0[j]] for j in p[:24]) == c0
                         for p,c in (actions[g] for g in ties[r]))
        require(stabilizer > 0 and 576 % stabilizer == 0, 'orbit stabilizer')
        return 576 // stabilizer
    missing_mass = sum(weight(r,i) for r,i in remaining)
    require(missing_mass % 12 == 0, 'rotation mass')
    by_body = Counter(r for r, _ in remaining)
    report = dict(cutoff=cutoff, index_sha256=digest(GAPS.read_bytes()),
        bodies=len(rows), initial_gap_classes=sum(map(len,gaps)),
        checked_hit_classes=len(hits), remaining_classes=len(remaining),
        complete_indexed_bodies=len(closed), complete_rows=closed,
        unresolved_bodies=len(by_body),
        remaining_per_body_histogram=dict(sorted(Counter(by_body.values()).items())),
        remaining_raw_mass=missing_mass, remaining_rotation_mass=missing_mass//12,
        sources=stats,
        scope='Relative to the frozen non-gap census. Every supplied hit is dual-replayed. '
              'Mass is for the remaining indexed gaps only, not all global unknowns. '
              'Other partial inventories are not included.')
    return report, remaining, hits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cutoff',type=int,default=193)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    report, remaining, hits=reconcile(a.cutoff)
    a.output.mkdir(exist_ok=False,parents=True)
    raw=''.join(f'{r}\t{i}\n' for r,i in remaining).encode()
    (a.output/'remaining.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    report['remaining_sha256']=digest(raw)
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('sources','complete_rows')},indent=2))


if __name__ == '__main__':
    main()
