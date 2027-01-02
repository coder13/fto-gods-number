"""Independent exhaustive 933,120-action control for two transformed source roots."""
import argparse,json
from pathlib import Path
from time import perf_counter
from family_wave_region_ingest_verify import chunks
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_route import A,B,End
from model import group_actions,step,require

def main():
 p=argparse.ArgumentParser()
 for x in ('directory','hits'):p.add_argument(x,type=Path)
 a=p.parse_args();t=perf_counter()
 roots=chunks(a.directory/'roots',60);bs=chunks(a.directory/'controls',36)
 corners=chunks(a.directory/'corners',24);ci={c:i for i,c in enumerate(corners)}
 bi={b:i for i,b in enumerate(bs)};sy=group_actions();sides=chunks(a.directory/'syms',121)
 hits={tuple(map(int,line.split())) for line in a.hits.read_text().splitlines()}
 expected=[line.split() for line in (a.directory/'controls-expected.tsv').read_text().splitlines()]
 ends=[End(A),End(B)];counts=[]
 for _,r,s in expected[:2]:
  r=int(r);s=int(s);p,c=sy[s];side=sides[s][120];x=step(c,step(roots[r],p))
  e=ends[side];found=set()
  for u,core in enumerate(e.core):
   for v,trit in enumerate(e.trit):
    z=mul(x,inv(mul(core,trit)))
    b=bi.get(z[24:])
    if b is not None:found.add((b,ci[z[:24]],r,s,u,v))
  expected_hits={h for h in hits if h[2:4]==(r,s)}
  require(found==expected_hits,'independent exhaustive action comparison')
  counts.append(len(found))
 print(json.dumps(dict(actions_per_root=933120,roots=2,hits=counts,
                        seconds=perf_counter()-t),indent=2))
if __name__=='__main__':main()
