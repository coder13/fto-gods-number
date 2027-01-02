"""Check the single crossing body of the two symmetry-related palette lines."""
from global_checker_complete3 import body,sites,group_actions,mul
from pathlib import Path
import sys
d=Path(sys.argv[1])
assert int((d/'stream/exact.tsv').open().readline().split()[0])==int('000111222333',4)
with (d/'eight-g/union.bin').open('rb') as f:
    v=int.from_bytes(f.read(1440),'little')
cs=[bytes(map(int,l.split())) for l in (d/'eight-g/combined-corners.in').read_text().splitlines()[16:11536]]
x=body(False)
stab=[(p,c) for p,c in group_actions() if mul(c,mul(x,p))[24:36]==x[24:36]]
assert len(stab)==2
(p,c),=[(p,c) for p,c in stab if p[36] in sites and mul(c,mul(x,p))[24:]==x[24:]]
idx={z:i for i,z in enumerate(cs)}
perm=[idx[mul(c,mul(z+x[24:],p))[:24]] for z in cs]
assert len(idx)==11520 and all(perm[j]==i for i,j in enumerate(perm))
print('missing, missing after swap, fixed corners',11520-v.bit_count(),
      sum(not (v>>i&1 or v>>j&1) for i,j in enumerate(perm)),sum(i==j for i,j in enumerate(perm)))
