"""Extend the union bound by one score layer, without rerunning group BFS."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent

def main():
    p=ROOT/'results/global-checker-run-excess.json'
    q=ROOT/'results/global-checker-run-union.json'
    a=json.loads(p.read_text());b=json.loads(q.read_text())
    pop=a['population_fixed_frame']
    assert pop==b['population_fixed_frame']
    rows=[]
    for budget in (21,23):
        base=next(r['upper'] for r in b['rows'] if r['budget']==budget)
        # New endpoints have no <=5-run route and no score <=9 route.
        # For score 10 their excess e is at most 4, since k >= 6.
        pieces=[]
        for e in range(5):
            matches=[h for h in a['hist'] if h['short_cap']==3 and h['limit']==e
                     and h['budget']==budget and h['excess']==e and h['runs']==10-e]
            assert len(matches)==1
            pieces.append(matches[0]['upper'])
        upper=base+sum(pieces)
        rows.append(dict(budget=budget,base=base,score10_pieces=pieces,
                         upper=upper,percent=100*upper/pop,
                         complement_lower=max(0,pop-upper)))
    out=dict(population_fixed_frame=pop,inputs={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                                               for f in (p,q)},rows=rows,
             scope='Union of unrestricted <=5 runs and score k+sum(max(0,d_i-3)) <=10. '
                   'Counts normalized tuples per excess bucket; residual cross-bucket '
                   'overlap can only loosen the upper bound.')
    (ROOT/'results/global-checker-run-union-extend.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
