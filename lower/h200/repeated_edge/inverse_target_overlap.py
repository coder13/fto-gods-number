"""Measure inverse inventory yield on an explicit id/state target list."""
import argparse, gzip, hashlib, json, time
from pathlib import Path
from quotient_audit import EdgeCanonical, key
from extend23 import check, inverse, rename

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('targets',type=Path,help='TSV: id, 60-byte state hex')
    p.add_argument('inventory',type=Path,help='inverse witnesses.tsv.gz')
    p.add_argument('output',type=Path)
    p.add_argument('--demand-queue',action='store_true',help='gzip demand queue: state in last column, label by row index')
    a=p.parse_args();start=time.perf_counter()
    c=EdgeCanonical();targets={}
    lines=(gzip.open(a.targets,'rt').read() if a.demand_queue else a.targets.read_text()).splitlines()
    for i,line in enumerate(lines):
        label,raw=(str(i),line.split()[-1]) if a.demand_queue else line.split()[:2]
        x=bytes.fromhex(raw);assert len(x)==60
        k,g,h=key(c,x);targets.setdefault(k,[]).append((label,x,g))
    hits=[];scanned=0
    with gzip.open(a.inventory,'rt') as f:
        for line in f:
            raw,w,*_=line.split();k=bytes.fromhex(raw);scanned+=1
            if k not in targets:continue
            w=tuple(int(m,16) for m in w)
            for label,x,g in targets[k]:
                v=rename(inverse(c.can.group[g][0]),w)
                check(x,v)
                hits.append((label,x.hex(),''.join(f'{m:x}' for m in v)))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'hits.tsv').write_text(''.join('\t'.join(row)+'\n' for row in sorted(hits)))
    result=dict(target_rows=sum(map(len,targets.values())),target_classes=len(targets),
                inventory_rows=scanned,hit_rows=len(hits),hit_classes=len({x for _,x,_ in hits}),
                targets_sha256=hashlib.sha256(a.targets.read_bytes()).hexdigest(),
                inventory_sha256=hashlib.sha256(a.inventory.read_bytes()).hexdigest(),
                seconds=time.perf_counter()-start,
                scope='Only the supplied target list and inverse inventory; hits dual-replayed.')
    (a.output/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
