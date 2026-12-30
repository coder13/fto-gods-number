import Fto.Sliced

namespace Fto.Sliced.Tighter

/-- Reuse the exact lane count and starts of an existing 32-turn batch.
    The frame and solution may differ in every lane. -/
def Short (b : Batch) : Prop :=
  ∀ i : Fin b.count, within (lane b.start i.val) 31

theorem certify (b : Batch) (h : good b = true) (len : b.words.length ≤ 31) :
    Short b := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact fun i => weaken (replayBound b h.2 i) len

theorem replace (b : Batch) (r : Nat) (ws : List Nat)
    (h : good ⟨b.count, b.start, r, ws⟩ = true) (len : ws.length ≤ 31) :
    Short b :=
  certify ⟨b.count, b.start, r, ws⟩ h len
end Fto.Sliced.Tighter
