import Fto.TailList
import Fto.Union

namespace Fto.Physical.KeyBatch
open Algebra Coverage

namespace Sparse
theorem allLast : LastLanes := by
  intro t ht i hm a
  rw [← connected] at ht
  obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ht
  exact TailBundle.covers (everyBundle b hb) i hm a

theorem solved {k : RingId} {b : Colours} (h : listed k b) (a : Block) :
    within (run (keyState k b) (turns a)) 22 := listedShifts allLast h a
end Sparse

namespace Union
theorem allShifts {x : Entry} (h : x ∈ keys) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 :=
  shifts Sparse.allLast h a

/-- An unconditional finite census in native coordinates. The family
label, centre balance, distinctness, and all-shifts conclusion are checked. -/
theorem census : ∃ xs : List Entry, xs.length = 1183784 ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧
      ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 22 :=
  ⟨keys, size, nodup, fun _ hx =>
    ⟨labels hx, balance Sparse.allLast hx, allShifts hx⟩⟩

/-- The residual 32-move problem no longer needs a premise on any
shift or tail of the 1,183,784 listed keys. -/
theorem reduce32 (entrances : Family.Missing .eleven) (outside : Sparse.Outside)
    (long : Family.Long .eleven) : upper 32 :=
  native32 entrances (Sparse.finishLanes Sparse.allLast outside) long
end Union
end Fto.Physical.KeyBatch
