"""Independent physical controls and un-conjugated pair census."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random

from model import identity,moves,play,require,solved,undo

HERE=Path(__file__).resolve().parent

def mul(p,q):return q.translate(p+bytes(256-len(p)))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    rows=json.loads((HERE/"edge_kernel_short.json").read_text())
    words=[[int(c,16) for c in r["scramble"]] for r in rows]
    full=[play(identity,w) for w in words]
    require(all(p[:24]==identity[:24] for p in full),"corner pointwise")
    edges=[bytes(x-24 for x in p[24:36]) for p in full]
    costs=[len(w) for w in words]
    best={bytes(range(12)):0}
    for p,c in zip(edges,costs):best[p]=c
    for p,c in zip(edges,costs):
        for q,k in zip(edges,costs):
            if c+k>23:continue
            r=mul(p,q)
            if c+k<best.get(r,24):best[r]=c+k
    require(len(best)==449423,"unconjugated pair union")
    rng=random.Random(20261231);ok=bad=0
    for n in range(2048):
        i=rng.randrange(len(rows));j=rng.randrange(len(rows))
        w=words[i]+(words[j] if n%2 else [])
        g=[rng.randrange(16) for _ in range(n%6)]
        if len(w)+2*len(g)>23:continue
        before=play(solved,g)
        seed=play(identity,w)
        predicted=all(before[seed[i]]==before[i] for i in (*range(24),*range(36,60)))
        actual=play(solved,g+w+undo(g))
        actual_ok=actual[:24]==solved[:24] and actual[36:]==solved[36:]
        require(predicted==actual_ok,"color compatibility")
        if actual_ok:
            ok+=1
            gp=play(identity,g);e=bytes(x-24 for x in gp[24:36])
            ei=bytes(e.index(i) for i in range(12))
            se=bytes(x-24 for x in seed[24:36])
            require(actual[24:36]==bytes(x+24 for x in mul(mul(e,se),ei)),"edge action")
        else:bad+=1
    result=dict(unconjugated_distinct=len(best),by_min_cost=dict(sorted(Counter(best.values()).items())),
                physical_compatible=ok,physical_incompatible=bad,
                scope="Independent Python physical replay controls, not an exhaustive audit of the large conjugate census.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
