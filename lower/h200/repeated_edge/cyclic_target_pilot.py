"""Bounded cyclic-shift search for hits on the frozen demand queue."""
import argparse,csv,gzip,hashlib,json,random,time
from pathlib import Path
from quotient_audit import EdgeCanonical,key
from extend23 import check,inverse,rename
from audit_rows import native_end
from model import rotations,solved,frames,step,play,undo
from replay_bench import fast

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path);p.add_argument('queue',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--per-pair',type=int,default=24)
    a=p.parse_args();start=time.perf_counter();c=EdgeCanonical()
    raw=gzip.decompress(a.queue.read_bytes())
    assert hashlib.sha256(raw).hexdigest()=='b5d1e6acd40160179ec1ff382c630c142fa6a691107f181721667fc2c1dfab93'
    manifest=json.loads((a.inventory/'manifest.json').read_text())
    targets={}
    for i,line in enumerate(raw.decode().splitlines()):
        x=bytes.fromhex(line.split()[-1]);k,g,h=key(c,x)
        targets.setdefault(k,[]).append((i,x,g))
    seen=set();hits={};sources=attempts=0;sample=[]
    with fast(True):
        for pair in range(48):
            f=a.inventory/f'pair-{pair:02}'/'verified.tsv.gz'
            assert hashlib.sha256(f.read_bytes()).hexdigest()==manifest['files'][str(f.relative_to(a.inventory))]
            with gzip.open(f,'rt') as z:rows=list(csv.DictReader(z,delimiter='\t'))
            chosen=sorted(random.Random(230024+pair).sample(range(len(rows)),min(a.per_pair,len(rows))))
            for row_index in chosen:
                row=rows[row_index];x=bytes.fromhex(row['position'])
                w=tuple(int(m,16) for m in row['solution'])
                goal=check(x,w)
                p0=inverse(rotations[frames.index(goal)])
                u=tuple(rename(p0,undo(w)))
                assert play(solved,u)==step(x,p0)
                sample.append((pair,row_index));sources+=1
                for v in (u,tuple(undo(u))):
                    for shift in range(1,len(v)):
                        t=v[shift:]+v[:shift]
                        y=play(solved,t);k,g,h=key(c,y);seen.add(k);attempts+=1
                        if k in targets:
                            for idx,target,j in targets[k]:
                                # y transported to canonical, then back to target.
                                wcan=rename(c.can.group[g][0],undo(t))
                                answer=tuple(rename(inverse(c.can.group[j][0]),wcan))
                                check(target,answer)
                                candidate=(len(answer),answer,pair,row_index,shift)
                                if idx not in hits or candidate<hits[idx]:hits[idx]=candidate
    a.output.mkdir(parents=True,exist_ok=False)
    with (a.output/'hits.tsv').open('w') as z:
        for idx,(_,w,pair,row,shift) in sorted(hits.items()):
            z.write(f'{idx}\t{"".join(format(m,"x") for m in w)}\t{pair}\t{row}\t{shift}\n')
    report=dict(sources=sources,attempts=attempts,distinct_classes=len(seen),target_classes=len(targets),
                hit_targets=len(hits),seconds=time.perf_counter()-start,
                sample_sha256=hashlib.sha256(json.dumps(sample).encode()).hexdigest(),
                scope='Deterministic stratified sample; cyclic shifts of both directions, excluding shift zero. No global novelty claim.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
