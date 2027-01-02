"""Export the two 81-element edge subgroups and the solved-frame edge images."""
import argparse,json
from pathlib import Path
from global_checker_route import A,B,factor
from model import moves,rotations,require

def main():
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
 groups=[]
 for faces in (A,B):
  g,_=factor([m for f in faces for m in (f,f+8)],set(range(24,36)))
  groups.append([list(x[24:36]) for x in g])
 frames=[list(x[24:36]) for x in rotations]
 require(all(len(set(tuple(x) for x in g))==81 for g in groups),'edge group')
 # Translate to local site indices, and write in the C++ reader's plain format.
 rows=[[i-24 for i in x] for g in groups+[frames] for x in g]
 require(all(sorted(x)==list(range(12)) for x in rows),'edge permutation')
 a.output.write_text(''.join(' '.join(map(str,x))+'\n' for x in rows))
if __name__=='__main__':main()
