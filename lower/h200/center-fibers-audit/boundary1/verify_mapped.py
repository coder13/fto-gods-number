"""Replay the unrestricted witness in the original boundary state and frame."""
from pathlib import Path
from hashlib import sha256
import json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from model import group_actions,play,frames
from global_checker_guard_slice_seeds import transform,inv,S
from extend23 import rename,check
from single_target import read_case

def main():
    decision=json.loads((HERE/'decision.json').read_text())
    assert decision['status']=='witness'
    _,target,_,_=read_case(HERE/'case.tsv')
    rows=json.loads((H200/'results/global-checker-guard-boundary.json').read_text())['rows']
    original=bytes.fromhex(rows[1]['state'])
    index=rows[1]['control_transport']
    p,c=group_actions()[index]
    assert transform(original,p,c)==target
    w=[int(m,16) for m in decision['result']['solution']]
    check(target,w,21)
    solution=rename(inv(p),w)
    goal=check(original,solution,21)
    assert len(solution)==21 and play(original,solution)==goal and goal in frames
    # Count only distinct symmetry images preserving the original named palette.
    side_counts=[]
    for sites in S:
        palette=bytes(original[i] for i in sites)
        images={transform(original,a,b) for a,b in group_actions()
                if a[sites[0]] in sites and
                bytes(b[original[a[i]]] for i in sites)==palette}
        side_counts.append(len(images))
    return dict(status='dual_replayed_witness',original=original.hex(),
        transported_target=target.hex(),transport=index,
        solution=''.join(format(m,'x') for m in solution),turns=len(solution),
        goal_frame=frames.index(goal),within_original_palette_image_counts=side_counts,
        input_sha256=sha256((HERE/'case.tsv').read_bytes()).hexdigest(),
        scope='Positive 21-turn witness for boundary1 only. Exact distance 21 is '
              'conditional on the separate native A22 exclusion and two-turn link.')
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
