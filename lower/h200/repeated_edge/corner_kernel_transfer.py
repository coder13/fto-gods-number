"""Test solved-body loops as certificates for a frozen target body."""
import argparse,gzip,hashlib,json,time
from pathlib import Path
from corner_kernel_report import solved,identity,moves,play,undo,check
from audit_rows import native_end
from extend23 import rename
from model import frames,rotations,step

COMM=[[step(moves[i],moves[j])==step(moves[j],moves[i]) for j in range(16)] for i in range(16)]
def prepend(m,w):
    for j,x in enumerate(w):
        if m%8==x%8:
            return w[:j]+(() if m!=x else (m^8,))+w[j+1:]
        if not COMM[m][x]:break
    return (m,)+w

def concat(a,b):
    out=tuple(b)
    for m in reversed(a):out=prepend(m,out)
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('generators',type=Path)
    p.add_argument('targets',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();start=time.perf_counter()
    with gzip.open(a.base,'rt') as z:rows=[l.split() for l in z]
    sources=[];body=None
    for _,raw,w in rows:
        x=bytes.fromhex(raw);word=tuple(int(c,16) for c in w)
        if body is None:body=x[24:]
        assert x[24:]==body
        f=native_end(x,word);assert f in frames
        sources.append((frames.index(f),word))
    target_rows=[]
    for l in a.targets.read_text().splitlines():
        label,raw=l.split();x=bytes.fromhex(raw);assert x[24:]==body
        target_rows.append((label,x))
    gens=[tuple(int(c,16) for c in l.split()[1]) for l in a.generators.read_text().splitlines()]
    endpoints={}
    for i,p in enumerate(rotations):
        for w in gens:
            v=tuple(rename(p,w));s=play(frames[i],v)
            assert s==step(play(solved,w),p) and s[24:]==frames[i][24:]
            endpoints.setdefault((i,s[:24]),[]).append(v)
    setup=time.perf_counter()-start
    hits={};matches=0;eligible=0
    for label,x in target_rows:
        for frame,w in sources:
            end=native_end(x,w)
            for v in endpoints.get((frame,end[:24]),()):
                assert end[24:]==frames[frame][24:]
                matches+=1
                ans=concat(w,undo(v))
                if len(ans)>23:continue
                eligible+=1
                if label not in hits or (len(ans),ans)<(len(hits[label]),hits[label]):
                    assert play(x,ans)==frames[frame]
                    hits[label]=ans
    for label,x in target_rows:
        if label in hits:check(x,hits[label])
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'hits.tsv').write_text(''.join(f'{label}\t{"".join(format(m,"x") for m in w)}\n' for label,w in sorted(hits.items())))
    report=dict(base_rows=len(sources),generators=len(gens),targets=len(target_rows),
        endpoint_matches=matches,eligible_paths=eligible,verified_hits=len(hits),setup_s=setup,
        total_s=time.perf_counter()-start,
        scope='One solved-body loop appended to each supplied solution, with exact commuting/same-face reduction; positive hits dual-replayed. No complete search claim.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
