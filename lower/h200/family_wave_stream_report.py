"""Conservative partial coverage within the frozen panel only."""
import json
from pathlib import Path

p=Path(__file__).parent/'results/family-wave/pipeline'
plan=json.loads((p/'plan.json').read_text())
capacity=gaps=complete=0
for row in plan[2:]:
    for line,f in zip(row['lanes'],row['fresh'],strict=True):
        s=line.split()
        x=dict(zip(s[::2],map(int,s[1::2])))
        assert 0<=f<=81
        capacity+=x['blocks']*11520*f
        complete+=(x['old']+x['new'])*11520*f
        # Deduct every missing position, including excluded slices.
        gaps+=x['gaps']-x['repaired']
lower=max(complete,capacity-gaps)
print(json.dumps(dict(retained_capacity=capacity,all_gaps=gaps,
    complete_credit=complete,partial_lower_bound=lower,
    census=654336112126691174304),indent=2))
