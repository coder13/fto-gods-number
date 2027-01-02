"""Use the larger frozen original archive to extend only unresolved two-entry gaps.

The archive is streamed; no individual search is performed. Source routes
are selected by body geometry before any solution word is inspected.
"""
import argparse,gzip,hashlib,json,sys,time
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
from commuting_finish import reduce_prefix
ARCHIVE=ROOT/'data/family-wave/reach/complete.txt'
ARCHIVE_SHA='3949cc0f2a149bb9b4b10972f609d722e170dad4387faca8361810dd068076c7'
def sha(b):return hashlib.sha256(b).hexdigest()
def main(out,depth):
    tick=time.monotonic()
    manifest=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    excluded={bytes.fromhex(v['body']) for v in manifest.values()}
    masks=json.loads((HERE/'two-entry-masks/manifest.json').read_text())['candidates']
    targets=[(r['candidate'],bytes.fromhex(r['body'])) for r in masks if r['missing']]
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    missing={}
    for n,b in targets:
        raw=(HERE/f'two-entry-masks/{n}.missing.bin').read_bytes()
        assert sha(raw)==masks[n]['mask_sha256']
        missing[n]=[i for i in range(11520) if raw[i//8]>>(i%8)&1]
    # Hash and index original bodies without retaining their words.
    bodies={};h=hashlib.sha256()
    with ARCHIVE.open('rb') as f:
        row=0
        while header:=f.readline():
            h.update(header);tag,b=header.split();assert tag==b'FTO1'
            body=bytes.fromhex(b.decode());bodies[row]=body
            for _ in range(11520):
                line=f.readline();assert line;h.update(line)
            row+=1
    assert h.hexdigest()==ARCHIVE_SHA and row==1448
    index=defaultdict(list)
    for row,b in bodies.items():
        if b in excluded:continue
        for p,c in ACTIONS:index[body_image(b,p,c)].append((row,p,c))
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    routes={}
    for n,body in targets:
        hits=[]
        def walk(b,w):
            for row,p,c in index.get(b,()):
                ip=bytes(p.index(j) for j in identity)
                ic=bytes(c.index(j) for j in identity)
                forward=tuple(moves.index(step(p,step(q,ip))) for q in moves)
                rename=tuple(forward.index(i) for i in range(16))
                hits.append((w,row,ip,ic,rename))
            if len(w)<depth:
                for m,g in enumerate(getters):
                    if not w or w[-1]%8!=m%8:walk(bytes(g(b)),w+(m,))
        walk(body,())
        routes[n]=sorted(hits,key=lambda x:(len(x[0]),x[0],x[1]))
    needed={row for rs in routes.values() for _,row,_,_,_ in rs}
    sources={}
    with ARCHIVE.open('rb') as f:
        for row in range(1448):
            tag,b=f.readline().split();assert tag==b'FTO1' and bytes.fromhex(b.decode())==bodies[row]
            if row in needed:
                sources[row]=[tuple(int(c,16) for c in f.readline().decode().strip()) for _ in range(11520)]
            else:
                for _ in range(11520):f.readline()
    assert set(sources)==needed
    paths=ball(5)
    out.mkdir(exist_ok=False)
    results=[]
    for n,body in targets:
        found={}
        for i in missing[n]:
            s=corners[i]+body
            for q,row,ip,ic,rename in routes[n]:
                z=transform(play(s,q),ip,ic)
                assert z[24:]==bodies[row] and z[:24] in ci
                w=sources[row][ci[z[:24]]]
                assert len(w)<=23 and play(z,w) in frames
                v=tuple(rename[m] for m in w)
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
                found[i]=(sol,q,row);break
        with (out/f'{n}.tsv').open('w') as f:
            for i,(w,q,row) in sorted(found.items()):
                print(i,''.join(format(x,'x') for x in w) or '-',row,
                      ''.join(format(x,'x') for x in q) or '-',sep='\t',file=f)
        results.append(dict(candidate=n,initial=len(missing[n]),routes=len(routes[n]),
            added=len(found),remaining=len(missing[n])-len(found)))
    result=dict(archive_sha256=ARCHIVE_SHA,archive_bodies=1448,excluded_source_bodies=len(excluded),
        depth=depth,prefix_ball_depth=5,source_bodies_used=len(needed),reports=results,
        completed=sum(r['remaining']==0 for r in results),seconds=round(time.monotonic()-tick,3),
        scope='Post-hoc extension of the 17 frozen incomplete bodies; no new proof credit until full-body Lean checks.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='reports'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--depth',type=int,default=3)
    a=p.parse_args();assert 1<=a.depth<=4;main(a.out.resolve(),a.depth)
