"""Try short charged entrances from the original archive for one selected body."""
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
from commuting_finish import reduce_prefix
from archive_gap_extension import ARCHIVE,ARCHIVE_SHA

def main(out):
    tick=time.monotonic()
    folder=HERE/'original-two-target'
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    known=dict(l.split() for l in (folder/'words.tsv').read_text().splitlines())
    missing=sorted(set(range(11520))-set(map(int,known)))
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    index=defaultdict(list);bodies={};h=hashlib.sha256();row=0
    with ARCHIVE.open('rb') as f:
        while header:=f.readline():
            h.update(header);tag,raw=header.split();assert tag==b'FTO1'
            b=bytes.fromhex(raw.decode());bodies[row]=b
            for p,c in ACTIONS:index[body_image(b,p,c)].append((row,p,c))
            for _ in range(11520):h.update(f.readline())
            row+=1
    assert row==1448 and h.hexdigest()==ARCHIVE_SHA
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    routes=[]
    def walk(b,q):
        for row,p,c in index.get(b,()):
            ip=bytes(p.index(j) for j in identity)
            ic=bytes(c.index(j) for j in identity)
            forward=tuple(moves.index(step(p,step(m,ip))) for m in moves)
            rename=tuple(forward.index(i) for i in range(16))
            routes.append((q,row,ip,ic,rename))
        if len(q)<3:
            for m,g in enumerate(getters):
                if not q or q[-1]%8!=m%8:walk(bytes(g(b)),q+(m,))
    walk(body,())
    routes.sort(key=lambda r:(len(r[0]),r[0],r[1]))
    needed={r for q,r,_,_,_ in routes};sources={}
    with ARCHIVE.open('rb') as f:
        for row in range(1448):
            header=f.readline();assert header.startswith(b'FTO1 ')
            if row in needed:
                sources[row]=[tuple(int(chr(x),16) for x in f.readline().strip()) for _ in range(11520)]
            else:
                for _ in range(11520):f.readline()
    paths=ball(5);found={}
    for i in missing:
        s=corners[i]+body
        for q,row,ip,ic,rename in routes:
            z=transform(play(s,q),ip,ic)
            assert z[24:]==bodies[row]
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
    out.mkdir(exist_ok=False)
    with (out/'words.tsv').open('w') as f:
        for i,(w,q,row) in sorted(found.items()):
            print(i,''.join(format(x,'x') for x in w) or '-',row,
                  ''.join(format(x,'x') for x in q) or '-',sep='\t',file=f)
    result=dict(initial=len(missing),added=len(found),remaining=len(missing)-len(found),
        routes=len(routes),source_bodies=len(needed),seconds=round(time.monotonic()-tick,3),
        scope='Post-hoc extension of one geometry-selected target using original archive.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);main(p.parse_args().out.resolve())
