"""Post-hoc test of multiple existing parents for the 966 held-out gaps."""
import argparse,gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from neighbor_transfer import ball,body_image

def sha(b):return hashlib.sha256(b).hexdigest()
def main(depth):
    assert 1<=depth<=4
    tick=time.monotonic()
    folder=HERE/'heldout204'
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    known={int(l.split()[0]) for l in (folder/'words.tsv').read_text().splitlines()}
    missing=set(range(11520))-known
    manifest=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    index={}
    for row,rec in manifest.items():
        b=bytes.fromhex(rec['body'])
        for p,c in ACTIONS:
            index.setdefault(body_image(b,p,c),[]).append((row,p,c))
    getters=[tuple(j-24 for j in m[24:]) for m in moves]
    from operator import itemgetter
    getters=[itemgetter(*g) for g in getters]
    routes=[]
    def walk(b,w):
        for row,p,c in index.get(b,()):
            ip=bytes(p.index(j) for j in identity)
            ic=bytes(c.index(j) for j in identity)
            rename=[moves.index(step(p,step(q,ip))) for q in moves]
            rev={v:i for i,v in enumerate(rename)}
            assert len(rev)==16
            routes.append((w,row,ip,ic,rev))
        if len(w)<depth:
            for m,g in enumerate(getters):
                if not w or w[-1]%8!=m%8:walk(bytes(g(b)),w+(m,))
    walk(body,())
    routes.sort(key=lambda x:(len(x[0]),x[0],int(x[1])))
    sources={}
    bundle=HERE.parent/'families/bundle'
    for _,row,_,_,_ in routes:
        if row in sources:continue
        raw=gzip.decompress((bundle/f'{row}.txt.gz').read_bytes())
        assert sha(raw)==manifest[row]['ledger_sha256']
        lines=raw.decode().splitlines()
        tag,b=lines[0].split()
        assert tag=='FTO1' and b==manifest[row]['body'] and len(lines)==11521
        words=[tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
        sources[row]=(bytes.fromhex(b),words)
    paths=ball(5)
    found={};stats=Counter()
    for i in sorted(missing):
        s=corners[i]+body
        for q,row,ip,ic,rev in routes:
            z=transform(play(s,q),ip,ic)
            b,words=sources[row]
            assert z[24:]==b and z[:24] in ci
            j=ci[z[:24]];w=words[j]
            assert len(w)<=23 and play(z,w) in frames
            v=tuple(rev[m] for m in w)
            sol=q+v
            if len(sol)>23:
                sol=None
                for k in range(0,min(5-len(q),len(v))+1):
                    u=paths.get(play(identity,q+v[:k]))
                    if u is not None and len(u)+len(v)-k<=23:
                        sol=u+v[k:];break
            if sol is None:continue
            assert len(sol)<=23 and play(s,sol) in frames
            check(s,sol)
            found[i]=(sol,q,row,j)
            stats[row]+=1
            break
    out=folder/f'supplement-d{depth}'
    out.mkdir(exist_ok=False)
    with (out/'words.tsv').open('w') as f,(out/'provenance.tsv').open('w') as g:
        for i,(w,q,row,j) in sorted(found.items()):
            print(i,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
            print(i,''.join(format(x,'x') for x in q) or '-',row,j,sep='\t',file=g)
    result=dict(initial=len(known),initial_missing=len(missing),routes=len(routes),
        source_bodies=len(sources),additional=len(found),remaining=len(missing)-len(found),
        owners=dict(stats),seconds=round(time.monotonic()-tick,3),
        scope='Post-hoc multi-parent supplement; excludes source construction and Lean replay.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--depth',type=int,default=3)
    main(p.parse_args().depth)
