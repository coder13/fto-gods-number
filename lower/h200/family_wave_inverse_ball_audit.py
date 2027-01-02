"""Replay sampled inverse-ball solutions in both models."""
import argparse,json,hashlib
from pathlib import Path
from random import Random
from extend23 import check
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_route import A,End
from model import identity,play,require,solved,undo

p=argparse.ArgumentParser()
p.add_argument('provenance',type=Path);p.add_argument('output',type=Path)
a=p.parse_args();data=json.loads(a.provenance.read_text());end=End(A)
words=[[int(c,16) for c in w] for w in data['words']]
indices=[i for i,d in enumerate(end.depth) if d<=10]
require(len(indices)==933088 and all(len(w)==13 for w in words),'sizes')
rng=Random(63125)
for w in words:
 W=play(identity,w)
 for i in rng.sample(indices,100):
  g=mul(end.core[i//81],end.trit[i%81]);v=end.path(i)
  require(play(identity,v)==g and len(v)<=10,'A scramble')
  x=mul(mul(solved,inv(g)),inv(W))
  require(check(x,w+v)==solved,'inverse witness')
out=dict(words=len(words),checks=100*len(words),ball_size=len(indices),
         scope='Sampled dual-model witness replays; the native product identity applies to all enumerated A actions.',
         provenance_sha256=hashlib.sha256(a.provenance.read_bytes()).hexdigest())
a.output.write_text(json.dumps(out,indent=2)+'\n');print(out)
