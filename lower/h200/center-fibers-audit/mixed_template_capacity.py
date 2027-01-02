"""Word-volume upper bounds for the two pinned mixed-piece architectures."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow, frames, group_actions, identity, moves, play, solved, step, undo


def main():
    ep=HERE.parent/'edge_kernel_short.json'
    cp=HERE/'corner-complete.json.gz'
    erows=json.loads(ep.read_text())
    with gzip.open(cp,'rt') as f: crows=json.load(f)['solutions']
    E=Counter()
    C=Counter()
    for row in erows:
        w=tuple(int(c,16) for c in row['scramble'])
        x=play(solved,w)
        assert x[:24]==solved[:24] and x[36:]==solved[36:]
        assert x[24:36]!=solved[24:36]
        E[len(w)]+=1
    for c,word in crows.items():
        w=tuple(undo([int(m,16) for m in word]))
        x=play(solved,w)
        assert x[:24]==bytes.fromhex(c) and x[24:]==solved[24:]
        if x[:24]!=solved[:24]:C[len(w)]+=1
    assert min(E)==8 and min(C)==9
    for i in range(16):
        assert step(moves[i],moves[i^8])==identity
        assert step(moves[i],moves[i])==moves[i^8]
        for j in range(16):
            commute=step(moves[i],moves[j])==step(moves[j],moves[i])
            assert bool(allow[16*i+j])==(i%8!=j%8 and (i%8<j%8 or not commute))
    W=[1,16]
    v=[1]*16
    for d in range(2,7):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        W.append(sum(v))
    # A nonempty pair costs at least 8+9, so the arbitrary prefix has
    # length at most six. The shared or separate conjugators total at most 3.
    shared=sum(W[u]*W[g]*a*b for u in range(7) for g in range(4)
               for x,a in E.items() for y,b in C.items() if u+2*g+x+y<=23)
    separate=sum(W[u]*W[g]*W[h]*a*b for u in range(7)
                 for g in range(4) for h in range(4)
                 for x,a in E.items() for y,b in C.items() if u+2*g+2*h+x+y<=23)
    actions=group_actions()
    stabilizer=sum(step(c,step(solved,p))==solved for p,c in actions)
    assert len(actions)==576 and stabilizer==48 and len(frames)==12
    assert all(step(c,step(solved,p)) in frames for p,c in actions)
    population=11520*239500800*369600**2
    shared_all=12*2*shared
    separate_all=12*2*separate
    print(json.dumps(dict(scope='Arbitrary prefix followed by two nonempty pinned '
        'edge/corner words, shared or independent conjugation, either order. '
        'Guards and collisions ignored in the upper bounds.',
        input_sha256={str(p.relative_to(HERE.parent)):sha256(p.read_bytes()).hexdigest()
                      for p in (ep,cp)},edge_costs=dict(sorted(E.items())),
        corner_costs=dict(sorted(C.items())),normal_word_counts=W,
        shared_all_frames_upper=shared_all,independent_all_frames_upper=separate_all,
        union_upper=shared_all+separate_all,
        fixed_frame_stabilizer=stabilizer,
        union_with_all_paired_symmetries_upper=stabilizer*(shared_all+separate_all),
        legal_population=population,union_fraction_upper=(shared_all+separate_all)/population,
        symmetry_expanded_fraction_upper=stabilizer*(shared_all+separate_all)/population,
        caveat='Only the pinned nonempty words and stated templates are bounded. '
        'Empty loops, other words and unrestricted solutions remain outside this bound.'),indent=2))


if __name__=='__main__':main()
