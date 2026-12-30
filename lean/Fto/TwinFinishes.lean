import Fto.SparseFinishes
import Fto.TwinList

namespace Fto.Physical.KeyBatch.Sparse
open Sliced Algebra Coverage

theorem mainListed {t : Twin} (ht : t ∈ twins) : t.main ∈ pages := by
  rw [← linked]
  exact List.mem_map.mpr ⟨t, ht, rfl⟩

theorem marked {t : Twin} (ht : t ∈ twins) (i : Fin t.main.count)
    (hm : byte t.marked i.val ≠ 0) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 :=
  Twin.allShifts (List.all_eq_true.mp valid t ht)
    (List.all_eq_true.mp checked t.main (mainListed ht)) i hm w

/-- Only the unmarked lanes have obligations, at the original 32 offsets. -/
def Unmarked := ∀ t ∈ twins, ∀ i : Fin t.main.count, byte t.marked i.val = 0 →
  ∀ u ∈ Shell.tails, ∀ s, Multi.AtShift (reference t.main i) u s → within s 22

theorem refine (r : Unmarked) (o : Outside) : Remaining := by
  intro k hk b hb hn a
  by_cases h : listed k b
  · obtain ⟨p,hp,i,rfl,rfl⟩ := h
    rw [← linked] at hp
    obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
    by_cases m : byte t.marked i.val = 0
    · apply Classical.byContradiction
      intro bad
      obtain ⟨u,hu,he⟩ := exceptions (mainListed ht) i a bad
      exact bad (r t ht i m u hu _ he)
    exact marked ht i m a
  exact o k hk b hb hn h a

theorem twin32 (entrances : Family.Missing .eleven) (r : Unmarked) (o : Outside)
    (long : Family.Long .eleven) : upper 32 :=
  native32 entrances (refine r o) long

end Fto.Physical.KeyBatch.Sparse
