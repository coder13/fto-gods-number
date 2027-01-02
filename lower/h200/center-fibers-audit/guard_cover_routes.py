"""Produce or verify literal two-turn routes for every side partition."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions, moves, play, solved
from guard_cover_smt import S, parts, image


def tables(cover):
    assert cover['status']=='covered'
    P=[list(parts(s)) for s in S]
    ix=[{p:i for i,p in enumerate(ps)} for ps in P]
    group=group_actions()
    side=lambda p,s:next(t for t in range(2) if {p[i] for i in S[s]}==S[t])
    selected=[set(),set()]
    for row in cover['representatives']:
        s,i=row['side'],row['index']
        orbit={(side(p,s),ix[side(p,s)][image(p,P[s][i])]) for p,c in group}
        assert len(orbit)==row['size']
        for t,j in orbit:selected[t].add(j)
    assert len(selected[0])==len(selected[1])
    inverse=[bytes(p.index(i) for i in range(60)) for p in moves]
    nxt=[[[ix[s][image(p,part)] for part in P[s]] for p in inverse] for s in range(2)]
    return P,ix,selected,nxt


def verify(cover,rows):
    P,ix,selected,_=tables(cover)
    assert len(rows)==30800
    seen=set()
    for s,i,w,j in rows:
        assert (s,i) not in seen and j in selected[s] and len(w)<=2
        seen.add((s,i))
        # Any distinct names for the four color classes give the same
        # partition after a move. The opposite side is not consulted.
        x=bytearray(solved)
        for k,t in enumerate(P[s][i]):
            for p in t:x[p]=k
        y=play(bytes(x),w)
        part=tuple(sorted(tuple(sorted(p for p in S[s] if y[p]==k)) for k in range(4)))
        assert ix[s][part]==j
    assert len(seen)==30800


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cover',type=Path)
    ap.add_argument('--write',type=Path)
    ap.add_argument('--verify',type=Path)
    args=ap.parse_args()
    assert bool(args.write)!=bool(args.verify)
    raw=args.cover.read_bytes()
    cover=json.loads(raw)
    if args.verify:
        with gzip.open(args.verify,'rt') as f:obj=json.load(f)
        assert obj['cover_sha256']==sha256(raw).hexdigest()
        rows=obj['routes']
    else:
        P,ix,selected,nxt=tables(cover)
        rows=[]
        for s in range(2):
            for i in range(15400):
                route=None
                if i in selected[s]:route=([],i)
                if route is None:
                    for m in range(16):
                        j=nxt[s][m][i]
                        if j in selected[s]:route=([m],j);break
                if route is None:
                    for m in range(16):
                        for n in range(16):
                            j=nxt[s][n][nxt[s][m][i]]
                            if j in selected[s]:route=([m,n],j);break
                        if route is not None:break
                assert route is not None
                w,j=route
                rows.append([s,i,w,j])
        obj=dict(cover_sha256=sha256(raw).hexdigest(),routes=rows)
    verify(cover,rows)
    if args.write:
        data=(json.dumps(obj,separators=(',',':'))+'\n').encode()
        with args.write.open('xb') as f:
            with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write(data)
    from collections import Counter
    print(json.dumps(dict(verified_routes=len(rows),
          lengths=dict(sorted(Counter(len(w) for _,_,w,_ in rows).items())),
          scope='Side-partition access only. No full-state solution length is established.'),indent=2))


if __name__=='__main__':main()
