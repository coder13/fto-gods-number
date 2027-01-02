"""Select, solve and certify a bounded batch of remaining indexed families."""
import argparse,hashlib,json,os,subprocess,sys,time
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def paths(n):return HERE/f'near-wave{n}'
def prepare(n,size):
    p=paths(n);p.mkdir(exist_ok=False)
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    rows=[l.split() for l in index.read_text().splitlines()]
    known=defaultdict(set)
    import re
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if m and int(m[1])>=n:continue
        for l in f.open():
            r,i=map(int,l.split()[:2]);known[r].add(i)
    complete=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    manifests=[TOP/'residual23/local-bundle-manifest.json',HERE/'waves-family-bundle/manifest.json',
               HERE/'waves-family-bundle63/manifest.json',*HERE.glob('near-wave*/bundle/manifest.json'),*HERE.glob('neighbor-wave*/bundle/manifest.json')]
    for f in manifests:
        complete.update(body_actions(bytes.fromhex(v['body']))[0] for v in json.loads(f.read_text()).values())
    ranks=[]
    for r,row in enumerate(rows):
        b=bytes.fromhex(row[0]);missing=set(map(int,row[3:]))-known[r]
        if not missing or body_actions(b)[0] in complete:continue
        stab=sum(bytes(c[b[j-24]] for j in q[24:])==b for q,c in ACTIONS)
        ranks.append((len(missing)*stab,len(missing),stab,r))
    selected=sorted(ranks)[:size];corners=sorted(corner_tree());records=[];targets={}
    for score,ng,stab,r in selected:
        b=bytes.fromhex(rows[r][0]);pending=sorted(set(map(int,rows[r][3:]))-known[r])
        records.append(dict(row=r,body=b.hex(),pending=pending,stabilizer=stab,score=score))
        for i in pending:
            s=corners[i]+b;k=sha(s);assert k not in targets;targets[k]=s.hex()
    raw=''.join(f'{k}\t{v}\n' for k,v in targets.items())
    (p/'targets.tsv').write_text(raw)
    (p/'plan.json').write_text(json.dumps(dict(round=n,index_sha256=sha(index.read_bytes()),
        targets_sha256=sha(raw.encode()),rows=records,
        selection='Ascending missing representatives × body stabilizer, then missing count, stabilizer and row.'),indent=2)+'\n')
    print('frozen',len(records),'families',len(targets),'targets',flush=True)

def run(n,tables,max_seconds=300):
    p=paths(n);targets=read(p/'targets.tsv');done=set()
    if (p/'prefill.tsv').exists():done.update(read(p/'prefill.tsv'))
    for f in p.glob('direct-*s.tsv'):done.update(read(f))
    assert done<=targets.keys()
    for seconds in (3,15,90,300):
        if seconds>max_seconds:break
        ids=set(targets)-done
        if not ids:break
        out=p/f'direct-{seconds}s.tsv';assert not out.exists()
        idfile=p/f'unknown-before-{seconds}s.ids';idfile.write_text(''.join(k+'\n' for k in sorted(ids)))
        cmd=[sys.executable,'-B',str(TOP/'residual23/direct.py'),str(out),'--tables',tables,
            '--targets',str(p/'targets.tsv'),'--ids',str(idfile),'--ms',str(seconds*1000)]
        t=time.monotonic()
        with (p/f'screen-{seconds}s.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
        found=set(read(out));assert found<=ids;done.update(found)
        print(seconds,'seconds:',len(found),'new,',len(targets)-len(done),'unknown; wall',round(time.monotonic()-t,2),flush=True)
    finish(n)

def finish(n):
    p=paths(n);plan=json.loads((p/'plan.json').read_text())
    assert sha((p/'targets.tsv').read_bytes())==plan['targets_sha256']
    targets=read(p/'targets.tsv');words={}
    if (p/'prefill.tsv').exists():words.update(read(p/'prefill.tsv'))
    for f in sorted(p.glob('direct-*s.tsv')):
        for k,w in read(f).items():
            assert k in targets
            s=bytes.fromhex(targets[k]);v=tuple(int(c,16) for c in w)
            assert sha(s)==k and len(v)<=23 and play(s,v) in frames
            check(s,v)
            if k not in words or len(w)<len(words[k]):words[k]=w
    corners=sorted(corner_tree());records=[];summary=[]
    for row in plan['rows']:
        r=row['row'];b=bytes.fromhex(row['body']);missing=[]
        for i in row['pending']:
            k=sha(corners[i]+b)
            if k not in words:missing.append(i)
            else:records.append((r,i,words[k]))
        summary.append(dict(row=r,remaining=missing))
    (p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    if len(words)==len(targets):
        (TOP/f'round{n}_hits.tsv').write_text(''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(records)))
    print('verified',len(words),'unknown',len(targets)-len(words),'closed',sum(not x['remaining'] for x in summary),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action',choices=['prepare','run','finish']);a.add_argument('round',type=int)
    a.add_argument('--max-seconds',type=int,default=300)
    a.add_argument('--size',type=int,default=12);a.add_argument('--tables',default='/private/tmp/fto-construct23-tables')
    x=a.parse_args()
    if x.action=='prepare':prepare(x.round,x.size)
    elif x.action=='run':run(x.round,x.tables,x.max_seconds)
    else:finish(x.round)
