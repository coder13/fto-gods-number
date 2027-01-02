"""Find universal one-turn transfers outside the full completed-body inventory."""
import hashlib,json,sys,time
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import play
from neighbor_transfer import body_image,simplify_any
from neighbor_seeds import ACTIONS
from finalize import body_actions
from archive_gap_extension import ARCHIVE,ARCHIVE_SHA

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    start=time.monotonic()
    prior={body_actions(bytes.fromhex(l.split()[0]))[0]
        for p in (ROOT/'lower/h200/results/global-return-completed.tsv',
                  ROOT/'lower/h200/results/family-wave/seams-additional.txt')
        for l in p.read_text().splitlines()}
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in bank.values())
    for p in [HERE/'multi-parent-run']+list((HERE/'closure-six').glob('[0-5]')):
        prior.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    candidates=defaultdict(list);h=hashlib.sha256();rows=0;tested=0
    with ARCHIVE.open('rb') as f:
        while header:=f.readline():
            h.update(header);tag,raw=header.split();assert tag==b'FTO1'
            b=bytes.fromhex(raw.decode())
            options=[]
            for m in range(16):
                t=play(bytes(24)+b,(m,))[24:]
                key=min(body_image(t,p,c) for p,c in ACTIONS)
                if key not in prior:options.append((m,key))
            long=set()
            for _ in range(11520):
                line=f.readline();assert line;h.update(line)
                w=line.strip()
                assert w==b'-' or len(w)<=23
                if len(w)==23:long.add(tuple(int(chr(c),16) for c in w))
            for m,key in options:
                tested+=1
                if all(simplify_any(m,w) is not None for w in long):
                    candidates[key].append((rows,m))
            rows+=1
    assert rows==1448 and h.hexdigest()==ARCHIVE_SHA
    result=dict(source_archive_sha256=ARCHIVE_SHA,source_bodies=rows,
        prior_body_orbits=len(prior),tested_nonprior_moves=tested,
        candidate_bodies=len(candidates),
        candidates=[dict(body=b.hex(),sources=candidates[b]) for b in sorted(candidates)],
        seconds=round(time.monotonic()-start,3),
        scope='Geometry and word-length screen only. No proof credit before replay and Lean.')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
