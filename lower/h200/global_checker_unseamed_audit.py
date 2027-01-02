"""Audit the emitted native full-state certificates and their price histograms."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from family_wave_dual import check
from model import frames, play


def main():
    start = monotonic()
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    seen_all, reports = set(),[]
    for rid in (6,20):
        stem = ROOT/f'results/global-checker-unseamed-slice{rid}'
        meta = json.loads(stem.with_suffix('.json').read_text())
        raw = gzip.decompress(stem.with_suffix('.tsv.gz').read_bytes())
        assert sha256(raw).hexdigest()==meta['artifact']['uncompressed_sha256']
        seen,prices,dual = set(),Counter(),0
        for n,line in enumerate(raw.splitlines()):
            h,w = line.decode().split()
            x,word = bytes.fromhex(h),tuple(int(c,16) for c in w)
            assert x not in seen and x not in seen_all
            assert bytes(x[i] for i in S[0])==targets[rid]
            assert len(word)<=21 and play(x,word) in frames
            if n%179==0:
                check(x,word,21)
                dual += 1
            seen.add(x)
            prices[len(word)] += 1
        assert len(seen)==meta['states']
        assert prices==Counter({int(k):v for k,v in meta['prices'].items()})
        seen_all.update(seen)
        reports.append(dict(slice=rid,states=len(seen),physical_sample_replays=dual,
                            native_replays=len(seen),sha256=sha256(raw).hexdigest()))
    return dict(reports=reports,distinct_states=len(seen_all),
                seconds=round(monotonic()-start,3),
                scope='Native replay of every word and dual replay of a fixed stride sample. '
                      'No Lean linkage or global overlap assertion.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
