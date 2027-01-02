"""Transport a fixed-body witness ledger through its exact symmetry stabilizer."""
import argparse,gzip,hashlib,json,time
from pathlib import Path
from corner_kernel_report import check
from model import group_actions,step
from extend23 import rename

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);t=time.perf_counter()
    with gzip.open(a.source,'rt') as f:rows=[l.rstrip('\n').split('\t') for l in f]
    states=[bytes.fromhex(x) for _,x,w in rows]
    words=[tuple(int(c,16) for c in w) for _,x,w in rows]
    body=states[0][24:];assert all(x[24:]==body for x in states)
    actions=[(i,p,c) for i,(p,c) in enumerate(group_actions())
             if step(states[0],p).translate(c+bytes(196))[24:]==body]
    prior=set(states);new={};group=group_actions()
    for i,x in enumerate(states):
        for g,p,c in actions:
            y=step(x,p).translate(c+bytes(196))
            if y in prior:continue
            if y not in new:new[y]=(i,g)
    digest=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as f:
        for y,(i,g) in sorted(new.items()):
            p,c=group[g];w=tuple(rename(p,words[i]));check(y,w)
            line=(y.hex()+'\t'+''.join(f'{m:x}' for m in w)+f'\t{i}\t{g}\n').encode()
            f.write(line);digest.update(line)
    report=dict(source_rows=len(states),body_stabilizer=len(actions),new_vs_source=len(new),
                total_s=time.perf_counter()-t,witness_sha256=digest.hexdigest(),
                scope='Only actions preserving the exact visible body. Every new witness dual-replayed.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
