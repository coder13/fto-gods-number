"""Emit a kernel-checkable site-action certificate for the corner bank."""
from pathlib import Path
import argparse

p=argparse.ArgumentParser()
p.add_argument('bank',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
rows=[line.split('\t') for line in a.bank.read_text().splitlines()]
words=['['+', '.join(str(int(c,16)) for c in w)+']' for _,w in rows]
text='''import Fto.Model

/-! The explicit bank fixes every labelled edge and center site.
The corner action and actual word cost are checked from the move tables. -/
namespace Fto.Construct23.UniversalCorners

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def wordSrc : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (wordSrc w i)

theorem run_at (s : State) (w : List Move) (i : Site) :
    run s w i = s (wordSrc w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

def words : List (List Move) := [
'''+',\n'.join('  '+w for w in words)+'''
]

set_option maxHeartbeats 0 in
set_option maxRecDepth 100000 in
theorem fixed_and_short : ∀ w ∈ words, w.length ≤ 23 ∧
    ∀ i : Site, 24 ≤ i.val → wordSrc w i = i := by
  decide +kernel

theorem words_length : words.length = '''+str(len(rows))+''' := by decide +kernel

def cornerCode (w : List Move) : Nat :=
  ((List.finRange 24).map fun i => (wordSrc w ⟨i.val, by omega⟩).val).foldl
    (fun a b => 32 * a + b) 0

set_option maxHeartbeats 0 in
set_option maxRecDepth 100000 in
theorem distinct_actions : (words.map cornerCode).Nodup := by
  decide +kernel

theorem body_fixed (s : State) (w : List Move) (h : w ∈ words)
    (i : Site) (hi : 24 ≤ i.val) : run s w i = s i := by
  rw [run_at, (fixed_and_short w h).2 i hi]

end Fto.Construct23.UniversalCorners
'''
a.output.write_text(text)
