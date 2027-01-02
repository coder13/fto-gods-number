"""Generate Lean proofs for blocks covered jointly by two 14-turn entries."""
import argparse
import json
from pathlib import Path

from global_checker_batch_generate import entry
from global_checker_corner_audit import A as SHIFTS
from global_checker_weighted_lean import closure
from model import frames, play, require


def generate(receipts, audit):
    rows=[line.split() for line in receipts.read_text().splitlines()]
    records=json.loads(audit.read_text())['records']
    def literal(xs,typ,n):
        return "([" + ",".join(map(str,xs)) + f"] : List Nat).map (Fin.ofNat {n})"
    def moves(xs):return literal(xs,'Move',16)
    def shifts(xs):return literal(xs,'Shift',8)
    parts=['''import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedMultiConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000
''']
    for i,c in enumerate(records):
        require(c['rotation']==0 and len(c['entries'])==2,'two aligned entries')
        r,a=entry(*rows[c['root']][:2])
        parts.append(f"def a{i} : List Move := {moves(a)}\n")
        for j,z in enumerate(c['entries']):
            t=z['frame']
            b=tuple(int(x,16) for x in z['scramble'])
            d=tuple(int(x,16) for x in z['alignment'])
            require(len(a)<=13 and len(b)<=14 and all(m in SHIFTS for m in d),'budgets')
            require(play(play(frames[r],a),d)==play(frames[t],b),'alignment')
            d=tuple(SHIFTS.index(m) for m in d)
            parts.append(f"""
def v{i}_{j} : List Move := {moves(b)}
def d{i}_{j} : List Shift := {shifts(d)}
theorem eq{i}_{j} : run (run (Fto.Orbit.frame {r}) a{i}) ((d{i}_{j}).map move) =
    run (Fto.Orbit.frame {t}) v{i}_{j} := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame {r}) a{i}) ((d{i}_{j}).map move) k =
      run (Fto.Orbit.frame {t}) v{i}_{j} k := by decide +kernel
  exact h k
""")
        t,u=(z['frame'] for z in c['entries'])
        parts.append(f"""
theorem clear{i} : clearsTwo d{i}_0 d{i}_1 := by unfold clearsTwo; decide +kernel
theorem covered{i} (w : List Shift) :
    within (run (run (Fto.Orbit.frame {r}) a{i}) (w.map move)) 23 :=
  alignedTwo {r} {t} {u} a{i} v{i}_0 v{i}_1 d{i}_0 d{i}_1 w
    (by decide) (by decide) (by decide) eq{i}_0 eq{i}_1 clear{i}
""")
    return ''.join(parts)+'\nend Fto.Lower.WeightedMultiConcrete\n'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('receipts','audit','output','closure'):p.add_argument(n,type=Path)
    a=p.parse_args()
    source=generate(a.receipts,a.audit)
    import re
    closed=closure(re.sub(r'\) a(\d+)', r') u\1', source))
    closed=closed.replace('WeightedConcrete','WeightedMultiConcrete').replace(
        'WeightedClosure','WeightedMultiClosure')
    closed=re.sub(r'\bu(\d+)', r'a\1', closed)
    with a.output.open('x') as f:f.write(source)
    with a.closure.open('x') as f:f.write(closed)
