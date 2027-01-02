"""Generate Lean certificates for native weighted A-side joins."""
import argparse
import json
from pathlib import Path

from family_wave_mixed_incidence_verify import mul
from global_checker_batch_generate import entry
from global_checker_corner_audit import A as SHIFTS
from global_checker_route import A, End
from model import frames, play, require, rotations


def generate(receipts, audit, limit=None):
    rows = [line.split() for line in receipts.read_text().splitlines()]
    records = json.loads(audit.read_text())['records']
    end = End(A)
    if limit is not None:
        records = records[:limit]
    def moves(xs):
        return "([" + ",".join(map(str,xs)) + "] : List Nat).map (Fin.ofNat 16)"
    def shifts(xs):
        return "([" + ",".join(map(str,xs)) + "] : List Nat).map (Fin.ofNat 8)"
    parts = ['''import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000
''']
    for i,c in enumerate(records):
        token, variant = rows[c['root']][:2]
        r,u = entry(token,variant)
        t,_ = entry(c['token'],0)
        require(c['rotation']==0, 'rotated entry needs transport')
        v = tuple(int(x,16) for x in c['scramble'])
        require(len(u)<=13 and len(v)<=14, 'entry budgets')
        ci,ti=c['core'],c['trit']
        d=end.path(81*ci+ti)
        require(play(play(frames[r],u),d)==play(frames[t],v), 'alignment')
        require(all(m in SHIFTS for m in d), 'A route')
        d=tuple(SHIFTS.index(m) for m in d)
        parts.append(f"""
def u{i} : List Move := {moves(u)}
def v{i} : List Move := {moves(v)}
def d{i} : List Shift := {shifts(d)}
theorem eq{i} : run (run (Fto.Orbit.frame {r}) u{i}) ((d{i}).map move) =
    run (Fto.Orbit.frame {t}) v{i} := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame {r}) u{i}) ((d{i}).map move) j =
      run (Fto.Orbit.frame {t}) v{i} j := by decide +kernel
  exact h j
theorem clear{i} : clears d{i} := by unfold clears; decide +kernel
theorem covered{i} (w : List Shift) :
    within (run (run (Fto.Orbit.frame {r}) u{i}) (w.map move)) 23 :=
  aligned {r} {t} u{i} v{i} d{i} w (by decide) (by decide) eq{i} clear{i}
""")
    return ''.join(parts)+'\nend Fto.Lower.WeightedConcrete\n'


def closure(source):
    import re
    roots = re.findall(r'theorem covered(\d+) \(w : List Shift\) :\s+within \(run \(run \(Fto\.Orbit\.frame (\d+)\) u\d+\)', source)
    require(bool(roots), 'empty generated source')
    lines = ['import Fto.Lower.CheckerSymmetry','import Fto.Lower.WeightedConcrete','',
        'namespace Fto.Lower.WeightedClosure',
        'open Fto Fto.Orbit Fto.Lower.CheckerSymmetry Fto.Lower.WeightedConcrete','',
        'inductive Seed : State → Prop where']
    for i,r in roots:
        lines.append(f'  | seed{i} : Seed (run (Fto.Orbit.frame {r}) u{i})')
    lines += ['', 'theorem seedCovered {s : State} (h : Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s := by',
        '  cases h with']
    for i,r in roots:
        lines.append(f'  | seed{i} => exact ⟨false, covered{i}⟩')
    lines += ['', 'theorem closureCovered {s : State} (h : From Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s :=',
        '  coveredFrom (fun _ hs => seedCovered hs) h','','end Fto.Lower.WeightedClosure','']
    return '\n'.join(lines)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipts',type=Path)
    p.add_argument('audit',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--limit',type=int)
    p.add_argument('--closure',type=Path)
    a=p.parse_args()
    source=generate(a.receipts,a.audit,a.limit)
    with a.output.open('x') as f:f.write(source)
    if a.closure:
        with a.closure.open('x') as f:f.write(closure(source))
