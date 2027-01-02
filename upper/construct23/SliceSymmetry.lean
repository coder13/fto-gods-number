import SliceTrits

/-! Separate paired symmetry images of the fixed slice-6 fiber by
    physical edge reads. -/
namespace Fto.Construct23.SliceSymmetry
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def edgeRing (f : Fin 4) (i : Fin 3) : Site :=
  Orbit.pos 5 (ringSite 0 f i)

private theorem edge_step : ∀ (m : Shift) (f : Fin 4) (i : Fin 3),
    src (bmove m) (edgeRing f i) = edgeRing f (i + delta m f) := by
  decide +kernel

theorem edge_ring (w : List Shift) (s : State) (f : Fin 4) (i : Fin 3) :
    run s (w.map bmove) (edgeRing f i) =
      s (edgeRing f (i + offset (eWord w) f)) := by
  induction w generalizing s i with
  | nil => simp [eWord, offset_zero, run]
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) _ = _
    rw [ih, step, edge_step, eWord, offset_shift, tri_assoc]

private theorem edge_cases : ∀ i : Site, 24 ≤ i.val → i.val < 36 →
    (∃ f : Fin 4, ∃ k : Fin 3, pull tail i = edgeRing f k) ∨
      (∀ m : Shift, src (bmove m) (pull tail i) = pull tail i) := by
  decide +kernel

private theorem fixed_read (w : List Shift) (s : State) (i : Site)
    (h : ∀ m : Shift, src (bmove m) i = i) :
    run s (w.map bmove) i = s i := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) i = s i
    rw [ih]
    exact congrArg s (h m)

/-- The full edge projection of a selected-trit endpoint is independent
    of the corner core. -/
theorem edge_read (u v : List Shift) (he : eWord u = eWord v)
    (i : Site) (lo : 24 ≤ i.val) (hi : i.val < 36) :
    state (u.map bmove) i = state (v.map bmove) i := by
  change run (frame 1) (head ++ (u.map bmove ++ tail)) i =
    run (frame 1) (head ++ (v.map bmove ++ tail)) i
  simp only [run_append]
  rw [read_pull (run (run (frame 1) head) (u.map bmove)) tail i,
    read_pull (run (run (frame 1) head) (v.map bmove)) tail i]
  rcases edge_cases i lo hi with ⟨f,k,h⟩ | h
  · rw [h, edge_ring, edge_ring, he]
  · rw [fixed_read _ _ _ h, fixed_read _ _ _ h]

theorem core_edge (c : Shell.Index) (i : Site)
    (lo : 24 ≤ i.val) (hi : i.val < 36) :
    state (middle c) i = state controlMid i := by
  change state ((word c).map bmove) i = _
  rw [← control_moves]
  exact edge_read _ _ (word_spec c).2.2 i lo hi

#print axioms core_edge
end Fto.Construct23.SliceSymmetry
