"""Generate concrete A-side certificates from paired native receipts."""
import argparse
import json
from pathlib import Path

from global_checker_batch_generate import entry
from global_checker_corner_audit import A
from model import frames, play, require


def generate(receipts, paired):
    rows = [line.split() for line in receipts.read_text().splitlines()]
    certs = json.loads(paired.read_text())["certificates"]
    selected = {}
    for c in certs:
        selected.setdefault(c["root"], c)
    require(len(selected) == 8, "expected eight roots")
    def path(row, side):
        t,v = rows[row][2*side:2*side+2]
        return entry(t,v)
    def nums(xs):
        return "[" + ",".join(map(str,xs)) + "]"
    def moves(xs):
        return "([" + ",".join(map(str,xs)) + "] : List Nat).map (Fin.ofNat 16)"
    def shifts(xs):
        return "([" + ",".join(map(str,xs)) + "] : List Nat).map (Fin.ofNat 8)"
    parts = ["""import Fto.Lower.GlobalCheckerSwap
namespace Fto.Lower.PairedConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerSwap Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 2000000000
"""]
    for i,(root,c) in enumerate(sorted(selected.items())):
        require(c["rotation"] == 0, "rotated root needs separate transport")
        r,u = path(root,0)
        t,v = path(c["entry"],c["side"])
        native = tuple(int(x,16) for x in c["scramble"])
        require(all(m in A for m in native), "A route")
        d = tuple(A.index(m) for m in native)
        require(play(play(frames[r],u),native)==play(frames[t],v), "alignment")
        require(len(u)<=13 and len(v)<=13, "entry length")
        parts.append(f"""
def u{i} : List Move := {moves(u)}
def v{i} : List Move := {moves(v)}
def d{i} : List Shift := {shifts(d)}
theorem aligned{i} : run (run (Fto.Orbit.frame {r}) u{i}) ((d{i}).map move) =
    run (Fto.Orbit.frame {t}) v{i} := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame {r}) u{i}) ((d{i}).map move) j =
      run (Fto.Orbit.frame {t}) v{i} j := by decide +kernel
  exact h j
theorem covered{i} (w : List Shift) :
    within (run (run (Fto.Orbit.frame {r}) u{i}) (w.map move)) 23 := by
  exact coverAlignedA {r} {t} u{i} v{i} d{i} w (by decide) (by decide)
    aligned{i} (Fto.Lower.GlobalCheckerBatch.fromTests d{i} (by decide +kernel))
""")
    return "".join(parts) + "\nend Fto.Lower.PairedConcrete\n"


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipts",type=Path)
    p.add_argument("paired",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    result=generate(a.receipts,a.paired)
    with a.output.open("x") as f:f.write(result)
