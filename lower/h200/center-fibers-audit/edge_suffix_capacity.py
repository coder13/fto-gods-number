"""Bound all nontrivial edge-only finishing suffixes."""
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
from model import allow, play, solved


def inventory(path):
    rows=json.loads(path.read_text())
    out={tuple(range(24,36)):0}
    for row in rows:
        edge=tuple(row['edges'])
        w=tuple(int(x,16) for x in row['scramble'])
        assert sorted(edge)==list(range(24,36)) and len(w)<=12
        assert sum(a>b for i,a in enumerate(edge) for b in edge[i+1:])%2==0
        x=play(solved,w)
        assert x[:24]==solved[:24] and x[36:]==solved[36:]
        assert x[24:36]==bytes(solved[i] for i in edge)
        out[edge]=min(out.get(edge,99),len(w))
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--recount',action='store_true',help='rerun the exhaustive native edge join')
    args=ap.parse_args()
    path=HERE.parent/'edge_kernel_short.json'
    edges=inventory(path)
    if args.recount:
        with tempfile.TemporaryDirectory(prefix='fto-edge-recount-') as tmp:
            d=Path(tmp)
            subprocess.run([sys.executable,'-B',str(HERE.parent/'global_checker_edge_kernel.py'),
                            '--output',str(d/'result.json'),'--bank-output',str(d/'bank.json')],check=True)
            assert inventory(d/'bank.json')==edges
    for m in range(16):
        x=play(solved,(m,))
        assert x[:24]!=solved[:24] or x[36:]!=solved[36:] or x[24:36]==solved[24:36]
    hist=Counter(edges.values())
    assert hist=={0:1,8:40,9:72,10:36,11:12,12:1464}
    v=[1]*16
    W=[1,16]
    for d in range(2,16):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        W.append(sum(v))
    T=lambda n:sum(W[:n+1]) if 0<=n<len(W) else (_ for _ in ()).throw(ValueError(n))
    one=sum(n*T(23-d) for d,n in hist.items() if d>0)+(239500800-len(edges))*T(10)
    population=11520*239500800*369600**2
    print(json.dumps(dict(scope='All solutions with a nonidentity edge-only final suffix, '
        'arbitrary prefix, and at most 23 turns. Upper bound on distinct starting states.',
        inventory_sha256=sha256(path.read_bytes()).hexdigest(),
        exact_edge_distances_through_12=dict(sorted(hist.items())),
        remaining_edge_states=239500800-len(edges),normal_word_counts=W,
        one_frame_upper=one,all_12_frames_upper=12*one,
        legal_population=population,fraction_upper=12*one/population,
        caveat='Does not bound solutions without such a suffix.'),indent=2))


if __name__=='__main__':main()
