import Fto.BitPrimitive
import Fto.SkipZero

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection SingleSide RankPlanes

def rank (p : Table) (q : Slot) := (p (row q)).read (col q).val

/-- All values above nine enter the deep check. Three fixed slots already
have a separate argument and receive budget eleven in ProductGraph.budget. -/
def clipped (p : Table) (q : Slot) : Fin 11 :=
  ⟨min (rank p q) 10,by omega⟩

def large (p : Table) : Prop :=
  10 ≤ rank p 4121835715 ∧ 10 ≤ rank p 4124943795 ∧ 10 ≤ rank p 4127405819

private theorem original {p : Table} (q : Slot) (h : (budget (clipped p) q).val ≤ 9) :
    (budget (clipped p) q).val = rank p q := by
  unfold budget clipped at *
  split at h
  · contradiction
  · rename_i hq
    rw [ite_eq_right hq]
    change min (rank p q) 10 ≤ 9 at h
    change min (rank p q) 10 = _
    omega

private theorem retained {p : Table} (l : large p) (q : Slot) (h : rank p q ≤ 9) :
    (budget (clipped p) q).val = rank p q := by
  unfold budget
  split
  · rename_i bad
    rcases bad with rfl|rfl|rfl <;> unfold large at l <;> omega
  · exact Nat.min_eq_left (by omega)

theorem stepAt {p : Table} (l : large p) {w : C → Move → Network}
    (q : Slot) (v : ∀ m, Verified (row q) m (w (row q) m))
    (ok : scan p w (row q) = true)
    (low : (budget (clipped p) q).val ≤ 9) (needed : q ∉ SeedGraph.slots) :
    ∃ m r, canon (false,step ((concrete (clipped p)).rep q) m) =
      (concrete (clipped p)).atSlot r ∧
      (budget (clipped p) r).val < (budget (clipped p) q).val := by
  have low' := low
  rw [original q low] at low'
  obtain ⟨r,hr,lt⟩ := finds ok (col q).isLt low' (fun e => needed (seed q _ e))
  obtain ⟨m,_,rfl⟩ := List.mem_map.mp hr
  have vm := v m
  obtain ⟨j,hj,he⟩ := BitRoute.source_lt vm.valid vm.padding (col q).isLt
  let k : E := ⟨j,hj⟩
  refine ⟨m,edgeNext q m k,edgeStep _ q m k (vm.labels q rfl k he),?_⟩
  rw [next,read_route he] at lt
  have small : rank p (edgeNext q m k) < rank p q := by
    rw [rank,edgeNext_row,edgeNext_col]
    exact lt
  rwa [original q low,retained l _ (by omega)]

theorem fromRows {p : Table} (l : large p) {w : C → Move → Network}
    (v : ∀ c m, Verified c m (w c m))
    (ok : ∀ c, scan p w c = true) : Downhill (clipped p) :=
  fun q => stepAt l q (v _) (ok _)

theorem finish {p : Table} (l : large p) {w : C → Move → Network}
    (v : ∀ c m, Verified c m (w c m))
    (ok : ∀ c, scan p w c = true)
    (base : ∀ j, j ≠ 0 → ∀ b s, legal s → canon (b,s) = target j → within s 23)
    (deep : ∀ q, 10 ≤ rank p q → q ∉ rareSlots →
      Fibre32 ((concrete (clipped p)).rep q)) : upper 32 := by
  apply skipZero32 _ (fromRows l v ok) base
  intro q h
  apply deep
  unfold budget clipped at h
  split at h
  · contradiction
  · change min (rank p q) 10 = 10 at h
    omega

end Fto.Physical.ProductGraph.BitDownhill
