"""Shorten frozen source receipts with exact labelled-site word rewrites."""
import argparse, gzip, hashlib, json, sys, time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'body_pilot'),str(HERE),str(ROOT/'lower/h200')]
from model import identity,play
from wave_neighbor_cover import bundles
from short_rewrites import reducer,parse,fmt

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--stage',type=int,default=282)
    p.add_argument('--long-rules',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();t=time.monotonic()
    rules={parse(x):parse(y) for x,y in (l.split('\t') for l in (HERE/'short-rewrites/rules.tsv').read_text().splitlines())}
    assert all(play(identity,x)==play(identity,y) for x,y in rules.items())
    long_rules={}
    if a.long_rules:
        long_rules={parse(x):parse(y) for x,y in
                    (l.split('\t') for l in a.long_rules.read_text().splitlines())}
        assert all(play(identity,x)==play(identity,y) for x,y in long_rules.items())
    shorten=reducer(rules,long_rules); hist=Counter(); lengths=Counter(); sources={}; rows=[]
    for folder in bundles(a.stage):
        for row,rec in json.loads((folder/'manifest.json').read_text()).items():
            raw=gzip.decompress((folder/f'{row}.txt.gz').read_bytes())
            assert sha(raw)==rec['ledger_sha256'] and row not in sources
            sources[row]=sha(raw)
            lines=raw.decode().splitlines()
            assert len(lines)==11521
            for i,text in enumerate(lines[1:]):
                w=parse(text) if text!='-' else ()
                v=shorten(w)
                lengths[len(v)]+=1
                hist[len(w)-len(v)]+=1
                if len(v)<len(w):
                    assert play(identity,w)==play(identity,v)
                    rows.append((row,i,fmt(v)))
    assert len(sources)==a.stage
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'improved.tsv').write_text(''.join(f'{r}\t{i}\t{w}\n' for r,i,w in rows))
    (a.output/'sources.json').write_text(json.dumps(sources,indent=2,sort_keys=True)+'\n')
    out=dict(stage=a.stage,long_rules=len(long_rules),receipts=sum(hist.values()),improved=len(rows),
             reductions=dict(sorted(hist.items())),lengths=dict(sorted(lengths.items())),
             seconds=round(time.monotonic()-t,3),
             scope='Exact labelled-site equality checked for each improved word. This is an alternate word bank on frozen certified source states, not new state coverage.')
    (a.output/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out),flush=True)
if __name__=='__main__':main()
