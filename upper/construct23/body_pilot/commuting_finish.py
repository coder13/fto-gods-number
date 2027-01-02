"""Try unbounded commuting-prefix reductions on the remaining frozen gaps.

Routes are charged at their actual length. No individual solver is called.
"""
import argparse,gzip,hashlib,json,sys,time
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_transfer import body_image
from neighbor_seeds import ACTIONS,COMMUTES
from extend_gaps import transform
from extend23 import check

def prepend(m,w):
    for i,b in enumerate(w):
        if m%8==b%8:
            return w[:i]+(((m^8),) if m==b else ())+w[i+1:]
        if not COMMUTES[m][b]:break
    return (m,)+w

def reduce_prefix(q,w):
    for m in reversed(q):w=prepend(m,w)
    return w

def sha(b):return hashlib.sha256(b).hexdigest()
def main(depth):
    tick=time.monotonic()
    reports=json.loads((HERE/'two-entry-union.json').read_text())['reports']
    prior={r['candidate']:r for r in json.loads((HERE/'two-entry-finish/result.json').read_text())['reports']}
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    index=defaultdict(list)
    for row,rec in bank.items():
        b=bytes.fromhex(rec['body'])
        for p,c in ACTIONS:index[body_image(b,p,c)].append((row,p,c))
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    sources={}
    out=HERE/f'commuting-finish-d{depth}';out.mkdir(exist_ok=False)
    results=[]
    for n,r in enumerate(reports):
        if n not in prior or not prior[n]['remaining']:continue
        already={int(l.split()[0]) for l in (HERE/f'two-entry-finish/{n}.tsv').read_text().splitlines()}
        missing=sorted(set(r['missing_indices'])-already)
        assert len(missing)==prior[n]['remaining']
        body=bytes.fromhex(r['body']);routes=[]
        def walk(b,w):
            for row,p,c in index.get(b,()):
                ip=bytes(p.index(j) for j in identity)
                ic=bytes(c.index(j) for j in identity)
                forward=tuple(moves.index(step(p,step(q,ip))) for q in moves)
                rename=tuple(forward.index(i) for i in range(16))
                routes.append((w,row,ip,ic,rename))
            if len(w)<depth:
                for m,g in enumerate(getters):
                    if not w or w[-1]%8!=m%8:walk(bytes(g(b)),w+(m,))
        walk(body,())
        routes.sort(key=lambda x:(len(x[0]),x[0],int(x[1])))
        found={}
        for i in missing:
            s=corners[i]+body
            for q,row,ip,ic,rename in routes:
                z=transform(play(s,q),ip,ic)
                if row not in sources:
                    raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
                    assert sha(raw)==bank[row]['ledger_sha256']
                    sources[row]=[tuple(int(c,16) for c in w) if w!='-' else ()
                                  for w in raw.decode().splitlines()[1:]]
                assert z[24:]==bytes.fromhex(bank[row]['body'])
                w=sources[row][ci[z[:24]]]
                assert play(z,w) in frames
                v=tuple(rename[m] for m in w)
                sol=reduce_prefix(q,v)
                if len(sol)>23:continue
                assert play(identity,q+v)==play(identity,sol)
                assert play(s,sol) in frames
                check(s,sol)
                found[i]=(sol,q,row);break
        with (out/f'{n}.tsv').open('w') as f:
            for i,(w,q,row) in sorted(found.items()):
                print(i,''.join(format(x,'x') for x in w) or '-',row,
                      ''.join(format(x,'x') for x in q) or '-',sep='\t',file=f)
        results.append(dict(candidate=n,initial=len(missing),added=len(found),
                            remaining=len(missing)-len(found),routes=len(routes)))
    result=dict(depth=depth,reports=results,completed=sum(r['remaining']==0 for r in results),
        seconds=round(time.monotonic()-tick,3),
        scope='Existing parent words and exact commuting reductions only; no new direct search.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='reports'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--depth',type=int,default=3)
    a=p.parse_args();assert 1<=a.depth<=4;main(a.depth)
