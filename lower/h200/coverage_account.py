"""Count the disjoint verified union and its unclassified complement.

Run body_census.py and neighbor_audit.py first. Counts are positions up to
the 12 free rotations. A covered position has a supplied word of at most
23 turns. The complement has unknown distance.
"""
import json
from math import factorial
from pathlib import Path

from coverage_probe import selected_bodies
from model import group_actions, solved, step

HERE = Path(__file__).resolve().parent


def account():
    _, selected = selected_bodies()
    manifest = json.loads((HERE/'results/neighbors-20261231/manifest.json').read_text())
    actions = group_actions()
    def images(body):
        state = solved[:24]+body
        return {step(c,step(state,p))[24:] for p,c in actions}
    old = {min(images(b)) for b in selected}
    extra = {min(images(bytes.fromhex(row['body']))) for row in manifest['certificates']}
    if len(old)!=len(selected) or len(extra)!=len(manifest['certificates']) or old & extra:
        raise ValueError('overlapping body classes')
    ledger = HERE/'results/solved-body.txt.gz'
    if ledger.exists():
        from solved_body import checked_solved_body
        checked_solved_body(ledger)
        key = min(images(solved[24:]))
        if key in old | extra:
            raise ValueError('duplicate solved body')
        extra.add(key)
    nbody = sum(len(images(b)) for b in old | extra)
    if nbody % 12:
        raise ValueError('rotation count')
    total_body = (factorial(12)//2)*(factorial(12)//(factorial(3)**4))**2
    total = total_body*11520//12
    covered = nbody*11520//12
    return dict(total_positions_mod_rotations=total,
                covered_body_classes=len(old | extra),
                covered_oriented_bodies=nbody,
                verified_within_23_positions_mod_rotations=covered,
                unclassified_positions_mod_rotations=total-covered)


if __name__=='__main__':
    print(json.dumps(account(),indent=2))
