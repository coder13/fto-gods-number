import Fto.CornerTable
import Fto.CornerKey

/-! The physical corner projection of a legal state occurs in the
closed 11,520-row corner catalogue. -/
namespace Fto.Lower.LegalCornerIndex
open Fto Fto.Fibre
set_option maxHeartbeats 6000000

theorem framed_index {s : State} (hs : Fto.Physical.framed s) :
    ∃ i : Fin 11520, sameCorners s (corner i) := by
  obtain ⟨r,w,rfl⟩ := hs
  have closed (v : List Move) (t : State) (i : Fin 11520)
      (h : sameCorners t (corner i)) :
      ∃ j : Fin 11520, sameCorners (run t v) (corner j) := by
    induction v generalizing t i with
    | nil => exact ⟨i,h⟩
    | cons m v ih =>
      obtain ⟨c, ⟨j,rfl⟩, hj⟩ := table.closed _ ⟨i,rfl⟩ m
      have ht : sameCorners (step t m) (corner j) := by
        have stable : ∀ m (p : Site), p.val < 24 → (src m p).val < 24 := by
          decide +kernel
        exact fun p hp => (h _ (stable m p hp)).trans (hj p hp)
      exact ih _ _ ht
  obtain ⟨c, ⟨i,rfl⟩, hi⟩ := table.frame r
  exact closed w _ i hi

theorem legal_index {s : State} (hs : legal s) :
    ∃ i : Fin 11520, sameCorners s (corner i) := by
  obtain ⟨w,hw⟩ := hs
  have eq : Orbit.frame 0 = solved := funext (by decide +kernel : ∀ i, Orbit.frame 0 i = solved i)
  apply framed_index
  exact ⟨0,w,by rw [eq,hw]⟩

end Fto.Lower.LegalCornerIndex
#print axioms Fto.Lower.LegalCornerIndex.legal_index
