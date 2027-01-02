"""Select four distinct independent-region bodies and a fixed corner order."""
import argparse
import gzip
import hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
REGION=HERE.parent/'residual23/independent'

def digest(s): return hashlib.sha256(s).hexdigest()
def table(name):
    p=REGION/name
    raw=p.read_bytes() if p.exists() else gzip.decompress((REGION/(name+'.gz')).read_bytes())
    return {int(i):bytes.fromhex(v) for i,v in (l.split() for l in raw.decode().splitlines())}

def generate(out,n):
    bodies=table('bodies.tsv'); corners=table('corners.tsv')
    used={int(e)*256+int(b) for _,e,b,c in (l.split() for l in (REGION/'provenance.tsv').read_text().splitlines())}
    order=sorted(set(bodies)-used,key=lambda i:digest(f'body-pilot-v1:{i}'.encode()))
    selected=[]; edges=set()
    for i in order:
        if i//256 not in edges:
            selected.append(i); edges.add(i//256)
        if len(selected)==4: break
    assert len(selected)==4
    corner_order=sorted(corners,key=lambda i:digest(f'corner-pilot-v1:{i}'.encode()))
    out.mkdir(parents=True,exist_ok=True)
    (out/'bodies.tsv').write_text(''.join(f'{i}\t{i//256}\t{i%256}\n' for i in selected))
    with (out/'targets.tsv').open('w') as f, (out/'coordinates.tsv').open('w') as g:
        for c in corner_order[:n]:
            for b in selected:
                s=corners[c]+bodies[b]
                assert len(s)==60
                key=digest(s)
                print(key,s.hex(),sep='\t',file=f)
                print(key,b,c,sep='\t',file=g)
    print('bodies',selected,'corners per body',n,'targets',4*n)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--corners',type=int,default=64)
    a=p.parse_args(); assert 0<a.corners<=11520;generate(a.out,a.corners)
