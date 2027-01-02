"""Audit frozen splice branches and reconcile their positive targets."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from global_checker_region_ingest import Region
from model import play, require, undo


def digest(b):return sha256(b).hexdigest()


def unpack(path):return gzip.decompress(path.read_bytes())


def word(s):
    require(s=='-' or all(c in '0123456789abcdef' for c in s), 'scramble syntax')
    return () if s=='-' else tuple(int(c,16) for c in s)


def audit(region, snapshot, base, branches):
    meta=json.loads((snapshot/'verification.json').read_text())
    raw=gzip.decompress((snapshot/'witnesses.tsv.gz').read_bytes())
    require(digest(raw)==meta['witness_sha256'],'snapshot identity')
    initial={}
    for line in raw.decode().splitlines():
        k,s,w=line.split('\t');s=bytes.fromhex(s)
        require(digest(s)==k and s not in initial,'snapshot key')
        check(s,word(w));region.locate(s);initial[s]=word(w)
    base_raw=unpack(base/'verified.tsv.gz')
    base_report=json.loads((base/'report.json').read_text())
    require(digest(base_raw)==base_report['verified_sha256'],'base digest')
    roots={}
    for line in base_raw.decode().splitlines():
        key,s,w=line.split('\t');s=bytes.fromhex(s)
        require(digest(s)==key and s not in roots and s[24:]==region.bodies[meta['body']],
                'base key')
        region.locate(s);check(s,word(w));roots[s]=word(w)
    require(len(roots)==base_report['verified_unique'],'base size')
    union=dict(initial)
    for s,w in roots.items():
        if s not in union or (len(w),w)<(len(union[s]),union[s]):union[s]=w
    base_new=len(set(roots)-set(initial))
    rows=[]
    for branch in branches:
        report=json.loads((branch/'report.json').read_text())
        data=unpack(branch/'added.tsv.gz')
        require(report['snapshot_sha256']==digest(base_raw) and
                report['added_sha256']==digest(data),'branch identity')
        entries=[]
        for line in data.decode().splitlines():
            s,w,r,source,pos,width=line.split('\t')
            entries.append((int(r),bytes.fromhex(s),word(w),source,int(pos),int(width)))
        require(len(entries)==report['new'],'branch size')
        known={digest(s):(s,w,0) for s,w in roots.items()}
        branch_states=set()
        for turn,s,w,source,pos,width in sorted(entries):
            require(turn>0 and source in known and s not in roots and s not in branch_states
                    and s[24:]==region.bodies[meta['body']], 'branch provenance')
            region.locate(s)
            parent,pw,pr=known[source]
            require(pr<turn,'round order')
            goal=check(parent,pw)
            require(check(s,w)==goal,'goal frame')
            old=tuple(undo(pw));new=tuple(undo(w))
            alt=len(new)-len(old)+width
            require(0<=pos and 1<=width<=report.get('width',5) and
                    pos+width<=len(old) and 0<=alt<=report.get('width',5),
                    'splice window')
            require(old[:pos]==new[:pos] and old[pos+width:]==new[pos+alt:],
                    'unchanged exterior')
            a=play(goal,old[:pos+width]);b=play(goal,new[:pos+alt])
            require(a[24:]==b[24:] and play(goal,new)==s,'splice replay')
            branch_states.add(s)
            known[digest(s)]=(s,w,turn)
        before=set(union)
        for _,s,w,_,_,_ in entries:
            if s not in union or (len(w),w)<(len(union[s]),union[s]):union[s]=w
        rows.append(dict(branch=branch.name,sha256=digest(data),verified=len(branch_states),
                         overlap_initial=len(branch_states&set(initial)),
                         overlap_base=len(branch_states&set(roots)),
                         new_to_union=len(branch_states-before)))
    result=dict(initial=len(initial),base=len(roots),initial_base_overlap=len(set(initial)&set(roots)),
                base_new=base_new,branches=rows,union=len(union),
                unknown=11520-len(union),complete=len(union)==11520,
                scope='Body-local positive replay and splice provenance; no global novelty claim.')
    lines=[]
    for s,w in sorted(union.items()):
        lines.append('\t'.join((digest(s),s.hex(),''.join(format(m,'x') for m in w)))+'\n')
    return result,''.join(lines).encode()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('snapshot',type=Path)
    p.add_argument('base',type=Path);p.add_argument('branches',type=Path,nargs='+')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    report,data=audit(Region(a.region),a.snapshot,a.base,a.branches)
    report['union_sha256']=digest(data)
    if a.output:
        a.output.mkdir(parents=True,exist_ok=False)
        (a.output/'witnesses.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
        (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
