"""Extract previous panel words at project revision 2d7c564c. Keep shortest by body and corner."""
from pathlib import Path
import os,json,gzip
root=Path(__file__).resolve().parent.parent
H=Path(os.environ.get('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
D=H/'center-fibers-audit'
keep={}
def add(s,n,i,w):
    k=(int(s),int(n),int(i))
    if k not in keep or len(keep[k])>len(w):keep[k]=w
for line in gzip.open(D/'four-run-body-panel.tsv.gz','rt'):
    a,b,c,d,w=line.split()
    add(a,b,c,w)
for r in json.loads((H/'results/global-checker-five-run-join.json').read_text())['bodies']:
    for line in gzip.open(H/f"results/global-checker-five-run-s{r['slice']}.tsv.gz",'rt'):
        t=line.split()
        if t[1]!='-':add(r['slice'],r['sample'],t[0],t[-1])
receipt={r['id']:r for r in map(json.loads,gzip.open(D/'pi-panel-receipts.jsonl.gz','rt'))}
sources=[v['verified'] for v in json.loads((D/'pi-panel-extra-witnesses.json').read_text())]
sources+=[[r for r in receipt.values() if r['status']=='verified'],json.loads((D/'pi-window-shortening.json').read_text())['improved_witnesses']]
for rows in sources:
    for x in rows:
        r=receipt[x['id']];add(r['slice'],r['sample'],r['corner'],x['word'])
assert len(keep)==8739 and sum(len(v)<=21 for v in keep.values())==463
raw=''.join(f'{s}/{n}\t{i}\t{w}\n' for (s,n,i),w in sorted(keep.items())).encode()
(root/'audit/previous.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
