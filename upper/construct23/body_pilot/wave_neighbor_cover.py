"""Pool certified one-turn entrances into new fixed-body families.

The screen is positive-only. Every offered word must subsequently be replayed
and kernel checked. Target bodies are canonicalized with the full action.
"""
import argparse,gzip,hashlib,json,sys,time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from operator import itemgetter
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,moves,identity,step,play,frames
from neighbor_seeds import ACTIONS
from neighbor_transfer import simplify_any
from extend_gaps import transform
from finalize import body_actions
from extend23 import check

BASE_BUNDLES=(HERE/'waves-family-bundle',HERE/'waves-family-bundle63',HERE/'near-wave67/bundle')
def bundles(stage):
    extra=sorted((*HERE.glob('near-wave*/bundle'),*HERE.glob('neighbor-wave*/bundle')),
                 key=lambda p:int(''.join(c for c in p.parent.name if c.isdigit())))
    result=list(BASE_BUNDLES)
    for p in extra:
        if p not in result:result.append(p)
    if stage is None:return tuple(result)
    selected=[];count=0
    for p in result:
        if count==stage:break
        count+=len(json.loads((p/'manifest.json').read_text()));selected.append(p)
    assert count==stage,(count,stage)
    return tuple(selected)
def sha(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def rename(p):
    inv=bytes(p.index(j) for j in identity)
    return tuple(moves.index(step(inv,step(m,p))) for m in moves)
def main(out,materialize=False,stage=None):
    start=time.monotonic();corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    prior=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        prior.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in json.loads((TOP/'residual23/local-bundle-manifest.json').read_text()).values())
    sources=[]
    for folder in bundles(stage):
        for r,rec in json.loads((folder/'manifest.json').read_text()).items():
            b=bytes.fromhex(rec['body']);prior.add(body_actions(b)[0])
            raw=gzip.decompress((folder/f'{r}.txt.gz').read_bytes())
            assert sha(raw)==rec['ledger_sha256']
            lines=raw.decode().splitlines();assert lines[0]=='FTO1 '+b.hex() and len(lines)==11521
            words=[tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
            sources.append((f'{folder.name}/{r}',b,words))
    routes=defaultdict(list)
    for si,(label,b,words) in enumerate(sources):
        for m in range(16):
            moved=play(bytes(24)+b,(m,))[24:]
            imgs=[(bytes(c[moved[j-24]] for j in p[24:]),p,c) for p,c in ACTIONS]
            target=min(x[0] for x in imgs)
            if target in prior:continue
            for im,p,c in imgs:
                if im==target:routes[target].append((si,m,p,c))
    eligible=[]
    for label,b,words in sources:
        masks=[]
        for w in words:
            assert len(w)<=23
            masks.append(sum(1<<m for m in range(16) if simplify_any(m,w) is not None))
        eligible.append(masks)
    def cover(target,rr,save=False):
        hit={};n=0
        for si,m,p,c in rr:
            get=itemgetter(*(moves[m][j] for j in p[:24]));trans=c+bytes(range(60,256))
            for i,(corner,mask) in enumerate(zip(corners,eligible[si])):
                if not (mask>>m)&1:continue
                dest=ci[bytes(get(corner)).translate(trans)]
                if dest not in hit:hit[dest]=(si,m,p,c,i)
        return hit
    ranked=[]
    for b,rr in routes.items():
        h=cover(b,rr);ranked.append((11520-len(h),b,rr))
    ranked.sort(key=lambda x:(x[0],sha(b'neighbor-cover-v1:'+x[1])))
    result=dict(source_families=len(sources),candidate_body_orbits=len(ranked),
        complete_candidates=sum(n==0 for n,b,r in ranked),
        best=[dict(body=b.hex(),missing=n,routes=len(rr)) for n,b,rr in ranked[:12]],
        seconds=round(time.monotonic()-start,3),
        scope='One-turn entrance and commuting-prefix cancellation from listed certified families. Excludes pinned completed bodies. Uncovered corners remain unknown.')
    out.mkdir(parents=True,exist_ok=False)
    (out/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    if materialize and ranked:
        n,b,rr=ranked[0];h=cover(b,rr)
        with (out/'best-words.tsv').open('w') as f:
            for dest,(si,m,p,c,i) in sorted(h.items()):
                _,src,words=sources[si];w=simplify_any(m,words[i]);assert w is not None
                v=tuple(rename(p)[x] for x in w)
                assert len(v)<=23 and play(corners[dest]+b,v) in frames
                check(corners[dest]+b,v)
                print(dest,''.join(format(x,'x') for x in v) or '-',sep='\t',file=f)
        (out/'best-missing.ids').write_text(''.join(str(i)+'\n' for i in range(11520) if i not in h))
    print(json.dumps({k:v for k,v in result.items() if k!='best'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--materialize',action='store_true')
    p.add_argument('--stage',type=int)
    a=p.parse_args();main(a.output,a.materialize,a.stage)
