"""Export verified positive receipts from a bounded, possibly incomplete wave."""
import argparse, hashlib, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree, play, frames
from extend23 import check

def main(n):
    p=HERE/f'near-wave{n}'
    plan=json.loads((p/'plan.json').read_text())
    raw=(p/'targets.tsv').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==plan['targets_sha256']
    targets=dict(l.split() for l in raw.decode().splitlines())
    words={}
    for f in sorted(p.glob('direct-*s.tsv')):
        if not f.is_file():continue
        for l in f.read_text().splitlines():
            k,w=l.split()
            assert k in targets and k not in words
            s=bytes.fromhex(targets[k])
            assert hashlib.sha256(s).hexdigest()==k
            v=tuple(int(c,16) for c in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
            words[k]=w
    corners=sorted(corner_tree())
    hits=[];remaining=[]
    for row in plan['rows']:
        b=bytes.fromhex(row['body']);r=row['row'];missing=[]
        for i in row['pending']:
            k=hashlib.sha256(corners[i]+b).hexdigest()
            assert targets[k]==(corners[i]+b).hex()
            if k in words:hits.append((r,i,words[k]))
            else:missing.append(i)
        remaining.append(dict(row=r,missing=missing))
    out=TOP/f'round{n}_hits.tsv'
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(hits))
    if out.exists():assert out.read_text()==text
    else:out.write_text(text)
    report=dict(verified=len(hits),unknown=sum(len(x['missing']) for x in remaining),
                rows=remaining,scope='Only replayed positive indexed receipts. Unknowns have no distance claim.')
    (p/'partial-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k!='rows'})
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('round',type=int);main(a.parse_args().round)
