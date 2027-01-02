import Fto.StickerBridge
import Fto.Lower.Check

/-! Transfer a native lower-bound witness to the sticker model. -/
namespace Fto.Lower.PhysicalCertificate
open Fto.StickerBridge Fto.Physical.Trapezoid

private theorem frame_zero : Fto.StickerBridge.frame 0 = solved := by
  funext i
  exact (by decide +kernel : ∀ i : Site, Orbit.frame 0 i = solved i) i

theorem legal_render {s : State} (h : legal s) :
    ∃ w : List Move, play start w = render s := by
  obtain ⟨w,rfl⟩ := h
  refine ⟨w.map backwards, ?_⟩
  rw [← render_solved, ← render_run]

theorem solvable_render_iff {s : State} (h : legal s) (n : Nat) :
    solvable (render s) n ↔ within s n := by
  obtain ⟨w,rfl⟩ := h
  simpa only [frame_zero] using framed_solution 0 w n

/-- A certified native exclusion supplies a reachable sticker position
with the same exclusion, for any move budget. -/
theorem exclusion {s : State} (h : legal s) {n : Nat} (hn : ¬ within s n) :
    ∃ w : List Move, ¬ solvable (play start w) n := by
  obtain ⟨w,hw⟩ := legal_render h
  exact ⟨w,fun hs => hn ((solvable_render_iff h n).mp (hw ▸ hs))⟩

#print axioms legal_render
#print axioms solvable_render_iff
#print axioms exclusion
end Fto.Lower.PhysicalCertificate
