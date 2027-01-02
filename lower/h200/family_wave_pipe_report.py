"""Turn matched CPU and GPU measurements into inclusive and steady-state rates."""
from pathlib import Path
from collections import Counter
import json

HERE=Path(__file__).resolve().parent/'results/family-wave/pipeline'


def coverage(v):
    t=Counter()
    for i,(line,n) in enumerate(zip(v['lanes'],v['fresh'],strict=True)):
        a=line.split()
        r=dict(zip(a[::2],map(int,a[1::2])))
        if i!=r['lane'] or not 72<=n<=81:raise ValueError('bad panel')
        done=r['old']+r['new']
        t.update(touched=r['blocks'],complete=done,uncovered=r['gaps']-r['repaired'],
                 extras=r['new'],fresh_slices=n,credited=done*n*11520,
                 extra_credited=r['new']*n*11520)
    t['inputs']=v['count']
    return t


def report(d):
    plan=json.loads((d/'plan.json').read_text())
    data={}
    for line in (d/'trial.log').read_text().splitlines():
        if line.startswith('matched '):
            _,name,s=line.split(' ',2)
            data[name]=json.loads(s)
        if line.startswith('timings '):t=json.loads(line.split(' ',1)[1])
        if line.startswith('success_s '):wall=float(line.split()[1])
    if set(data)!={'pipeline','baseline'} or len(plan)!=14:raise ValueError('incomplete')
    out=dict(benchmark_s=wall,shared_s=t['shared'],timings=t)
    for mode,a in data.items():
        if not all(len(a[k])==14 for k in ['device','hashes','verification']):raise ValueError(mode)
        out[mode]=dict(cold_s=t['shared']+a['wall'],method_s=a['wall'],
                       usage=a['usage'],device_init=a['init'])
    out['cold_ratio']=out['baseline']['cold_s']/out['pipeline']['cold_s']
    out['panels']={}
    for label in ('control','low','middle','high','held_out'):
        ids=[i for i,v in enumerate(plan) if (i>=2 if label=='held_out' else v['tier']==label)]
        total=sum((coverage(plan[i]) for i in ids),Counter())
        row=dict(total)
        for mode,a in data.items():
            def add(k):return sum(a[k][i] for i in ids)
            replay=add('prep') if a['prep'] else sum(a['device'][i][2] for i in ids)
            verify=add('hashes')+add('verification')
            generate=sum(t['per_list_generation'][i] for i in ids)
            gpu=sum(a['device'][i][1] for i in ids)/1000
            elapsed=generate+verify+sum(a['device'][i][0] for i in ids)+(replay if a['prep'] else 0)
            row[mode]=dict(warm_s=elapsed,verify_s=verify,generate_s=generate,
                           replay_s=replay,kernel_scan_s=gpu,
                           equiv_blocks_s=total['credited']/933120/elapsed,
                           extra_equiv_blocks_s=total['extra_credited']/933120/elapsed)
        row['ratio']=row['baseline']['warm_s']/row['pipeline']['warm_s']
        out['panels'][label]=row
    out['warm_pass']=out['panels']['held_out']['ratio']>=2
    out['cold_pass']=out['cold_ratio']>=2
    return out


if __name__=='__main__':
    print(json.dumps(report(HERE),indent=2))
