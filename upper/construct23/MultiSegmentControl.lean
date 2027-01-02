import MultiSegmentFamily
namespace Fto.Construct23.MultiSegmentControl
open Fto Fto.Algebra Fto.Construct23.MultiSegmentFamily
set_option maxHeartbeats 0
def samples : List (List Move × Nat) := [
  (raw (k := 4) ⟨⟨[0,1,6], by decide⟩, 2, 4, 0, 7⟩, 5428911652688001135)
  ,(raw (k := 4) ⟨⟨[1,6], by decide⟩, 3, 2, 0, 4⟩, 5428912747955058285)
  ,(raw (k := 4) ⟨⟨[5,6], by decide⟩, 3, 2, 0, 4⟩, 5429751683916985965)
  ,(raw (k := 4) ⟨⟨[0,3,5,6], by decide⟩, 2, 4, 0, 7⟩, 5431152465975343215)
  ,(raw (k := 4) ⟨⟨[2,4,7], by decide⟩, 2, 4, 0, 3⟩, 5503506859466651760)
  ,(raw (k := 4) ⟨⟨[0,6], by decide⟩, 2, 4, 2, 3⟩, 5646491775291914355)
  ,(raw (k := 4) ⟨⟨[0,1,7], by decide⟩, 1, 3, 1, 0⟩, 5789755971483364980)
  ,(raw (k := 4) ⟨⟨[2,4,5,7], by decide⟩, 2, 4, 2, 1⟩, 5863508956582933620)
  ,(raw (k := 4) ⟨⟨[0,1,3,6], by decide⟩, 3, 2, 6, 1⟩, 6008449929514806900)
  ,(raw (k := 4) ⟨⟨[0,1,6], by decide⟩, 4, 5, 0, 3⟩, 6295843542907908720)
  ,(raw (k := 4) ⟨⟨[0,5], by decide⟩, 7, 6, 2, 7⟩, 6655007799396167535)
  ,(raw (k := 4) ⟨⟨[1,3,6], by decide⟩, 0, 1, 7, 0⟩, 7376142257238537330)
]
theorem replay : ∀ x ∈ samples, Fto.Construct23.VariableCheckerScores8.code (run solved x.1) = x.2 := by
  decide +kernel
#print axioms replay
end Fto.Construct23.MultiSegmentControl
