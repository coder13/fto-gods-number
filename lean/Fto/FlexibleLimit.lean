import Fto.FlexibleWords

namespace Fto.Sliced.FlexibleWords

/-- The largest number of steps across all lanes, including padding. -/
theorem budgets : batches.all (fun b => decide (b.words.length ≤ 31)) = true := by
  decide +kernel

/-- Only states represented by these batches are covered here. -/
theorem shorter : ∀ s, representative s → within s 31 := by
  rintro _ ⟨b, hb, i, rfl⟩
  have h := List.all_eq_true.mp checked b hb
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound b h.2 i) (of_decide_eq_true (List.all_eq_true.mp budgets b hb))

end Fto.Sliced.FlexibleWords
