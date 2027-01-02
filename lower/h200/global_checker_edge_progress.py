"""Bound the utility of searches limiting nondecreasing edge steps."""
from itertools import accumulate
from pathlib import Path
import json
from model import allow

def main():
    p=Path(__file__).parent/'results/family-wave/edge-distance-projection.json'
    raw=json.loads(p.read_bytes())['weighted_histogram']
    near=list(accumulate(raw[str(i)] for i in range(12)))
    assert near[-1]==239500800
    row=[1]*16
    paths=[1]
    for _ in range(23):
        paths.append(sum(row))
        row=[sum(row[a]*allow[16*a+b] for a in range(16)) for b in range(16)]
    cap=list(accumulate(paths))
    assert cap[19]==1774249428572784102177
    for k in range(4,9):
        # At most k-1 nondecreases imply length <= edge + 2(k-1).
        # At most 12 goal frames per reversed normalized scramble.
        cuts=[]
        for edge,mass in enumerate(near):
            n=edge+2*(k-1)
            if n>23: continue
            deficit=mass*11520*369600**2-12*cap[n]
            cuts.append((max(0,(deficit+575)//576),edge,n))
        count,edge,n=max(cuts)
        print(k,edge,n,count,100*count/654336112126691174304)
if __name__=='__main__':
    main()
