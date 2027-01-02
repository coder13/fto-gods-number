"""Independent body-only radius-five exclusion for the frozen target panel."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys,time,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'lower/h200')]
from model import solved,moves,step,undo,identity
from neighbor_seeds import ACTIONS

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('targets',type=Path)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); start=time.monotonic()
    raw=a.targets.read_bytes()
    bodies={bytes.fromhex(l.split()[1])[24:] for l in raw.decode().splitlines()}
    # No move-word normalization. Enumerate all lengths through three.
    def endpoints(s,n):
        yield s
        if n:
            for m in moves: yield from endpoints(step(s,m),n-1)
    def body_step(b,m): return bytes(b[j-24] for j in m[24:])
    left=set()
    def visit(b,n):
        left.add(b)
        if n:
            for m in moves: visit(body_step(b,m),n-1)
    visit(solved[24:],3)
    hits=set(); probes=0
    for b in bodies:
        for p,c in ACTIONS:
            v=bytes(c[b[j-24]] for j in p[24:])
            def search(x,n):
                nonlocal probes
                probes+=1
                if x in left: hits.add(b)
                if n:
                    for m in moves: search(body_step(x,m),n-1)
            search(v,2)
    report=dict(target_sha256=hashlib.sha256(raw).hexdigest(),bodies=len(bodies),
        symmetries=len(ACTIONS),forward_distinct=len(left),reverse_probes=probes,
        matched_bodies=len(hits),seconds=round(time.monotonic()-start,3),
        scope='All unrestricted words of length ≤3 forward and ≤2 backward; body projection only, all 576 symmetry images. Zero matches excludes this ordered product for these targets regardless of the corner bank.')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__': main()
