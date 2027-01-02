"""Join the complete costed corner bank to short edge loops after shared openings."""
from collections import Counter, defaultdict
import contextlib
import io
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import identity, play, solved, undo
from global_checker_parallel_piece_loops import conjugators, mul, inv, visible
from extend23 import check


def main():
    start=time.monotonic()
    ep=HERE.parent/'edge_kernel_short.json'
    cp=HERE/'corner-complete.json.gz'
    edge=[(identity,())]
    for row in json.loads(ep.read_text()):
        w=tuple(int(c,16) for c in row['scramble'])
        edge.append((play(identity,w),w))
    with gzip.open(cp,'rt') as f: rows=json.load(f)['solutions']
    corner=[]
    for key,word in rows.items():
        w=tuple(undo([int(c,16) for c in word]))
        p=play(identity,w)
        assert visible(p)[:24]==bytes.fromhex(key)
        corner.append((p,w))
    assert len(edge)==1625 and len(corner)==11520
    assert all(p[:24]==identity[:24] and visible(p)[36:]==solved[36:] for p,w in edge)
    assert all(p[24:36]==identity[24:36] and visible(p)[36:]==solved[36:] for p,w in corner)
    best={}
    samples=[]
    products=0
    per_depth=Counter()
    per_depth_unique={}
    for g in conjugators(2):
        p=play(identity,g)
        pi=inv(p)
        b=visible(p)
        es=defaultdict(dict)
        cs=defaultdict(dict)
        for bank,table,part in ((edge,es,'e'),(corner,cs,'c')):
            for a,w in bank:
                if 2*len(g)+len(w)>23:continue
                guard=a if part=='e' else inv(a)
                z=bytes(b[guard[i]] for i in range(36,60))
                s=visible(mul(mul(p,a),pi))
                key=s[24:36] if part=='e' else s[:24]
                old=table[z].get(key)
                if old is None or len(w)<len(old[0]):table[z][key]=(w,a)
        count=0
        for z in sorted(es.keys() & cs.keys()):
            for e,(ew,ea) in es[z].items():
                for c,(cw,ca) in cs[z].items():
                    cost=2*len(g)+len(ew)+len(cw)
                    if cost>23:continue
                    count+=1
                    state=c+e+solved[36:]
                    assert visible(mul(mul(mul(p,ea),ca),pi))==state
                    key=c+e
                    if cost<best.get(key,99):
                        best[key]=cost
                        if len(samples)<32 and (count==1 or count%10007==0):
                            w=g+ew+cw+tuple(undo(g))
                            assert len(w)==cost and play(solved,w)==state
                            assert check(state,undo(w),23)==solved
                            samples.append(dict(state=state.hex(),solution=''.join(format(m,'x') for m in undo(w))))
        products+=count
        per_depth[len(g)]+=count
        per_depth_unique[len(g)]=len(best)
    out=dict(scope='Fixed solved center colors and frame. Shared conjugator at most two '
        'turns, one edge bank word and one complete corner bank word. Joint center '
        'restoration is required. No unrestricted distance or global novelty claim.',
        input_sha256={str(p.relative_to(HERE.parent)):sha256(p.read_bytes()).hexdigest() for p in (ep,cp)},
        products=products,products_by_opening_depth=dict(sorted(per_depth.items())),
        distinct_pairs=len(best),duplicates=products-len(best),
        cumulative_distinct_by_opening_depth=per_depth_unique,
        cost_histogram=dict(sorted(Counter(best.values()).items())),
        fixed_center_fibre=11520*239500800,dual_samples=samples,
        join_seconds=round(time.monotonic()-start,3))
    # The old and new corner witnesses can have different labelled centre
    # permutations. Compare exact visible states rather than assume inclusion.
    from global_checker_parallel_piece_join import main as prior_join
    with contextlib.redirect_stdout(io.StringIO()):
        prior=prior_join()
    assert len(prior)==709000
    prior={c+e for c,e in prior}
    overlap=len(best.keys() & prior)
    out.update(previous_distinct=len(prior),previous_overlap=overlap,
               additional_to_previous=len(best)-overlap,
               union_with_previous=len(best)+len(prior)-overlap)
    out['fraction']=len(best)/(11520*239500800)
    print(json.dumps(out,indent=2))
    return set(best)


if __name__=='__main__':main()
