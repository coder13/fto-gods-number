"""Construct remaining target words via the checked 20-turn solved-body anchor."""
import gzip,hashlib,json,sys,time
from collections import defaultdict,Counter
from operator import itemgetter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,solved,frames,corner_tree
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from global_return_proof import expand
from commuting_finish import reduce_prefix

def main(out,depth):
    tick=time.monotonic()
    folder=HERE/'original-two-target'
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    known={int(l.split()[0]) for l in (folder/'words.tsv').read_text().splitlines()}
    known.update(int(l.split()[0]) for l in (HERE/'original-two-receipts.tsv').read_text().splitlines())
    missing=sorted(set(range(11520))-known)
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    index=defaultdict(list)
    for p,c in ACTIONS:index[body_image(solved[24:],p,c)].append((p,c))
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    routes=[]
    def walk(b,q):
        for p,c in index.get(b,()):
            ip=bytes(p.index(j) for j in identity);ic=bytes(c.index(j) for j in identity)
            forward=tuple(moves.index(step(p,step(m,ip))) for m in moves)
            rename=tuple(forward.index(i) for i in range(16))
            routes.append((q,ip,ic,rename))
        if len(q)<depth:
            for m,g in enumerate(getters):
                if not q or q[-1]%8!=m%8:walk(bytes(g(b)),q+(m,))
    walk(body,())
    routes.sort(key=lambda r:(len(r[0]),r[0]))
    source,_=expand((ROOT/'lower/h200/results/global-return-seeds.tsv').read_bytes())
    assert all(len(w)<=20 for w in source)
    paths=ball(5);found={};bydepth=Counter()
    for i in missing:
        s=corners[i]+body
        for q,ip,ic,rename in routes:
            z=transform(play(s,q),ip,ic)
            assert z[24:]==solved[24:]
            w=source[ci[z[:24]]];v=tuple(rename[m] for m in w)
            sol=reduce_prefix(q,v)
            if len(sol)>23:
                sol=None
                for k in range(min(5-len(q),len(v))+1):
                    u=paths.get(play(identity,q+v[:k]))
                    if u is not None and len(u)+len(v)-k<=23:
                        sol=u+v[k:];break
            if sol is None or len(sol)>23:continue
            assert play(s,sol) in frames
            check(s,sol)
            found[i]=(sol,q,ci[z[:24]]);bydepth[len(q)]+=1;break
    out.mkdir(exist_ok=False)
    with (out/'words.tsv').open('w') as f:
        for i,(w,q,j) in sorted(found.items()):
            print(i,''.join(format(x,'x') for x in w) or '-',
                ''.join(format(x,'x') for x in q) or '-',j,sep='\t',file=f)
    result=dict(initial=len(missing),added=len(found),remaining=len(missing)-len(found),
        routes=len(routes),by_setup_depth=dict(bydepth),seconds=round(time.monotonic()-tick,3),
        scope='20-turn anchor with fully charged setup and checked rewrites; no full-body Lean credit.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--depth',type=int,default=3)
    a=p.parse_args();assert 1<=a.depth<=5;main(a.out.resolve(),a.depth)
