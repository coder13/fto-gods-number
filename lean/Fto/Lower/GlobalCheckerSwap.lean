import Fto.Lower.GlobalCheckerOrbit
import Fto.Lower.GlobalCheckerBatch

/-! The checkerboard exchange also permutes colour names and free goals. -/
namespace Fto.Lower.GlobalCheckerSwap
open Fto Fto.Algebra Fto.Lower.GlobalCheckerOrbit Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 2000000000

def colour (n : Nat) : Nat :=
  if n < 44 then
    ([3,4,7,0,1,6,5,2,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,
      28,29,30,31,24,25,26,27,32,33,34,35,39,40,43,36,37,42,41,38] : List Nat)[n]!
  else n

theorem colourUndo (n : Nat) : colour (colour n) = n := by
  by_cases h : n < 44
  · exact (by decide +kernel : ∀ i : Fin 44, colour (colour i.val) = i.val) ⟨n,h⟩
  · simp [colour,h]

def swap (s : State) : State := fun i => colour (s (p i))

theorem swapUndo (s : State) : swap (swap s) = s := by
  funext i
  exact (colourUndo _).trans (congrArg s (invol i))

theorem swapSolved : swap solved = solved := by
  funext i
  exact (by decide +kernel : ∀ j : Site, colour (solved (p j)) = solved j) i

theorem swapFrames : ∀ r : Fin 12, ∃ t : Fin 12, ∀ i : Site,
    colour (solved (rot r (p i))) = solved (rot t i) := by
  decide +kernel

theorem swapGoal {s : State} (h : goal s) : goal (swap s) := by
  obtain ⟨r,hr⟩ := h
  change s = rotate r solved at hr
  obtain ⟨t,ht⟩ := swapFrames r
  refine ⟨t, ?_⟩
  change swap s = rotate t solved
  rw [hr]
  exact funext ht

theorem swapMoves : ∀ m : Move, ∃ n : Move, ∀ i : Site,
    src m (p i) = p (src n i) := by decide +kernel

noncomputable def swapMove (m : Move) : Move := (swapMoves m).choose

theorem swapRun (s : State) (w : List Move) :
    run (swap s) (w.map swapMove) = swap (run s w) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step (swap s) (swapMove m)) (w.map swapMove) =
      swap (run (step s m) w)
    have h : step (swap s) (swapMove m) = swap (step s m) := by
      funext i
      exact congrArg (fun j => colour (s j)) ((swapMoves m).choose_spec i).symm
    rw [h, ih]

theorem swapWithin {s : State} {n : Nat} (h : within s n) : within (swap s) n := by
  obtain ⟨w,hw,hg⟩ := h
  exact ⟨w.map swapMove, by simpa using hw, by rw [swapRun]; exact swapGoal hg⟩

theorem swapWithinIff (s : State) (n : Nat) : within (swap s) n ↔ within s n := by
  constructor
  · intro h
    have h' := swapWithin h
    rwa [swapUndo] at h'
  · exact swapWithin

theorem swapBRun (s : State) (w : List Shift) :
    run (swap s) (w.map move) = swap (run s (w.map bMove)) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step (swap s) (move m)) (w.map move) =
      swap (run (step s (bMove m)) (w.map bMove))
    have h : step (swap s) (move m) = swap (step s (bMove m)) :=
      funext fun i => congrArg (fun j => colour (s j)) (conjugate m i).symm
    rw [h, ih]

theorem swapBWithin (s : State) (w : List Shift) (n : Nat) :
    within (run (swap s) (w.map move)) n ↔ within (run s (w.map bMove)) n := by
  rw [swapBRun, swapWithinIff]

-- The same two-entry criterion on A continuations. The caller supplies
-- the transformed anchors in the original coordinates.
theorem twoEntryA (s : State) (d w : List Shift) {n : Nat}
    (hs : within (swap s) n)
    (ht : within (run (swap s) (d.map move)) n)
    (hd : ¬ GlobalCheckerCornerCriterion.exceptional (cWord d)) :
    within (run (swap s) (w.map move)) (n+10) := by
  apply (swapBWithin s w (n+10)).2
  exact twoEntryB s d w ((swapWithinIff s n).1 hs) ((swapBWithin s d n).1 ht) hd

-- Transport every lane of an existing packed B certificate without
-- regenerating its entry scrambles or proving its alignment again.
theorem coverLaneA {n : Nat} (r t : Fin 12) (u v : List Nat) (d w : List Shift)
    (ulen : u.length ≤ 13) (vlen : v.length ≤ 13)
    (same : ∀ j : Site, GlobalCheckerBatch.walk n r
      (u ++ GlobalCheckerBatch.fixed n (d.map bMove)) j.val =
      GlobalCheckerBatch.walk n t v j.val)
    (different : ¬ GlobalCheckerCornerCriterion.exceptional (cWord d)) (i : Fin n) :
    within (run (swap (run (Fto.Orbit.frame r)
      (Fto.Lower.FamilyWaveOffsets.decode i.val u))) (w.map move)) 23 := by
  apply (swapBWithin _ w 23).2
  exact GlobalCheckerBatch.coverLane r t u v d ulen vlen same different i w

theorem coverAlignedA (r t : Fin 12) (u v : List Move) (d w : List Shift)
    (hu : u.length ≤ 13) (hv : v.length ≤ 13)
    (aligned : run (run (Fto.Orbit.frame r) u) (d.map move) =
      run (Fto.Orbit.frame t) v)
    (different : ¬ GlobalCheckerCornerCriterion.exceptional (cWord d)) :
    within (run (run (Fto.Orbit.frame r) u) (w.map move)) 23 := by
  have hs := fromFrame r u hu
  have ht := fromFrame t v hv
  rw [← aligned] at ht
  exact GlobalCheckerCornerCriterion.twoEntry _ d w hs ht different

end Fto.Lower.GlobalCheckerSwap
