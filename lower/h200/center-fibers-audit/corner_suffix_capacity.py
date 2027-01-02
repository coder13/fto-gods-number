"""Bound all nontrivial corner-only finishing suffixes, not just a pinned bank."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow, corner_tree, identity, moves, play, rotations, frames, solved, step

FILES=('corner-join-bank.json','corner-join13-bank.json','corner-join14-bank.json')
SCRIPTS=('corner_join.py','corner_join13.py','corner_join14.py')


def inventory(directory):
    corners=sorted(corner_tree())
    best={corners.index(solved[:24]):0}
    for file in FILES:
        rows=json.loads((directory/file).read_text())
        for row in rows:
            c=row['corner']
            w=tuple(int(x,16) for x in row['word'])
            assert len(w)<=14 and play(solved,w)==corners[c]+solved[24:]
            best[c]=min(best.get(c,99),len(w))
    # A single face turn cannot restore the body and change the corners.
    for m in range(16):
        x=play(solved,(m,))
        assert x[24:]!=solved[24:] or x[:24]==solved[:24]
    return best


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--recount',action='store_true',help='rerun all three exhaustive native joins')
    args=ap.parse_args()
    best=inventory(HERE)
    if args.recount:
        with tempfile.TemporaryDirectory(prefix='fto-corner-recount-') as tmp:
            d=Path(tmp)
            for file,script in zip(FILES,SCRIPTS):
                subprocess.run([sys.executable,'-B',str(HERE/script),str(d/file)],check=True)
            rebuilt=inventory(d)
            assert rebuilt==best
    # The trace grammar only sorts commuting opposite faces and removes
    # adjacent turns of the same order-three face. Check the move relations.
    opposite=(7,6,3,2,5,4,1,0)
    for i in range(16):
        assert step(moves[i],moves[i^8])==identity
        assert step(moves[i],moves[i])==moves[i^8]
        for j in range(16):
            if i%8==j%8:
                assert not allow[16*i+j]
            else:
                commute=step(moves[i],moves[j])==step(moves[j],moves[i])
                assert commute==(opposite[i%8]==j%8)
                assert bool(allow[16*i+j])==(not commute or i%8<j%8)
    for f,r in enumerate(rotations):
        ri=bytes(r.index(i) for i in range(60))
        turns=[moves.index(step(ri,step(m,r))) for m in moves]
        assert sorted(turns)==list(range(16))
        assert step(solved,r)==frames[f]
    hist=Counter(best.values())
    assert hist=={0:1,9:16,11:96,12:348,13:354,14:1071}
    # W[d] bounds distinct labelled actions at exactly d trace-normal turns.
    v=[1]*16
    W=[1,16]
    for d in range(2,15):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        W.append(sum(v))
    T=lambda n:sum(W[:n+1])
    # Exhaustive joins establish exact distances through 14. Every other
    # corner configuration costs at least 15, leaving at most eight turns.
    one=sum(n*T(23-d) for d,n in hist.items() if d>0)+(11520-len(best))*T(8)
    population=11520*239500800*369600**2
    print(json.dumps(dict(scope='All solutions with a nonidentity corner-only final suffix, '
        'arbitrary prefix, and at most 23 turns. Upper bound on distinct starting states.',
        inventory_sha256={f:sha256((HERE/f).read_bytes()).hexdigest() for f in FILES},
        exact_corner_distances_through_14=dict(sorted(hist.items())),
        remaining_corner_states=11520-len(best),normal_word_counts=W,
        one_frame_upper=one,all_12_frames_upper=12*one,
        legal_population=population,fraction_upper=12*one/population,
        caveat='Does not bound solutions without such a suffix.'),indent=2))


if __name__=='__main__':main()
