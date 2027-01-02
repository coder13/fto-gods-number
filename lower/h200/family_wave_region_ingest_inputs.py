"""Export compact inputs for querying certified checkerboard blocks against a frozen region."""
import argparse,json,hashlib,random
from pathlib import Path
from extend23 import rename,check
from family_wave_mixed_paired import entries
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_fixed13_ceiling import conjugate,SIDE_A,SIDE_B
from global_checker_target_ownership import Canonical
from global_checker_route import A,B,End
from model import group_actions,identity,play,require,solved,undo

def main():
 p=argparse.ArgumentParser()
 for x in ('region','receipts','out'):p.add_argument(x,type=Path)
 a=p.parse_args();a.out.mkdir(exist_ok=False)
 meta=json.loads((a.region/'manifest.json').read_text())
 for name,h in meta['sha256'].items():
  require(hashlib.sha256((a.region/name).read_bytes()).hexdigest()==h,'region digest '+name)
 bodies=[bytes.fromhex(x.split()[1]) for x in (a.region/'bodies.tsv').read_text().splitlines()]
 corners=[bytes.fromhex(x.split()[1]) for x in (a.region/'corners.tsv').read_text().splitlines()]
 from model import corner_tree
 require(len(bodies)==8192 and corners==sorted(corner_tree()),'region coordinates')
 rows=entries(a.receipts);lines=a.receipts.read_text().splitlines()
 roots=[];hs=[]
 for pair,line in zip(rows,lines,strict=True):
  h=bytes.fromhex(line.split()[4]);x=pair[0][0];y=pair[1][0]
  require(mul(x,h)==y,'source alignment')
  roots.append(x);hs.append(h)
 sy=group_actions();sides=[]
 for p,c in sy:
  side={conjugate(p)[m]%8 for m in B}
  require(side in (SIDE_A,SIDE_B),'side transport')
  sides.append(int(side==SIDE_B))
 ends=[End(A),End(B)]
 for i,e in enumerate(ends):
  (a.out/f'core{i}').write_bytes(b''.join(e.core))
  (a.out/f'trit{i}').write_bytes(b''.join(e.trit))
  (a.out/f'depth{i}').write_bytes(e.depth)
 (a.out/'roots').write_bytes(b''.join(roots))
 (a.out/'syms').write_bytes(b''.join(p+c+bytes([side]) for (p,c),side in zip(sy,sides)))
 (a.out/'bodies').write_bytes(b''.join(bodies))
 (a.out/'corners').write_bytes(b''.join(corners))
 # Planted legal targets exercise both ordinary and exceptional tails.
 rng=random.Random(230032257);can=Canonical();controls=[];expected=[];used=set()
 for j in range(16):
  while True:
   row=rng.randrange(len(roots));e=ends[1]
   choices=[i for i,d in enumerate(e.depth) if d==(11 if j%2 else 8)]
   i=rng.choice(choices);g=mul(e.core[i//81],e.trit[i%81])
   raw=mul(roots[row],inv(g));key,syidx=can.key(raw);body=key[24:]
   # Restrict controls to free-edge bodies, as in the frozen region.
   edge=body[:12];n=sum(bytes(get(bytes(24)+edge)).translate(t)==edge for get,t in can.edge)
   if n==1 and body not in used:break
  used.add(body);controls.append(body);expected.append((key[:24].hex(),row,syidx))
 (a.out/'controls-expected.tsv').write_text(''.join(f'{c} {r} {g}\n' for c,r,g in expected))
 (a.out/'controls').write_bytes(b''.join(controls))
 (a.out/'manifest.json').write_text(json.dumps(dict(roots=len(roots),symmetries=len(sy),
  bodies=len(bodies),controls=len(controls),
  receipts_sha256=hashlib.sha256(a.receipts.read_bytes()).hexdigest(),
  region_sha256=hashlib.sha256((a.region/'manifest.json').read_bytes()).hexdigest()),indent=2)+'\n')
if __name__=='__main__':main()
