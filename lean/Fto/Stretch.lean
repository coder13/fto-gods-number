import Fto.Sliced

namespace Fto.Sliced.Stretch

/-- Reuse the count and starts in an existing batch, regardless of its old words. -/
def Short (b : Batch) : Prop :=
  ∀ i : Fin b.count, within (lane b.start i.val) 29

theorem replay (b : Batch) (frames : Nat) (words : List Nat)
    (ok : good ⟨b.count, b.start, frames, words⟩ = true) (size : words.length ≤ 29) :
    Short b := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at ok
  intro i
  exact weaken (replayBound ⟨b.count, b.start, frames, words⟩ ok.2 i) size

end Fto.Sliced.Stretch
