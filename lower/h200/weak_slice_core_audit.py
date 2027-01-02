"""Lightweight physical audit of the fixed slice-6 A/B/A factorization.

No full-state search or 933,120-node BFS is performed. The independent
Lean proof covers all B words with the selected trit. This checks the
native coordinate factorization against the frozen exported states.
"""
import gzip
import hashlib
import json
from pathlib import Path
from global_checker_route import factor, A, B
from model import identity, frames, moves, play, step, undo

ROOT = Path(__file__).resolve().parent
HEAD, MID, TAIL = [8,10,5,8], [3,12,11,12,3,12,11,12], [9]

def factors(faces, w):
    generators = [m for f in faces for m in (f,f+8)]
    support = set(range(24,36)) | {36+3*f+i for f in faces for i in range(3)}
    cores,_ = factor(generators, set(identity)-support)
    trits,_ = factor(generators, support)
    p = play(identity,w)
    c = next(i for i,q in enumerate(cores) if q[:24] == p[:24])
    t = next(i for i,q in enumerate(trits) if all(q[j] == p[j] for j in support))
    assert step(cores[c],trits[t]) == p
    return c,t,cores,trits

def main():
    hc,ht,_,_ = factors(A,HEAD)
    tc,tt,_,_ = factors(A,TAIL)
    mc,mt,cores,trits = factors(B,MID)
    assert (hc,ht,tc,tt,mc,mt) == (694,43,4,4,0,4)
    x = play(frames[1],HEAD)
    states = set()
    for core in cores:
        y = step(step(x,core),trits[mt])
        states.add(play(y,TAIL))
    path = ROOT/'results/global-checker-unseamed-slice6.tsv.gz'
    raw = gzip.decompress(path.read_bytes())
    exported = set()
    for line in raw.decode().splitlines():
        h,w = line.split()
        s = bytes.fromhex(h)
        sol = [int(c,16) for c in w]
        assert len(sol) <= 21 and play(s,sol) in frames
        exported.add(s)
    assert len(states) == len(exported) == 11520
    assert states == exported
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    selected = [(r['side'], bytes.fromhex(o['representative']))
                for r in plan['rows'] for o in r['color_orbits']]
    side, palette = selected[6]
    sites = sorted(36+3*f+i for f in B for i in range(3))
    assert side == 0 and all(bytes(s[i] for i in sites) == palette for s in states)
    assert play(frames[1], HEAD+MID+TAIL) in exported
    assert play(frames[1], undo([int(c,16) for c in raw.decode().splitlines()[0].split()[1]])) == bytes.fromhex(raw.decode().split()[0])
    print(json.dumps(dict(slice=6, head=[hc,ht], middle_control=[mc,mt],
        tail=[tc,tt], states=len(states), exported=len(exported),
        exact_native_set_equality=True, selected_palette=palette.hex(),
        replayed_solutions=len(exported),
        uncompressed_sha256=hashlib.sha256(raw).hexdigest()),indent=2))

if __name__ == '__main__':
    main()
