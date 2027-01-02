"""Join archived solution halves at equal physical noncorner states.

The input is a body-fixed TSV of hash, state hex, solution hex. The training
subset is selected by the state digest, before any join. Positive-only.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import time

from dual_replay import DualVerifier
from model import frames, identity, play, step, undo


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--train-mod',type=int,default=4)
    p.add_argument('--pair-limit',type=int,default=2000000)
    a=p.parse_args()
    if a.output.exists() or a.train_mod<2 or a.pair_limit<1:
        p.error('fresh output and valid limits required')
    start=time.perf_counter()
    with gzip.open(a.ledger,'rt') as f:
        rows=[]
        for line in f:
            digest,raw,w=line.split()
            x=bytes.fromhex(raw)
            if hashlib.sha256(x).hexdigest()!=digest or len(x)!=60:
                raise ValueError('invalid state identity')
            w=tuple(int(c,16) for c in w) if w!='-' else ()
            if len(w)>23 or play(x,w) not in frames:
                raise ValueError('invalid solution')
            rows.append((x,w))
    if not rows or len({x[24:] for x,_ in rows})!=1:
        raise ValueError('expected one fixed body')
    if len({x for x,_ in rows})!=len(rows):
        raise ValueError('duplicate state')
    train=[(x,w) for x,w in rows
           if int.from_bytes(hashlib.sha256(x).digest()[:8],'little')%a.train_mod==0]
    original={x for x,_ in rows}
    holdout=original-{x for x,_ in train}
    # A record at cut k retains the physical meeting state, the prefix and
    # the suffix. Build these once, including the empty and full cuts.
    cuts=[defaultdict(list) for _ in range(24)]
    for x,w in train:
        y=x
        for k in range(len(w)+1):
            cuts[k][y[24:]].append((y,w[:k],w[k:]))
            if k<len(w):y=step(y, __import__('model').moves[w[k]])
    prepared=time.perf_counter()
    found={}
    reports=[]
    pairs=0
    for k,groups in enumerate(cuts):
        matching=0; emitted=0; multi=0
        for body,items in groups.items():
            # A prefix determines the undo transformation. A meeting state
            # determines its best known suffix. Keep all distinct choices.
            prefixes={u for _,u,_ in items}
            meetings={}
            for y,_,v in items:
                if y not in meetings or (len(v),v)<(len(meetings[y]),meetings[y]):
                    meetings[y]=v
            if len(prefixes)>1 and len(meetings)>1:multi+=1
            matching+=len(prefixes)*len(meetings)
            if pairs+len(prefixes)*len(meetings)>a.pair_limit:
                raise ValueError('pair limit exceeded; increase only for a bounded trial')
            pairs+=len(prefixes)*len(meetings)
            for u in prefixes:
                back=play(identity,undo(u))
                for y,v in meetings.items():
                    if len(u)+len(v)>23:continue
                    x=step(y,back)
                    if x[24:]!=rows[0][0][24:]:
                        raise ValueError('body transport failed')
                    w=u+v
                    if x not in found or (len(w),w)<(len(found[x]),found[x]):
                        found[x]=w
                    emitted+=1
        reports.append(dict(cut=k,body_groups=len(groups),multi_groups=multi,
                            candidate_pairs=matching,within_budget=emitted))
    joined=time.perf_counter()
    # Independently replay every distinct output in both models.
    with DualVerifier(3,reverse_physical=True) as dual:
        for x,w in found.items():
            dual.add(x,w)
        dual.verify()
    verified=time.perf_counter()
    output=dict(scope='One fixed-body archived ledger, deterministic train/holdout. '
                      'Exact full physical body joins, at all cuts. No global credit.',
                rows=len(rows),train=len(train),holdout=len(holdout),
                joined=len(found),train_recovered=len(set(found)&{x for x,_ in train}),
                holdout_recovered=len(set(found)&holdout),
                novel_vs_entire_ledger=len(set(found)-original),
                candidate_pairs=pairs,cuts=reports,
                seconds=dict(prepare=prepared-start,join=joined-prepared,
                             dual_verify=verified-joined,total=verified-start),
                input_sha256=hashlib.sha256(a.ledger.read_bytes()).hexdigest(),
                joined_sha256=hashlib.sha256(b''.join(sorted(found))).hexdigest())
    with a.output.open('x') as f:json.dump(output,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in output.items() if k!='cuts'},indent=2))
if __name__=='__main__':main()
