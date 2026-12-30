import Fto.Finish26
import Fto.SkipZero

namespace Fto.Physical.KeyBatch.Finish26
open ProductGraph SingleSide

theorem tailBound (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ Thirteen.reached ∧ y ∉ DuoCensus.reached) :
    ys.length * Shell.tails.length ≤ 36340672 := by
  have sep : (DuoCensus.reached ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨DuoCensus.unique,nd,?_⟩
    rintro x hx y hy rfl
    exact (pending x hy).2 hx
  have h := sep.length_le_of_subset (l₂ := Thirteen.reached) (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · rcases List.mem_append.mp h with h | h
      · exact List.mem_append_left _ h
      exact List.mem_append_right _ (DuoCensus.subsetThirteen h)
    exact (pending x h).1)
  rw [List.length_append,DuoCensus.size,Thirteen.reachedSize] at h
  rw [Shell.tail_size]
  omega

/-- The unlisted keys range only over nonzero rings. On the checked
thirteen-turn pages only the 32 farthest offsets can still matter. -/
theorem reduced32 (d : Slot → Fin 11) (next : Downhill d)
    {extra : List Entry} (doneExtra : ∀ x ∈ extra, LongFamily.solves23 x)
    (tails : Tail23.Tails extra) (rest : Tail23.Remaining extra)
    (long : NonzeroKeys.Remaining)
    (ten : ∀ q, (ProductGraph.budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 :=
  skipZero32 d next (base (keys doneExtra tails rest long)) ten

end Fto.Physical.KeyBatch.Finish26
