"""Replay Pi's depth-two reverse anchor and test forward three-run membership."""
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_route import A, B, End
from global_checker_three_run_membership import ThreeRun
from global_checker_unseamed_three_run import Unseamed
from family_wave_dual import check
from model import frames, play, undo

SOURCE = ROOT/'results/global-checker-unseamed-pi-source.json'


def main():
    start = monotonic()
    raw = SOURCE.read_bytes()
    r = json.loads(raw)
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    anchor = selection['chosen']
    assert r['slice']==selection['slice'] and r['anchor']==anchor['word']
    assert r['anchor_frame']==anchor['frame']
    w = tuple(int(c,16) for c in r['anchor'])
    x = play(frames[r['anchor_frame']],w)
    path = r['b']+r['middle']+r['a']
    y = play(x,path)
    sol = undo(path)+undo(w)
    assert y.hex()==r['state'] and len(sol)==r['cost']
    assert ''.join(format(m,'x') for m in sol)==r['solution']
    goal = check(y,sol,21)
    assert frames.index(goal)==r['goal_frame']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target = [bytes.fromhex(o['representative']) for row in plan['rows']
              for o in row['color_orbits']][r['slice']]
    assert bytes(y[h] for h in S[0])==target
    a,b = End(A),End(B)
    t0 = monotonic()
    free = Unseamed(a,b).find(x,y,21-len(w))
    if free:
        check(y,undo(free[1])+undo(w),21)
    fixed = ThreeRun(a,b,(3,0),(0,3)).find(x,y,21-len(w))
    if fixed:
        check(y,undo(fixed[1])+undo(w),21)
    return dict(source_sha256=sha256(raw).hexdigest(),source=r,
        physical_replay=True,unseamed_forward_cost=None if free is None else free[0]+len(w),
        fixed_seam_forward_cost=None if fixed is None else fixed[0]+len(w),
        seconds=round(monotonic()-t0,3),scope='One depth-two reverse control. '
        'Forward membership is exact for the stated anchor and budget only.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
