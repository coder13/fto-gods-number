"""Extract the five-run edge exceptions and quotient by puzzle symmetries."""
import argparse,json,sys
from collections import Counter,defaultdict
from math import factorial
from pathlib import Path
from time import perf_counter
from model import group_actions,require
from family_wave_edge_runs_test import rank,even
PAD=bytes(244)
def mul(a,b):return b.translate(a+PAD)
def unrank(i):
 n=2*i;pool=list(range(12));out=[]
 for k in range(11,-1,-1):
  j,n=divmod(n,factorial(k));out.append(pool.pop(j))
 if not even(out):out[-2],out[-1]=out[-1],out[-2]
 return bytes(out)

def main():
 p=argparse.ArgumentParser()
 p.add_argument('bitmaps',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 t=perf_counter();a.out.mkdir(exist_ok=False)
 five=(a.bitmaps/'rotated5').read_bytes();six=(a.bitmaps/'rotated6').read_bytes()
 require(sys.byteorder=='little' and len(five)==len(six)==239500800//8,'bitmap layout')
 require(six.count(255)==len(six),'six-run coverage')
 indices=[8*i+j for i,v in enumerate(five) if v!=255
          for j in range(8) if not (v>>j)&1]
 missing=[unrank(i) for i in indices]
 require(len(missing)==864 and [rank(p) for p in missing]==indices,'five-run exceptions')
 actions=[(bytes(i-24 for i in p[24:36]),bytes(i-24 for i in c[24:36]))
          for p,c in group_actions()]
 classes=defaultdict(list)
 for x in missing:
  images={mul(c,mul(x,p)) for p,c in actions}
  require(all(not (five[rank(y)//8]>>(rank(y)%8))&1 for y in images),'symmetry closure')
  classes[min(images)].append(x)
 require(sum(map(len,classes.values()))==864,'partition')
 for rep,xs in classes.items():
  require(len({mul(c,mul(rep,p)) for p,c in actions})==len(xs),'orbit mass')
 require(all(len(set(xs))==len(xs) for xs in classes.values()),'duplicates')
 (a.out/'representatives.tsv').write_text(''.join(f'{k.hex()}\t{len(v)}\n'
                                                  for k,v in sorted(classes.items())))
 print(json.dumps(dict(five_run_exceptions=len(missing),symmetry_classes=len(classes),
                       orbit_sizes=dict(sorted(Counter(map(len,classes.values())).items())),
                       seconds=perf_counter()-t),indent=2))
if __name__=='__main__':main()
