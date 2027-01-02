"""Extend a fixed solved-body ledger by short solved-frame loops."""
import argparse,gzip,hashlib,heapq,json,time
from pathlib import Path
from corner_kernel_report import solved,play,undo,check,identity
from audit_rows import native_end
from operator import itemgetter

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--max-loop',type=int,default=14);a=p.parse_args()
    assert 1<=a.max_loop<=23
    a.output.mkdir(parents=True,exist_ok=False);t=time.perf_counter()
    with gzip.open(a.source,'rt') as f:rows=[l.rstrip('\n').split('\t') for l in f]
    words={};index={}
    for i,(_,raw,w) in enumerate(rows):
        x=bytes.fromhex(raw);w=tuple(int(c,16) for c in w)
        assert x[24:]==solved[24:] and len(w)<=23 and native_end(x,w)==solved
        if x not in words or len(w)<len(words[x]):words[x]=w;index[x]=i
    initial=dict(words)
    loops=[]
    for x,w in initial.items():
        if 0<len(w)<=a.max_loop:
            perm=play(identity,undo(w))
            assert play(solved,undo(w))==x
            loops.append((len(w),itemgetter(*perm[:24]),w,index[x]))
    loops.sort(key=lambda r:(r[0],r[2]))
    queue=[(len(w),x) for x,w in words.items()];heapq.heapify(queue)
    provenance={};tests=0
    while queue:
        d,x=heapq.heappop(queue)
        if d!=len(words[x]):continue
        for cost,get,w,g in loops:
            if d+cost>23:break
            tests+=1;y=bytes(get(x))+solved[24:]
            if d+cost>=len(words.get(y,(0,)*24)):continue
            words[y]=w+words[x];provenance[y]=(x,g)
            heapq.heappush(queue,(d+cost,y))
    # Export complete solution and the final forward composition provenance
    # as a separate state, so replay does not depend on mutable queue entries.
    digest=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'solutions.tsv.gz'),mode='wb',mtime=0) as f:
        for x,w in sorted(words.items()):
            check(x,w)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\n').encode()
            f.write(line);digest.update(line)
    report=dict(source=len(initial),short_loops=len(loops),tested_products=tests,
        new_states=len(set(words)-set(initial)),shortened=sum(len(words[x])<len(w) for x,w in initial.items()),
        covered=len(words),total_s=time.perf_counter()-t,sha256=digest.hexdigest(),
        scope='Fixed solved body and solved frame only; concatenated supplied loops with move-count sum at most 23.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
