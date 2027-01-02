"""Exact visible-edge coverage from up to two short corner/center-preserving loops."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from model import require

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    raw=(HERE/"edge_kernel_short.json").read_bytes()
    rows=json.loads(raw)
    loops=[(bytes(i-24 for i in r["edges"]),len(r["scramble"])) for r in rows]
    unit=bytes(range(12))
    def parity(p):
        return sum(p[i]>p[j] for i in range(12) for j in range(i+1,12))%2
    require(len({p for p,_ in loops})==len(loops) and
            all(sorted(p)==list(unit) and not parity(p) and 8<=c<=12 for p,c in loops),
            "even edge permutations")
    best={unit:0}
    for p,c in loops:best[p]=c
    for p,c in loops:
        table=p+bytes(244)
        for q,k in loops:
            if c+k>23:continue
            r=q.translate(table)
            if c+k<best.get(r,24):best[r]=c+k
    hist=Counter(best.values())
    result=dict(input_sha256=sha256(raw).hexdigest(),short_loops=len(loops),
                distinct_products=len(best),by_min_cost=dict(sorted(hist.items())),
                ambient_even_edge_permutations=239500800,
                fraction=len(best)/239500800,
                scope="Up to two listed loops, each at most 12 turns, total at most 23. "
                      "All loops restore solved corner and center colors. Counts are "
                      "for edge permutations only, with all nonedge colors solved. "
                      "Other paths are not excluded.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":main()
