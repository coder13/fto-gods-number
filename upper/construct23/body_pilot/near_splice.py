"""Transfer newly certified near-family words into other indexed gaps."""
from collections import defaultdict
from functools import lru_cache
import argparse,hashlib,json,sys,time,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,identity,moves,step,play,frames
from neighbor_seeds import ACTIONS,TAIL,simplify_neighbor
from extend_gaps import transform
from two_turn import candidates
from extend23 import check

@lru_cache(None)
def mapping(p):
    inv=bytes(p.index(j) for j in identity)
    return tuple(moves.index(step(inv,step(m,p))) for m in moves)

def main(round_no=54, source_rounds=(52,53), third=False):
    start=time.monotonic();corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    bodies=[bytes.fromhex(r[0]) for r in rows]
    known=set();sources=[]
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        match=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if match and int(match[1])>=round_no:continue
        for l in f.open():
            r,i,w=l.split();r,i=int(r),int(i);known.add((r,i))
            if match and int(match[1]) in source_rounds:
                sources.append((corners[i]+bodies[r],tuple(int(c,16) for c in w)))
    pending={(r,int(i)) for r,row in enumerate(rows) for i in row[3:]}-known
    images={};stabs=defaultdict(list)
    for r,b in enumerate(bodies):
        for p,c in ACTIONS:
            im=bytes(c[b[j-24]] for j in p[24:])
            # p,c maps the indexed frame to im.
            if im==b:stabs[r].append((p,c))
            if im not in images:images[im]=(r,p,c)
    found={};probes=0
    def offer(x,w):
        nonlocal probes
        probes+=1
        hit=images.get(x[24:])
        if hit is None:return
        r,p,c=hit
        ip=tuple(p.index(j) for j in range(60))
        ic=bytes(c.index(j) for j in range(60))+TAIL
        y=transform(x,ip,ic[:60])
        assert y[24:]==bodies[r]
        i,q,d=min((ci[transform(y,q,d)[:24]],q,d) for q,d in stabs[r])
        if (r,i) not in pending or (r,i) in found:return
        v=tuple(mapping(q)[mapping(ip)[m]] for m in w)
        s=corners[i]+bodies[r]
        assert len(v)<=23 and play(s,v) in frames
        check(s,v);found[r,i]=''.join(format(m,'x') for m in v)
    for s,w in sources:
        assert len(w)<=23 and play(s,w) in frames
        for m in range(16):
            v=simplify_neighbor(m,w,True)
            if v is not None:offer(play(s,(m,)),tuple(v))
        for a,b,v in candidates(w[:3],len(w)):
            sol=v+w[3:]
            assert len(sol)<=23
            x=play(s,(b^8,a^8))
            offer(x,sol)
            if third:
                for m in range(16):
                    v2=simplify_neighbor(m,sol,True)
                    if v2 is not None:offer(play(x,(m,)),tuple(v2))
    out=TOP/f'round{round_no}_hits.tsv'
    text=''.join(f'{r}\t{i}\t{w}\n' for (r,i),w in sorted(found.items()))
    if out.exists():assert out.read_text()==text
    elif text:out.write_text(text)
    result=dict(sources=len(sources),probes=probes,new_indexed=len(found),
        touched_rows=len({r for r,i in found}),seconds=round(time.monotonic()-start,3),
        source_rounds=list(source_rounds),third=third,scope='One- and two-turn splice, optionally one further neighbor, against listed indexed hits. No live external inventories.')
    report=HERE/f'near-splice{round_no}.json'
    if not report.exists():report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--round',type=int,default=54)
    ap.add_argument('--sources',type=int,nargs='+',default=[52,53])
    ap.add_argument("--third",action="store_true")
    a=ap.parse_args();assert all(n<a.round for n in a.sources)
    main(a.round,tuple(a.sources),a.third)
