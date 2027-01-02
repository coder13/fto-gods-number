"""Exact bulk gather for frozen pair preparation."""
from operator import itemgetter
import producer as R


def setup_job(job, bs):
    idx,lane,tr=job
    z=R.BY_ID[idx]
    q=bytes(24+((z['edge']>>(4*i))&15) for i in range(12))
    a=R.LANES[lane]
    tw=[m for j,m in enumerate(R.B) for _ in range(tr//3**j%3)]
    g=R.play(bytes(24)+q+bytes(24),[a]+tw)[24:36]
    e,h=min((bytes(c[g[i-24]] for i in p[24:36]),h)
            for h,(p,c) in enumerate(R.ACTIONS))
    p,c=R.ACTIONS[h]
    targets=[(i,b) for i,b in enumerate(bs) if b[:12]==e]
    if len(targets)!=4096:
        raise ValueError('target edge count')
    # Original expression is step(inverse(c), step(bytes(24)+b,inverse(p))).
    # All site permutations preserve the edge/centre region.
    indices=tuple(j-24 for j in R.inverse(p)[24:])
    if not all(0<=j<36 for j in indices):
        raise ValueError('body site outside body')
    gather=itemgetter(*indices)
    translation=R.inverse(c)+bytes(196)
    rows=[bytes(gather(b)).translate(translation) for _,b in targets]
    if not all(x[:12]==g for x in rows):
        raise ValueError('transported edge mismatch')
    tind=R.TRIT_EDGES.index(R.play(R.identity,tw)[24:36])
    return a,h,targets,rows,q,tind
