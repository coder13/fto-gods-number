"""Materialize the geometry-selected two-entry target from the original archive."""
import argparse,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
def replacement(paths,pair,w):
    back=tuple(m^8 for m in reversed(pair))
    for k in range(min(5,len(w))+1):
        u=paths.get(play(identity,back+w[:k]))
        if u is not None and len(u)+len(w)-k<=23:return u+w[k:]
    return None

from archive_gap_extension import ARCHIVE,ARCHIVE_SHA
from commuting_finish import reduce_prefix

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out,rank):
    tick=time.monotonic()
    plan=json.loads((HERE/'original-two-plan-four.json').read_text())
    target=bytes.fromhex(plan['selected'][rank]['body'])
    pairs=plan['selected'][rank]['sources'];needed={r for r,m,n in pairs}
    sources={};h=hashlib.sha256();row=0
    with ARCHIVE.open('rb') as f:
        while header:=f.readline():
            h.update(header);tag,b=header.split();assert tag==b'FTO1'
            body=bytes.fromhex(b.decode());words=[]
            for _ in range(11520):
                line=f.readline();assert line;h.update(line)
                if row in needed:
                    w=line.strip()
                    words.append(tuple(int(chr(x),16) for x in w) if w!=b'-' else ())
            if row in needed:sources[row]=(body,words)
            row+=1
    assert h.hexdigest()==ARCHIVE_SHA and set(sources)==needed
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    paths=ball(5);found={}
    for row,m,n in pairs:
        body,words=sources[row];pair=(m,n)
        moved=play(bytes(24)+body,pair)[24:]
        maps=[(a,p,c) for a,(p,c) in enumerate(ACTIONS) if body_image(moved,p,c)==target]
        assert maps
        for act,p,c in maps:
            inv=bytes(p.index(j) for j in identity)
            rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
            for i,(corner,w) in enumerate(zip(corners,words,strict=True)):
                sol=tuple(x^8 for x in reversed(pair))+w if len(w)<=21 else replacement(paths,pair,w)
                if sol is None:
                    back=tuple(x^8 for x in reversed(pair))
                    sol=reduce_prefix(back,w)
                    if len(sol)>23:continue
                    assert play(identity,back+w)==play(identity,sol)
                state=transform(play(corner+body,pair),p,c)
                assert state[24:]==target
                j=ci[state[:24]]
                if j in found:continue
                v=tuple(rename[x] for x in sol)
                assert len(v)<=23 and play(state,v) in frames
                check(state,v);found[j]=(v,row,i,pair,act)
            if len(found)==11520:break
        if len(found)==11520:break
    out.mkdir(exist_ok=False)
    with (out/'words.tsv').open('w') as f,(out/'provenance.tsv').open('w') as g:
        for j,(w,row,i,pair,act) in sorted(found.items()):
            print(j,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
            print(j,row,i,','.join(map(str,pair)),act,sep='\t',file=g)
    (out/'selection.json').write_text(json.dumps(dict(selected_body=target.hex(),
        archive_sha256=ARCHIVE_SHA,plan_sha256=sha((HERE/'original-two-plan-four.json').read_bytes())),indent=2)+'\n')
    result=dict(covered=len(found),missing=11520-len(found),source_bodies=len(needed),
        seconds=round(time.monotonic()-tick,3),scope='One geometry-selected target; charged two-turn prefixes, no direct solve.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--rank',type=int,default=0);a=p.parse_args();main(a.out.resolve(),a.rank)
