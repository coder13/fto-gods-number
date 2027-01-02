"""Select non-inventoried two-turn target bodies by geometry alone."""
import hashlib,json,sys,time
from collections import defaultdict,Counter
from operator import itemgetter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves
from neighbor_seeds import ACTIONS
from finalize import body_actions
from archive_gap_extension import ARCHIVE,ARCHIVE_SHA

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    tick=time.monotonic()
    prior={body_actions(bytes.fromhex(l.split()[0]))[0]
        for p in (ROOT/'lower/h200/results/global-return-completed.tsv',
                  ROOT/'lower/h200/results/family-wave/seams-additional.txt')
        for l in p.read_text().splitlines()}
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in bank.values())
    for p in [HERE/'multi-parent-run',HERE/'body6576',HERE/'heldout204',
              HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]+list((HERE/'closure-six').glob('[0-5]')):
        if p.name=='body6576':
            import gzip
            b=bytes.fromhex(gzip.decompress((p/'ledger.txt.gz').read_bytes()).decode().splitlines()[0].split()[1])
        else:b=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        prior.add(body_actions(b)[0])
    acts=[(itemgetter(*(j-24 for j in p[24:])),c+bytes(range(60,256))) for p,c in ACTIONS]
    turns=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    def canon(b):return min(bytes(g(b)).translate(c) for g,c in acts)
    test=bytes.fromhex(next(iter(bank.values()))['body'])
    assert canon(test)==body_actions(test)[0]
    targets=defaultdict(list);h=hashlib.sha256();row=0;tested=0
    with ARCHIVE.open('rb') as f:
        while header:=f.readline():
            h.update(header);tag,raw=header.split();assert tag==b'FTO1'
            b=bytes.fromhex(raw.decode())
            for m,g in enumerate(turns):
                b1=bytes(g(b))
                for n,k in enumerate(turns):
                    if m%8==n%8:continue
                    key=canon(bytes(k(b1)));tested+=1
                    if key not in prior:targets[key].append((row,m,n))
            for _ in range(11520):
                line=f.readline();assert line;h.update(line)
            row+=1
    assert row==1448 and h.hexdigest()==ARCHIVE_SHA
    hist=Counter(len({r for r,m,n in v}) for v in targets.values())
    ranked=sorted(targets,key=lambda b:(-len({r for r,m,n in targets[b]}),sha(b'original-two-v1:'+b)))
    selected=ranked[:1]
    result=dict(archive_sha256=ARCHIVE_SHA,prior_body_orbits=len(prior),
        tested_pairs=tested,nonprior_body_orbits=len(targets),
        distinct_parent_histogram=dict(sorted(hist.items())),
        selected=[dict(body=b.hex(),sources=targets[b]) for b in selected],
        seconds=round(time.monotonic()-tick,3),
        scope='Geometry only. Highest parent count, tie by SHA256(original-two-v1: || body). No words inspected.')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
