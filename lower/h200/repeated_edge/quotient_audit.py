"""Canonicalize frozen repeated-edge positives with cached edge minimizers."""
import argparse, csv, gzip, hashlib, json, sys, tarfile, time, operator
from functools import lru_cache
from pathlib import Path
import producer as R
from global_checker_target_ownership import Canonical, priority
from extend23 import check, rename

class EdgeCanonical:
    def __init__(self):
        self.can=Canonical()
        groups={}
        for i,(p,c) in enumerate(self.can.group):
            sites=p[24:36]
            groups.setdefault(sites,[]).append((i,c+bytes(196)))
        assert len(groups)==48
        self.maps=[]
        for sites,group in groups.items():
            # Any least edge begins with label 24. For each possible first
            # input label exactly one paired action achieves that label.
            table=[]
            for v in range(24,36):
                matches=[(i,c) for i,c in group if c[v]==24]
                assert len(matches)==1
                table.append(matches[0])
            self.maps.append((operator.itemgetter(*sites),sites[0],table))

    @lru_cache(65536)
    def candidates(self,edge):
        x=bytes(24)+edge+bytes(24)
        best=None;ids=[]
        for get,first,table in self.maps:
            i,c=table[x[first]-24]
            y=bytes(get(x)).translate(c)
            if best is None or y<best:best=y;ids=[i]
            elif y==best:ids.append(i)
        return tuple(sorted(ids))

def key(c,x):
    ids=c.candidates(x[24:36])
    vals=[(priority(y:=c.can.apply(x,i)),i,y) for i in ids]
    _,i,y=min(vals)
    return y,i,sum(z==y for _,_,z in vals)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('baseline',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();c=EdgeCanonical()
    with gzip.open(a.baseline,'rt') as f:base_rows=[l.split() for l in f]
    base=set()
    for _,raw,*_ in base_rows:
        x=bytes.fromhex(raw);k,_,_=key(c,x);base.add(k)
    records={};raw_count=0;checks=0
    with tarfile.open(a.archive) as tar:
        for pair in (0,1,38):
            f=tar.extractfile(f'serial/pair-{pair:02}/verified.tsv.gz')
            with gzip.GzipFile(fileobj=f) as g:
                for row in csv.DictReader((l.decode() for l in g),delimiter='\t'):
                    x=bytes.fromhex(row['position']);w=[int(v,16) for v in row['solution']]
                    k,i,h=key(c,x);assert 576%h==0
                    if checks<32 or raw_count%1000==0:
                        assert c.can.key(x)==(k,i)
                        j=(raw_count*37)%576
                        assert c.can.key(c.can.apply(x,j))[0]==k
                        checks+=1
                    v=rename(c.can.group[i][0],w)
                    assert R.play(k,v) in R.frames
                    old=records.get(k)
                    if old:assert old[0]==h
                    if old is None or (len(v),v)<(len(old[1]),old[1]):
                        records[k]=(h,v)
                    raw_count+=1
    fresh=set(records)-base
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as f:
        for x in sorted(fresh):
            h,w=records[x];check(x,w)
            f.write((x.hex()+'\t'+str(h)+'\t'+''.join(f'{m:x}' for m in w)+'\n').encode())
    from collections import Counter
    report=dict(raw_rows=raw_count,baseline_raw=len(base_rows),baseline_classes=len(base),
        canonical_classes=len(records),overlap=len(set(records)&base),fresh_classes=len(fresh),
        fresh_raw_mass=sum(576//records[x][0] for x in fresh),
        stabilizers=dict(Counter(records[x][0] for x in fresh)),controls=checks,
        seconds=time.perf_counter()-start,
        scope='Full 576-action quotient against body6576 baseline only; fresh witnesses dual-replayed. No global census completion.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
