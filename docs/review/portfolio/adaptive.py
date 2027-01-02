"""Upper bound on the two-sided, two-turn entrance scheme with a six-run finish."""
from pairs import *
import csv
from collections import Counter
from fractions import Fraction
by_which={}
for s,oid in enumerate([oid0,oid1]):
    near={x for x,k in enumerate(oid) if k in select}
    close=near|{m[x] for m in M[s] for x in near}
    assert len(close)==4176
    deg=defaultdict(set)
    for x in near:
        deg[oid[x]].add(sum(M[s][j][M[s][i][x]] not in close for i,j in pairs.values()))
    assert all(len(d)==1 for d in deg.values())
    deg={k:next(iter(d)) for k,d in deg.items()}
    if s:assert deg==by_which
    by_which=deg
weights=[deg[oid0[rank[part(r)]]] for r in chosen]
print("Two-step reverse action counts for each selected palette orbit",weights)
population=369600**2*11520*239500800
both_far=(11224*24)**2*11520*239500800
print("Both sides require two turns",both_far,both_far/population)
for runs in (5,6,7,8):
    data=list(csv.DictReader(open(Path(__file__).resolve().parent.parent/'upper-here/selected.csv')))
    counts={int(r['selected_index']):int(r['upper_tuples']) for r in data if int(r['runs'])==runs}
    assert sum(counts[i] for i in range(24))==counts[-1]
    cap=2*sum(w*counts[i] for i,w in enumerate(weights))
    print(runs,"runs, cap",cap,"unconditional grant for other starts",population-both_far,"minimum missed",max(0,both_far-cap),"of population",float(Fraction(max(0,both_far-cap),population)))
