"""Bounded inverse-scramble expansion of the frozen 48-pair inventory."""
import argparse, csv, gzip, hashlib, json, time
from collections import Counter
from pathlib import Path
from quotient_audit import EdgeCanonical, key
from replay_bench import fast
from extend23 import check, inverse, rename
from audit_rows import native_end
from model import rotations, solved, frames, step, play, undo

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path);p.add_argument('baseline',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--prior',type=Path,action='append',default=[])
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter()
    manifest=json.loads((a.inventory/'manifest.json').read_text())
    files=[a.inventory/f'pair-{i:02}'/'verified.tsv.gz' for i in range(48)]
    for f in files:
        assert sha(f)==manifest['files'][str(f.relative_to(a.inventory))]
    c=EdgeCanonical()
    prior=set()
    for f in [a.baseline,*a.prior]:
        with gzip.open(f,'rt') as stream:
            for line in stream:
                fields=line.split()
                # Baseline is hash/state/scramble; prior files are
                # state-first exports. Canonicalize even pre-canonical inputs.
                raw=fields[1] if f==a.baseline else fields[0]
                x=bytes.fromhex(raw);assert len(x)==60
                prior.add(key(c,x)[0])
    prior_s=time.perf_counter()-start
    original=set();sources=0;controls=0
    with fast(True):
        for f in files:
            with gzip.open(f,'rt') as stream:
                for row in csv.DictReader(stream,delimiter='\t'):
                    x=bytes.fromhex(row['position'])
                    w=tuple(int(v,16) for v in row['solution'])
                    assert len(w)<=23
                    check(x,w)
                    k,i,h=key(c,x)
                    if sources%10000==0:
                        assert c.can.key(x)==(k,i)
                        controls+=1
                    original.add(k);sources+=1
        original_s=time.perf_counter()-start-prior_s
        added={};inverse_keys=set();hist=Counter();j=0
        for pair,f in enumerate(files):
            with gzip.open(f,'rt') as stream:
                for row_index,row in enumerate(csv.DictReader(stream,delimiter='\t')):
                    x=bytes.fromhex(row['position'])
                    w=tuple(int(v,16) for v in row['solution'])
                    goal=native_end(x,w)
                    p0=inverse(rotations[frames.index(goal)])
                    forward=tuple(rename(p0,undo(w)))
                    assert play(solved,forward)==step(x,p0)
                    y=play(solved,undo(forward))
                    k,g,h=key(c,y)
                    v=tuple(rename(c.can.group[g][0],forward))
                    assert play(k,v) in frames
                    inverse_keys.add(k)
                    if k in original or k in prior:continue
                    candidate=(len(v),v,pair,row_index,h)
                    if k not in added or candidate<added[k]:added[k]=candidate
                    j+=1
        inverse_s=time.perf_counter()-start-prior_s-original_s
        digest=hashlib.sha256()
        with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as out:
            for x,(n,w,pair,row,h) in sorted(added.items()):
                check(x,w)
                hist[h]+=1
                line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\t'+
                      str(pair)+'\t'+str(row)+'\t'+str(h)+'\n').encode()
                out.write(line);digest.update(line)
    report=dict(source_rows=sources,original_classes=len(original),prior_classes=len(prior),
        inverse_classes=len(inverse_keys),inverse_overlap_original=len(inverse_keys&original),
        inverse_overlap_prior=len(inverse_keys&prior),fresh_classes=len(added),
        fresh_raw_mass=sum(576//h*n for h,n in hist.items()),stabilizers=dict(hist),
        controls=controls,prior_s=prior_s,original_replay_s=original_s,inverse_generation_s=inverse_s,
        total_s=time.perf_counter()-start,output_sha256=digest.hexdigest(),
        scope='Fresh against supplied prior files and original inventory only; all fresh witnesses dual-replayed. No global novelty claim.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
