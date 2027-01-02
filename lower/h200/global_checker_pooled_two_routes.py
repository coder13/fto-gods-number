"""Measure two-turn body connections inside a frozen certified pool.

This is a route census only. It does not assume that a source scramble
can be rerouted across either turn.
"""
import argparse,json,time
from pathlib import Path
from global_checker_pooled_schedule import digest
from global_checker_body_union import body_keys
from model import group_actions,play,require

def run(report):
    t=time.monotonic();r=json.loads(report.read_text())
    bodies={bytes.fromhex(b['body']):b['source'] for b in r['bodies']}
    require(len(bodies)==r['stage'],'unique bodies')
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    one=set();two=set(); paths=[]
    for b,n in bodies.items():
        for m in range(16):
            mid=play(bytes(24)+b,(m,))
            for a in range(16):
                if a%8==m%8:continue
                dest=play(mid,(a,))[24:]
                low,ties=body_keys(dest,actions)
                if low not in bodies or bodies[low]==n:continue
                d=bodies[low];two.add((n,d))
                paths.append((n,d,m,a,ties[0]))
            low,_=body_keys(mid[24:],actions)
            if low in bodies and bodies[low]!=n:one.add((n,bodies[low]))
    require(all((b,a) in two for a,b in two),'two-turn reversibility')
    require(all((b,a) in one for a,b in one),'one-turn reversibility')
    return dict(report_sha256=digest(report.read_bytes()),families=len(bodies),
        directed_one_turn_pairs=len(one),directed_two_turn_pairs=len(two),
        new_directed_pairs=len(two-one),two_turn_paths=len(paths),
        paths=paths,seconds=round(time.monotonic()-t,3),
        scope='Body-level connections only, with repeated face turns excluded. '
              'No scramble transfer or coverage is implied.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    r=run(a.report)
    with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print({k:v for k,v in r.items() if k!='paths'})
