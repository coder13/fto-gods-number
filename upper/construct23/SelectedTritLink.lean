import WeakSliceCore

/-! Exact physical image of the selected B-trit at the frozen entrance
and exit. This does not assert that an arbitrary named-slice state has
such an entrance. -/
namespace Fto.Construct23.SelectedTritLink
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore

set_option maxRecDepth 100000
set_option maxHeartbeats 0

/-- At this entrance and exit, the indexed cores give exactly the
endpoints of B words with the selected trit. -/
theorem image_iff (s : State) :
    (∃ w : List Shift, eWord w = eWord controlShifts ∧
      state (w.map bmove) = s) ↔ ∃ c : Shell.Index, state (middle c) = s := by
  constructor
  · rintro ⟨w, hw, hs⟩
    obtain ⟨c, hc⟩ := complete_trit w hw
    exact ⟨c, hc.trans hs⟩
  · rintro ⟨c, hc⟩
    exact ⟨word c, middle_trit c, hc⟩

/-- The same selected-trit replacement works at any bounded physical
entrance. The suffix is unrestricted and is executed in the same frame. -/
theorem replace_at (s : State) (hs : bounded s) (v : List Shift)
    (hv : eWord v = eWord controlShifts) (exit : List Move) :
    ∃ c : Shell.Index,
      run s (v.map bmove ++ exit) = run s (middle c ++ exit) := by
  obtain ⟨c, hc⟩ := Shell.represented HA.valid v
  have h := same_run (hc.symm.trans (word_spec c).2.1.symm)
    (hv.trans (word_spec c).2.2.symm) s hs
  refine ⟨c, ?_⟩
  simp only [run_append]
  exact congrArg (fun x => run x exit) h

/-- Any legal frame, arbitrary charged entrance and exit, and any B word
of the selected trit admit the 11-turn replacement. -/
theorem priced_route (r : Fin 12) (head exit : List Move)
    (v : List Shift) (hv : eWord v = eWord controlShifts) :
    legal (run (frame r) (head ++ (v.map bmove ++ exit))) ∧
      within (run (frame r) (head ++ (v.map bmove ++ exit)))
        (head.length + 11 + exit.length) := by
  obtain ⟨c, hc⟩ := replace_at (run (frame r) head)
    (bounded_run _ (frame_bounded r) head) v hv exit
  have eq : run (frame r) (head ++ (v.map bmove ++ exit)) =
      run (frame r) (head ++ ChargedSegments.raw [segment c] ++ exit) := by
    have raw_eq : ChargedSegments.raw [segment c] = middle c := by
      change (word c).map bmove ++ [] = (word c).map bmove
      exact List.append_nil _
    simpa only [run_append, raw_eq] using hc
  rw [eq]
  apply ChargedSegments.covered_with_exit
  change head.length + 11 + exit.length ≤ head.length + 11 + exit.length
  exact Nat.le_refl _

/-- The physical index is unique, including when centre colours repeat. -/
theorem unique_core {c d : Shell.Index}
    (h : state (middle c) = state (middle d)) : c = d := by
  apply middle_injective
  have e := congrArg (fun s => run s (ArrivalUnion.back tail)) h
  unfold state at e
  simpa only [run_append, ArrivalUnion.undo] using e

/-- A matched selected-trit endpoint is legal, in the literal slice,
and costs at most 4 + 11 + 1. -/
theorem priced_endpoint (s : State)
    (h : ∃ w : List Shift, eWord w = eWord controlShifts ∧
      state (w.map bmove) = s) :
    legal s ∧ inSlice s ∧ within s 16 := by
  obtain ⟨c, hc⟩ := (image_iff s).mp h
  rw [← hc]
  exact ⟨(covered _ (middle_onB c)).1, middle_slice c,
    (covered _ (middle_onB c)).2⟩

/-- Any physical access match must be in the same frame, and the access
turns are charged. -/
theorem access {s : State} (hs : legal s) (w : List Move) (a : Symmetry.Index)
    (h : ∃ v : List Shift, eWord v = eWord controlShifts ∧
      state (v.map bmove) = Symmetry.act a (run s w)) :
    within s (w.length + 16) := by
  obtain ⟨c, hc⟩ := (image_iff _).mp h
  exact after_access hs w a c hc.symm

/-- The control belongs to the image, with an explicitly supplied
selected-trit word. -/
theorem control_in_image :
    ∃ c : Shell.Index, state (middle c) = state controlMid ∧
      ∀ d, state (middle d) = state controlMid → d = c := by
  have h : ∃ w : List Shift, eWord w = eWord controlShifts ∧
      state (w.map bmove) = state controlMid :=
    ⟨controlShifts, rfl, congrArg state control_moves⟩
  obtain ⟨c, hc⟩ := (image_iff _).mp h
  exact ⟨c, hc, fun d hd => unique_core (hd.trans hc.symm)⟩

#print axioms replace_at
#print axioms priced_route
#print axioms image_iff
#print axioms unique_core
#print axioms priced_endpoint
#print axioms access
#print axioms control_in_image
end Fto.Construct23.SelectedTritLink
