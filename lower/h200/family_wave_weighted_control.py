"""Directly test the weighted offset orientation against the A distance table."""
from pathlib import Path
from random import Random
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_route import End,A
from model import require
import argparse

p=argparse.ArgumentParser()
p.add_argument('bad',type=Path)
p.add_argument('--samples',type=int,default=1000)
a=p.parse_args()
e=End(A);ci={p[:24]:i for i,p in enumerate(e.core)};ti={p[24:36]:i for i,p in enumerate(e.trit)}
def rank(p):
 c,t=ci[p[:24]],ti[p[24:36]]
 require(mul(e.core[c],e.trit[t])==p,'product')
 return 81*c+t
bad=a.bad.read_bytes()
miss=[mul(e.core[j//81],e.trit[j%81]) for j,d in enumerate(e.depth) if d>10]
for i in Random(63).sample(range(933120),a.samples):
 d=mul(e.core[i//81],e.trit[i%81]);di=inv(d)
 direct=any(e.depth[rank(mul(di,x))]>9 for x in miss)
 require(bool(bad[i])==direct,'weighted orientation')
print(a.samples,'direct weighted-offset controls passed')
