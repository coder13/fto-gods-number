"""Join independently conjugated edge and corner loops with charged costs."""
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
    edges=[]
    for row in json.loads(ep.read_text()):
        w=tuple(int(c,16) for c in row['scramble'])
        edges.append((play(identity,w),w))
    with gzip.open(cp,'rt') as f: rows=json.load(f)['solutions']
    corners=[]
    for c,word in rows.items():
        w=tuple(undo([int(m,16) for m in word]))
        p=play(identity,w)
        assert visible(p)[:24]==bytes.fromhex(c)
        if w:corners.append((p,w))
    assert all(p[:24]==identity[:24] and visible(p)[36:]==solved[36:] for p,w in edges)
    assert all(p[24:36]==identity[24:36] and visible(p)[36:]==solved[36:] for p,w in corners)
    assert min(len(w) for _,w in edges)==8
    assert min(len(w) for _,w in corners)==9
    # Each projection stores the cheapest fully charged conjugate for
    # (center colors, target-piece action). Other piece sites are fixed.
    ef,er,cf,cr=(defaultdict(dict) for _ in range(4))
    for g in conjugators(3):
        p=play(identity,g)
        pi=inv(p)
        for bank,forward,reverse,part,other_min in (
            (edges,ef,er,'e',9),(corners,cf,cr,'c',8)):
            for a,w in bank:
                cost=2*len(g)+len(w)
                if cost+other_min>23:continue
                t=mul(mul(p,a),pi)
                ti=inv(t)
                state=visible(t)
                key=state[24:36] if part=='e' else state[:24]
                word=tuple(g)+w+tuple(undo(g))
                for table,z in ((forward,state[36:]),(reverse,visible(ti)[36:])):
                    old=table[z].get(key)
                    if old is None or cost<old[0]:
                        table[z][key]=(cost,t,word)
    best={}
    samples=[]
    products=Counter()
    for order,left,right in (('edge_corner',ef,cr),('corner_edge',cf,er)):
        for z in sorted(left.keys() & right.keys()):
            for a,(da,pa,wa) in left[z].items():
                for b,(db,pb,wb) in right[z].items():
                    cost=da+db
                    if cost>23:continue
                    products[order]+=1
                    c,e=(b,a) if order=='edge_corner' else (a,b)
                    state=c+e+solved[36:]
                    assert visible(mul(pa,pb))==state
                    key=c+e
                    if cost<best.get(key,99):
                        best[key]=cost
                        if len(samples)<32 and (sum(products.values())%10007==0):
                            word=wa+wb
                            assert len(word)==cost and play(solved,word)==state
                            assert check(state,undo(word),23)==solved
                            samples.append(dict(state=state.hex(),
                                solution=''.join(format(m,'x') for m in undo(word))))
    out=dict(scope='Fixed solved center colors and frame. One nonempty edge bank '
        'word and one nonempty corner bank word, independently conjugated. '
        'Both orders, all moves charged, joint center restoration.',
        input_sha256={str(p.relative_to(HERE.parent)):sha256(p.read_bytes()).hexdigest()
                      for p in (ep,cp)},
        projected_products_after_dedup=dict(products),distinct_pairs=len(best),
        cost_histogram=dict(sorted(Counter(best.values()).items())),
        fixed_center_fibre=11520*239500800,fraction=len(best)/(11520*239500800),
        dual_samples=samples,seconds=round(time.monotonic()-start,3))
    from mixed_piece_join import main as shared_join
    with contextlib.redirect_stdout(io.StringIO()):
        shared=shared_join()
    overlap=len(set(best) & shared)
    out.update(shared_join_distinct=len(shared),shared_overlap=overlap,
               additional_to_shared=len(best)-overlap,
               union_with_shared=len(best)+len(shared)-overlap)
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
