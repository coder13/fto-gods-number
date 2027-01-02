"""Canonicalize frozen repeated-edge witnesses under all paired symmetries.

Free edge actions permit one transporter per edge. Nonfree edges are rejected
rather than silently selecting a transporter. Keys are full 60-site states.
"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
from time import perf_counter

from model import frames, group_actions, play, require, solved
from inverse_six_test import conjugate

def run(folder):
    start=perf_counter()
    manifest=json.loads((folder/"manifest.json").read_text())
    for name, expected in manifest["files"].items():
        require(hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected, "frozen input "+name)
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    def image(s,i):
        p,c=actions[i]
        return bytes(s[j] for j in p).translate(c)
    edge_cache={}
    def transporter(s):
        edge=s[24:36]
        if edge not in edge_cache:
            values=[bytes(c[edge[j-24]] for j in p[24:36]) for p,c in actions]
            low=min(values)
            winners=[i for i,v in enumerate(values) if v==low]
            require(len(winners)==1,'nonfree edge needs all transporters')
            edge_cache[edge]=winners[0]
        return edge_cache[edge]
    try:
        transporter(solved)
    except ValueError:
        pass
    else:
        raise ValueError("nonfree control unexpectedly accepted")
    seen=set()
    raw=set()
    input_edges=set()
    pairs=[]
    for i in range(48):
        path=folder/f'pair-{i:02d}'/'verified.tsv.gz'
        n=fresh=0
        with gzip.open(path,'rt',newline='') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                s=bytes.fromhex(row['position'])
                word=tuple(int(x,16) for x in row['solution']) if row['solution']!='-' else ()
                input_edges.add(s[24:36])
                require(len(s)==60 and len(word)<=23 and len(word)==int(row['length']), 'record')
                require(play(s,word) in frames,'native replay')
                key=image(s,transporter(s))
                if n==0:
                    # Independent full-group minimization on one record per pair.
                    brute=min((image(s,g) for g in range(len(actions))),
                              key=lambda x:x[24:]+x[:24])
                    require(key==brute,'full-group canonical control')
                    g=(i*37+19)%len(actions)
                    shifted=image(s,g)
                    require(image(shifted,transporter(shifted))==key,'transport control')
                    rename=conjugate(actions[g][0])
                    require(play(shifted,tuple(rename[m] for m in word)) in frames,
                            'transported replay control')
                n+=1
                raw.add(s)
                if key not in seen:
                    seen.add(key);fresh+=1
        pairs.append(dict(pair=i,rows=n,new_symmetry_classes=fresh))
    h=hashlib.sha256()
    for k in sorted(seen):h.update(k)
    return dict(rows=sum(x['rows'] for x in pairs),raw_states=len(raw),
                symmetry_classes=len(seen),canonical_sha256=h.hexdigest(),
                input_edges=len(input_edges),free_edge_cache_entries=len(edge_cache),full_group_controls=48,nonfree_rejection=True,pairs=pairs,
                seconds=round(perf_counter()-start,3),
                scope='Full paired symmetry union within these 48 inputs only. '
                      'Native replay of each input; no historical partial-union credit.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    result=run(a.folder)
    out=json.dumps(result,indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(out)
    print(out,end='')
