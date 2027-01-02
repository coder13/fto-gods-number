"""Emit one paired proof per sign template from the late union."""
from pathlib import Path
import json
print('''import Fto.Lower.GlobalCheckerBatch
namespace Fto.Lower.PaletteExamples
open Fto Fto.Algebra Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 2000000000''')
for i,row in enumerate(json.loads(Path('results/global-checker-line-late.json').read_text())['cases']):
    x,y,r=row['example']
    z=[[3,4,7,6,11,12,15,14].index(m) for m in r]
    print(f'''
def u{i} : List Move := ({x} : List Nat).map (Fin.ofNat 16)
def v{i} : List Move := ({y} : List Nat).map (Fin.ofNat 16)
def d{i} : List Shift := ({z} : List Nat).map (Fin.ofNat 8)
theorem covered{i} (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u{i}) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u{i}) (d{i}.map bMove) =
      run (Fto.Orbit.frame 0) v{i} := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u{i}) (d{i}.map bMove) j =
        run (Fto.Orbit.frame 0) v{i} j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u{i} v{i} d{i} w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d{i} (by decide +kernel))
#print axioms covered{i}''')
print('end Fto.Lower.PaletteExamples')
