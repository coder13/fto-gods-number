"""Link archived raw hits to separate scans and replay both directions in Lean."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from global_palette_search import pairs, replay
from model import group_actions, play, require, solved, step
from palette_ledger import PaletteLedger
from run import fmt, parse

R=Path(__file__).resolve().parent/'results'


def examples():
    for depth,radius,shards,scramble in [(8,5,11,'010ad'),(11,6,17,'010ad96d')]:
        plan=dict(depth=depth,radius=radius,split=2,shards=shards,start=0,end=shards)
        x=play(solved,parse(scramble))
        ledger=PaletteLedger(x[24:])
        path=R/f'global-palette{depth}.receipt'
        result=replay(path,x[24:],plan)
        with path.open() as stream:
            next(stream)
            rows=list(pairs(stream,ledger,plan))
        bench=json.loads((R/f'global-palette{depth}.json').read_text())
        require((bench['scramble'],bench['depth'],bench['radius'])==(scramble,depth,radius),
                'different test')
        counts=Counter((slot,f,fmt(w)) for _,f,slot,_,w,_,_ in rows)
        digest=sha256(repr(sorted(counts.items())).encode()).hexdigest()
        for variant in ('shared','separate'):
            record=bench[variant]
            require(record['digest']==digest and record['hits']==result['hits']
                    and record['positions']==result['forward_positions']
                    and record['assignments']==result['assignments'],'separate search mismatch')
        rev=defaultdict(set)
        for _,_,_,start,_,y,_ in rows:
            rev[start].add(y)
        result.update(depth=depth,reverse_positions=len(set().union(*rev.values())),
                      starts_with_multiple_reverses=sum(len(s)>1 for s in rev.values()),
                      edge_stabilizer=sum(step(x,p).translate(c+bytes(196))[24:36]==x[24:36]
                                          for p,c in group_actions()))
        require(x in rev and (depth!=11 or result['reverse_positions']>len(rev)),
                'missing control or reverse alternatives')
        yield result,rows


if __name__=='__main__':
    import os
    import subprocess
    from palette_check import lean_block
    reports=[]
    for result,rows in examples():
        depth=result['depth']
        items=[pair for _,_,_,x,w,y,rev in rows for pair in ((x,w),(y,rev))]
        require(all(len(w)<=depth for x,w in items),'oversize')
        # Reuse the checked packed replay format with the actual depth.
        source=lean_block(depth,items,depth).decode()
        root=R.parents[2]/'lean'
        env=dict(os.environ)
        env.setdefault('LEAN_PATH',str(root/'.lake/build/lib/lean'))
        p=subprocess.run(['lean','-j1','--stdin'],input=source,text=True,capture_output=True,
                         env=env,cwd=root)
        expected=f"'Fto.Examples.Palette{depth}.checked' depends on axioms: [propext, Classical.choice, Quot.sound]"
        require(p.returncode==0 and expected in p.stdout.splitlines() and 'sorry' not in p.stdout,
                p.stdout[-1000:]+p.stderr[-500:])
        result.update(lean_lanes=len(items),source_sha256=sha256(source.encode()).hexdigest())
        reports.append(result)
    print(json.dumps(reports,indent=2))
