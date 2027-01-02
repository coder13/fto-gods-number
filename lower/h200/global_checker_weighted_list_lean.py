"""Generate kernel certificates for arbitrary lists of aligned 14-turn entries."""
import argparse
import json
import re
from pathlib import Path

from global_checker_batch_generate import entry
from global_checker_corner_audit import A as SHIFTS
from global_checker_weighted_lean import closure
from model import frames, play, require


def generate(receipts,audit):
    rows=[line.split() for line in receipts.read_text().splitlines()]
    records=json.loads(audit.read_text())['records']
    def literal(xs,n):
        return "([" + ",".join(map(str,xs)) + f"] : List Nat).map (Fin.ofNat {n})"
    parts=['''import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedListConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000
''']
    for i,c in enumerate(records):
        require(c['rotation']==0,'rotated root')
        r,a=entry(*rows[c['root']][:2])
        es=c['entries']
        require(bool(es) and len(a)<=13,'entry count')
        parts.append(f"def a{i} : List Move := {literal(a,16)}\n")
        for j,z in enumerate(es):
            t=z['frame']
            b=tuple(int(x,16) for x in z['scramble'])
            d=tuple(int(x,16) for x in z['alignment'])
            require(len(b)<=14 and all(m in SHIFTS for m in d),'budgets')
            require(play(play(frames[r],a),d)==play(frames[t],b),'alignment')
            d=tuple(SHIFTS.index(m) for m in d)
            parts.append(f"""
def v{i}_{j} : List Move := {literal(b,16)}
def d{i}_{j} : List Shift := {literal(d,8)}
theorem eq{i}_{j} : run (run (Fto.Orbit.frame {r}) a{i}) ((d{i}_{j}).map move) =
    run (Fto.Orbit.frame {t}) v{i}_{j} := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame {r}) a{i}) ((d{i}_{j}).map move) k =
      run (Fto.Orbit.frame {t}) v{i}_{j} k := by decide +kernel
  exact h k
""")
        ds='['+','.join(f'd{i}_{j}' for j in range(len(es)))+']'
        parts.append(f"def ds{i} : List (List Shift) := {ds}\n")
        parts.append(f"theorem clear{i} : clearsList ds{i} := by unfold clearsList; decide +kernel\n")
        parts.append(f"""theorem valid{i} (d : List Shift) (hd : d ∈ ds{i}) :
    within (run (run (Fto.Orbit.frame {r}) a{i}) (d.map move)) 14 := by
  simp only [ds{i},List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with """+' | '.join('rfl' for _ in es)+'\n')
        for j,z in enumerate(es):
            parts.append(f"""  · rw [eq{i}_{j}]
    exact frameBound {z['frame']} v{i}_{j} 14 (by decide)
""")
        parts.append(f"""theorem covered{i} (w : List Shift) :
    within (run (run (Fto.Orbit.frame {r}) a{i}) (w.map move)) 23 :=
  weightedList ds{i} (frameBound {r} a{i} 13 (by decide)) (valid{i}) clear{i} w
""")
    return ''.join(parts)+'\nend Fto.Lower.WeightedListConcrete\n'


def close(source):
    source=re.sub(r'\) a(\d+)',r') u\1',source)
    out=closure(source).replace('WeightedConcrete','WeightedListConcrete').replace(
        'WeightedClosure','WeightedListClosure')
    return re.sub(r'\bu(\d+)',r'a\1',out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('receipts','audit','output','closure'):p.add_argument(n,type=Path)
    a=p.parse_args()
    s=generate(a.receipts,a.audit)
    with a.output.open('x') as f:f.write(s)
    with a.closure.open('x') as f:f.write(close(s))
