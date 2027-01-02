"""Freeze and certify a bounded batch of nearly complete indexed families."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TOP=HERE.parent
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical
from extend23 import check

ROWS=(632,189,199,203,251,370,608,380,549,551,644,659)
FOLDER=HERE/'near-batch57'
def sha(b):return hashlib.sha256(b).hexdigest()

def prepare():
    FOLDER.mkdir(exist_ok=True)
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    rows=[l.split() for l in index.read_text().splitlines()]
    hits={}
    files=[TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*sorted(TOP.glob('*_hits.tsv'))]
    for f in files:
        if f.name=='round57_hits.tsv':continue
        for l in f.open():
            a=l.split();hits.setdefault(int(a[0]),set()).add(int(a[1]))
    corners=sorted(corner_tree()); records=[];targets=[];keys=set()
    for r in ROWS:
        b=bytes.fromhex(rows[r][0]);g=set(map(int,rows[r][3:]))
        assert hits.get(r,set())<=g
        pending=sorted(g-hits.get(r,set()))
        records.append(dict(row=r,body=b.hex(),gaps=sorted(g),pending=pending))
        for i in pending:
            s=corners[i]+b;k=canonical(s);assert k not in keys;keys.add(k)
            targets.append((sha(s),s.hex()))
    raw=''.join(f'{k}\t{s}\n' for k,s in targets)
    (FOLDER/'targets.tsv').write_text(raw)
    (FOLDER/'manifest.json').write_text(json.dumps(dict(index_sha256=sha(index.read_bytes()),
        targets_sha256=sha(raw.encode()),rows=records,
        scope='Frozen local indexed gaps; no claim about other live inventories.'),indent=2)+'\n')
    print('frozen',len(records),'families',len(targets),'targets')

def finish():
    manifest=json.loads((FOLDER/'manifest.json').read_text())
    raw=(FOLDER/'targets.tsv').read_bytes();assert sha(raw)==manifest['targets_sha256']
    targets=dict(l.split() for l in raw.decode().splitlines());words={}
    for name in ('direct-3s.tsv','direct-15s.tsv','direct-90s.tsv','direct-300s.tsv'):
        f=FOLDER/name
        if not f.exists():continue
        for l in f.read_text().splitlines():
            k,w=l.split();assert k in targets and k not in words
            s=bytes.fromhex(targets[k]);assert sha(s)==k
            v=tuple(int(c,16) for c in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v);words[k]=w
    corners=sorted(corner_tree());records=[];summary=[]
    for row in manifest['rows']:
        r=row['row'];b=bytes.fromhex(row['body']);missing=[]
        for i in row['pending']:
            k=sha(corners[i]+b)
            if k not in words:missing.append(i)
            else:records.append((r,i,words[k]))
        summary.append(dict(row=r,new=len(row['pending'])-len(missing),remaining=missing))
    (FOLDER/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('verified',len(words),'remaining',len(targets)-len(words),'closed',sum(not r['remaining'] for r in summary))
    if len(words)==len(targets):
        (TOP/'round57_hits.tsv').write_text(''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(records)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','finish']);a=p.parse_args()
    (prepare if a.action=='prepare' else finish)()
