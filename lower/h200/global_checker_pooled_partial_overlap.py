"""Deduplicate pooled full bodies against named sparse witness inventories."""
import argparse
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path

from global_checker_pooled_schedule import ROOT,digest
from global_checker_body_union import body_keys,corner_key
from model import corner_tree,frames,group_actions,play,require
from extend23 import check,rename

def run(report):
    r=json.loads(report.read_text())
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    corners={c:i for i,c in enumerate(sorted(corner_tree()))}
    pooled={bytes.fromhex(b['body']):b for b in r['bodies']}
    # Generate the orbit of each pooled body. Most sparse rows can be
    # rejected by this exact 36-byte lookup before any corner work.
    images={}
    for body in pooled:
        for p,c in actions:
            im=bytes(c[body[j-24]] for j in p[24:])
            require(im not in images or images[im]==body,'body orbit collision')
            images[im]=body
    @cache
    def transport(body):
        low,ties=body_keys(body,actions)
        require(images[body]==low,'body normalization')
        return low,ties
    root=ROOT/'lower/h200/results'
    own=root/'global-checker-target-ownership-v1'
    wave=root/'family-wave'
    paths=[own/'body6576-splice-union/witnesses.tsv.gz',
           own/'body6576-bridge/witnesses.tsv.gz',
           own/'body6576-refresh/union.tsv.gz',
           own/'body6576-projected/union.tsv.gz',
           wave/'body-join-overlap-v1/snapshot.tsv.gz',
           wave/'body-join4-v1/witnesses.tsv.gz',
           wave/'body-join5-v1/witnesses.tsv.gz']
    seen=set(); records=[]
    for path in paths:
        hits=set();n=0;matched=0
        with gzip.open(path,'rt') as f:
            for line in f:
                h,s,w=line.rstrip('\n').split('\t')
                state=bytes.fromhex(s)
                require(len(state)==60 and digest(state)==h,'source identity')
                n+=1
                if state[24:] not in images:continue
                matched+=1
                word=tuple(int(c,16) for c in w) if w!='-' else ()
                require(len(word)<=23 and play(state,word) in frames,'source witness')
                low,ties=transport(state[24:])
                ck,_,g=corner_key(state[:24],ties,actions)
                v=tuple(renames[g][m] for m in word)
                require(play(ck+low,v) in frames,'transport witness')
                key=(low,corners[ck])
                hits.add(key)
        fresh=hits-seen;seen.update(hits)
        records.append(dict(source=str(path.relative_to(ROOT)),sha256=digest(path.read_bytes()),
            rows=n,matching_rows=matched,distinct_pooled_targets=len(hits),
            new_pooled_targets=len(fresh)))
    return dict(report_sha256=digest(report.read_bytes()),sources=records,
                pooled_targets_previously_in_sparse_union=len(seen),
                scope='Overlap with the seven listed sparse witness inventories only. '
                      'Matching witnesses are replayed natively before and after transport. '
                      'Other historical partial inventories are not included.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true');a=p.parse_args()
    r=run(a.report)
    if a.check:require(json.loads(a.output.read_text())==r,'overlap report')
    else:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps(r,indent=2))
