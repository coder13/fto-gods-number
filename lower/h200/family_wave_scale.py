"""Cross-check recorded comparisons and quantify the cost of emitting every path."""
import json
from pathlib import Path
from math import factorial
from family_wave import CONTROL
from model import group_actions,play,require,solved
from run import parse,ways

ROOT=Path(__file__).parent/'results/family-wave'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def report():
    group=group_actions()
    targets=[play(solved,parse(s)) for s in CONTROL]
    orbits={min(bytes(c[x[p[i]]] for i in range(24,36)) for p,c in group) for x in targets}
    require(len(orbits)==len(set(x[24:36] for x in targets))==16,'distinct edges')
    gpu=read('gpu')
    for name in ['mac','team','both0','both1']:
        other=read(name)
        require(other['hit_sha256']==gpu['hit_sha256'] and
                other.get('control_hits',other.get('hits'))==gpu['hits'],'different controls')
    states=-sum(gpu['unique_by_template'])
    totals=[]
    for side in (0,1):
        data=read('both'+str(side))
        require(data['side']==side and [g['scramble'] for g in data['groups']]==CONTROL,'wrong side')
        counts={k:sum(g[k] for g in data['groups']) for k in
                ['hits','positions','inverse','inverse_lost_if_first_only']}
        require(counts['hits']==data['raw_hits'],'wrong total')
        states+=counts['positions']
        totals.append(counts)
    m=factorial(12)//(factorial(3)**4*factorial(4))
    edges=factorial(12)//2//12
    require(m==15400 and edges==19958400,'universe')
    benchmarks=[]
    for sample in ['reference','reference10']:
        row=read(sample)
        require(row['templates']==m,'incomplete baseline')
        benchmarks.append(dict(depth=row['depth'],scan=row['old_scan']/row['new_scan'],
                 with_setup=(row['old_scan']+row['old_setup'])/(row['new_scan']+row['new_setup'])))
    workload={}
    for d in [9,10,11,12,15,18,20,21,22,23]:
        paths=sum(ways(-1,i) for i in range(d+1))
        workload[d]=dict(normal_paths=paths,average_per_one_palette_group=paths/(edges*m),
                         average_per_two_palette_template=paths/(edges*m*m))
    return dict(distinct_control_edge_orbits=len(orbits),controls=totals,
                forward_union_before_symmetry=states,speedup=benchmarks,
                templates_per_group=m,labelled_bodies_per_group=m*24**2,workload=workload)


if __name__=='__main__':print(json.dumps(report(),indent=2))
