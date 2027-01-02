"""Filter length-seven rules already covered by the length-six reducer."""
import argparse,json,time
from collections import Counter
from pathlib import Path
from short_rewrites import parse,fmt,reducer,identity,play
p=argparse.ArgumentParser()
p.add_argument('raw',type=Path);p.add_argument('--output',type=Path,required=True)
a=p.parse_args();t=time.monotonic()
here=Path(__file__).resolve().parent
six={parse(x):parse(y) for x,y in
     (l.split('\t') for l in (here/'short-rewrites/rules.tsv').read_text().splitlines())}
shorten=reducer(six);out={};hist=Counter();raw=0
for l in a.raw.read_text().splitlines():
    x,y=l.split('\t');u=parse(x);v=parse(y);raw+=1
    assert play(identity,u)==play(identity,v)
    if len(shorten(u))<len(u):continue
    v=shorten(v)
    if len(v)<len(u):out[u]=v;hist[len(u)-len(v)]+=1
a.output.mkdir(parents=True,exist_ok=False)
(a.output/'rules.tsv').write_text(''.join(f'{fmt(x)}\t{fmt(y)}\n' for x,y in sorted(out.items())))
r=dict(raw=raw,additional_rules=len(out),savings=dict(hist),seconds=round(time.monotonic()-t,3),
       scope='Exact labelled-site equalities not already shortened by the six-turn reducer.')
(a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
