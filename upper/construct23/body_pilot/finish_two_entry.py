"""Try existing archived parents for the few remaining two-entry union gaps."""
import gzip,hashlib,json,sys,time
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    tick=time.monotonic()
    reports=json.loads((HERE/'two-entry-union.json').read_text())['reports']
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    index=defaultdict(list)
    for row,rec in bank.items():
        b=bytes.fromhex(rec['body'])
        for p,c in ACTIONS:index[body_image(b,p,c)].append((row,p,c))
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    paths=ball(5);sources={};results=[]
    out=HERE/'two-entry-finish';out.mkdir(exist_ok=False)
    for n,r in enumerate(reports):
        if not r['union_missing']:continue
        body=bytes.fromhex(r['body']);routes=[]
        def walk(b,w):
            for row,p,c in index.get(b,()):
                ip=bytes(p.index(j) for j in identity)
                ic=bytes(c.index(j) for j in identity)
                forward=tuple(moves.index(step(p,step(q,ip))) for q in moves)
                rename=tuple(forward.index(i) for i in range(16))
                routes.append((w,row,ip,ic,rename))
            if len(w)<3:
                for m,g in enumerate(getters):
                    if not w or w[-1]%8!=m%8:walk(bytes(g(b)),w+(m,))
        walk(body,())
        routes.sort(key=lambda x:(len(x[0]),x[0],int(x[1])))
        for _,row,_,_,_ in routes:
            if row in sources:continue
            raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
            assert sha(raw)==bank[row]['ledger_sha256']
            lines=raw.decode().splitlines()
            sources[row]=(bytes.fromhex(bank[row]['body']),
                [tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]])
        found={}
        for i in r['missing_indices']:
            s=corners[i]+body
            for q,row,ip,ic,rename in routes:
                z=transform(play(s,q),ip,ic);b,words=sources[row]
                assert z[24:]==b and z[:24] in ci
                w=words[ci[z[:24]]]
                assert len(w)<=23 and play(z,w) in frames
                v=tuple(rename[m] for m in w);sol=q+v
                if len(sol)>23:
                    sol=None
                    for k in range(min(5-len(q),len(v))+1):
                        u=paths.get(play(identity,q+v[:k]))
                        if u is not None and len(u)+len(v)-k<=23:
                            sol=u+v[k:];break
                if sol is None:continue
                assert len(sol)<=23 and play(s,sol) in frames
                check(s,sol)
                found[i]=(sol,q,row);break
        with (out/f'{n}.tsv').open('w') as f:
            for i,(w,q,row) in sorted(found.items()):
                print(i,''.join(format(x,'x') for x in w) or '-',row,
                    ''.join(format(x,'x') for x in q) or '-',sep='\t',file=f)
        results.append(dict(candidate=n,initial=r['union_missing'],routes=len(routes),
            added=len(found),remaining=r['union_missing']-len(found)))
    result=dict(reports=results,completed=sum(r['remaining']==0 for r in results),
        seconds=round(time.monotonic()-tick,3),
        scope='Post-hoc search on residuals only, using archived sources and charged entrances; Lean credit requires full-body certification.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='reports'},indent=2))
if __name__=='__main__':main()
