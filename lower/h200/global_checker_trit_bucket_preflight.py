"""Bounded edge-product bucket reuse preflight for one observed profile."""
from collections import Counter
from math import prod
from pathlib import Path
import json
from global_checker_route import A, B, End
from global_checker_interleaved_fiber import mul

ROOT=Path(__file__).resolve().parent
IDENTITY=bytes(range(12))
CAP=1_000_000

def inv(p):
    return bytes(p.index(i) for i in range(len(p)))

def main():
    ends=[End(A),End(B)]
    options=[]
    for end in ends:
        assert len({p[24:36] for p in end.trit})==81
        options.append({d:sorted({bytes(x-24 for x in end.trit[i%81][24:36]) for i,v in enumerate(end.depth)
                                 if v==d}) for d in range(1,5)})
    audit=json.loads((ROOT/'results/global-checker-price-witness-audit.json').read_text())
    prices=next(r['prices'] for r in audit['rows'] if r['label']=='B04')
    # One starting board, with the split and prefixes fixed before inspection.
    first=0
    paths=[[(first+i)%2,d] for i,d in enumerate(prices)]
    split=6
    halves=[paths[:split],list(reversed(paths[split:]))]
    rows=[]
    for side,half in enumerate(halves):
        prefix=half[:5]
        n=prod(len(options[s][d]) for s,d in prefix)
        assert n<=CAP
        buckets=Counter({IDENTITY:1})
        for s,d in prefix:
            nxt=Counter()
            for p,w in buckets.items():
                for trit in options[s][d]:
                    q=inv(trit) if side else trit
                    nxt[mul(p,q)]+=w
            buckets=nxt
        assert sum(buckets.values())==n
        rows.append(dict(side=side,raw_prefix_tuples=n,distinct_edge_products=len(buckets),
                         max_multiplicity=max(buckets.values()),
                         remaining_trit_options=len(options[half[5][0]][half[5][1]])))
    result=dict(profile='B04',first_board=first,split=split,prefix_runs=5,raw_cap=CAP,
                rows=rows,scope='Edge-product buckets only. Equal edge products need not have '
                'equal center/core actions; retain all contributing receipts for full joins.')
    (ROOT/'results/global-checker-trit-bucket-preflight.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
