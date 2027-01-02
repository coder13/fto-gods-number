"""Replay the matched screen. All solver outputs are positive evidence only."""
import argparse
import subprocess
from sample import *
from math import isfinite

SMOKE=(U/'mixed31/mixed31-late.tsv').read_text().splitlines()[0].split()[0]
EXPECTED='d7ec32d58b569f5908b0173edb8ba1e2517e5cfd106882335c643bd3bcf9a7d7'
STAGES=[('primary',1000),('retry',3000),('follow',8000),('confirm',45000)]

def sample():
    src=OUT/'sample.jsonl'
    require(sha256(src.read_bytes()).hexdigest()==EXPECTED,'sample changed')
    return list(map(json.loads,src.read_text().splitlines()))

def run(rows,exe,limit,path):
    data='\n'.join([SMOKE]+[r['raw'] for r in rows])+'\n'
    with path.open('x') as f:
        subprocess.run([exe,ROOT/'data/upper/local-tables',str(limit)],input=data,
                       text=True,stdout=f,check=True)

def read(rows,path,limit):
    lines=path.read_text().splitlines()
    require(lines[0]=='ready' and lines[1].startswith(SMOKE+'\t'),'warmup')
    results={}
    for r,line in zip(rows,lines[2:],strict=True):
        raw,t,n,leaves,count,opt,w=line.split('\t')
        require(raw==r['raw'] and opt=='false' and int(n)>0 and isfinite(float(t))
                and float(t)>=0,'solver mismatch')
        if w=='-':w=''
        require(all(m in FACES.values() for m in w.split()),'unknown turn')
        moves=turn(w)
        if moves:
            replay(physical(raw),moves)
            # Independently replay from the exact legal scramble handed off.
            s=physical_play(stickers32.SOLVED,[int(m,16) for m in r['scramble']],physical_maps())
            require(convert.project(s).hex()==r['state'],'target')
            replay(s,moves)
        k=len(moves) or None
        status='short' if k and k<=23 else 'timeout'
        require(status=='short' or float(t)>=limit/1000-.005,'premature exit')
        require(bool(moves)==bool(int(count)),'omitted incumbent')
        results[r['id']]=dict(status=status,turns=k,word=w,nodes=int(n),leaves=int(leaves),
                              solutions=int(count),seconds=float(t),limit_ms=limit)
    return results

def agenda(rows,prev):
    return [r for r in rows if prev[r['id']]['status']=='timeout']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    p.add_argument('--prior',type=Path,nargs='+',default=[],
                   help='ordered earlier logs from this same trial')
    p.add_argument('--probe',type=Path)
    a=p.parse_args()
    rows=sample()
    require(len(a.prior)<len(STAGES),'too many rounds')
    for path,(_,budget) in zip(a.prior,STAGES):
        rows=agenda(rows,read(rows,path,budget))
    limit=STAGES[len(a.prior)][1]
    if a.probe:run(rows,a.probe,limit,a.path)
    report=read(rows,a.path,limit)
    print('verified',len(report),'outcomes',Counter(x['turns'] for x in report.values()))
    print('seconds',round(sum(x['seconds'] for x in report.values()),3))

if __name__=='__main__':main()
