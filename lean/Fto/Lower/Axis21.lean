import Fto.Lower.Batch

/-! A legal representative of the singleton in axis family 21.
The later 22-turn witness eliminates this position from the lower-bound search. -/
namespace Fto.Lower.Axis21
set_option maxRecDepth 16384
set_option maxHeartbeats 40000000

def candidate : State := readSite 0x2727272828282525252a2a2a2b2b2b242424292929262626232221201b1a19181f1e1d1c070206050401030002070104050600030705030106020400

def solution : List Move :=
  [9,7,12,14,4,11,10,14,2,9,0,11,14,10,13,14,12,1,10,13,9,2,4,1]

-- Copied from Fto.Physical.Frames.word 6 to avoid the upper-bound dependencies.
private def orient : List Move := [0, 5, 2, 13, 8, 13, 4, 1, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 9, 12, 15, 9, 8, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 8, 1, 7, 0, 3, 8, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 8, 11, 8, 2, 15, 4, 1, 8, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 0, 11, 1, 12, 8, 9, 12, 7, 10, 0, 3, 8, 3, 7, 11, 0, 11, 8, 3, 15, 11, 12, 1, 0, 3, 8, 3, 7, 11, 0, 11, 8, 3, 15, 11, 9, 4, 3, 6, 0, 3, 8, 3, 7, 11, 0, 11, 8, 3, 15, 11, 14, 11, 10, 8, 1, 0, 3, 8, 3, 7, 11, 0, 11, 8, 3, 15, 11, 9, 0, 2]

theorem replay : run candidate solution = Orbit.frame 6 :=
  funext (by decide +kernel : ∀ i, run candidate solution i = Orbit.frame 6 i)

theorem reachable : legal candidate := by
  have h : run solved orient = Orbit.frame 6 :=
    funext (by decide +kernel : ∀ i, run solved orient i = Orbit.frame 6 i)
  exact ⟨orient ++ undo solution, by rw [run_append,h,← replay,run_undo]⟩

theorem atMost : within candidate 24 :=
  ⟨solution, by decide, 6, replay⟩

def shorter : List Move :=
  [0,9,10,9,15,1,10,7,1,11,7,9,2,3,14,2,4,0,7,11,5,14]

theorem eliminated : within candidate 22 := by
  have e : run candidate shorter = Orbit.frame 7 :=
    funext (by decide +kernel : ∀ i, run candidate shorter i = Orbit.frame 7 i)
  exact ⟨shorter, by decide, 7, e⟩

#print axioms eliminated
#print axioms reachable
#print axioms atMost
end Fto.Lower.Axis21
