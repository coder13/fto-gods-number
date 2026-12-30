import Fto.ClippedRanks

namespace Fto.Physical.ProductGraph.BitDownhill
open RankPlanes

/-- A row depends only on its own data and the destinations of its 16 moves. -/
theorem scan_eq {p t : Table} {c : C} (w : C → Move → Network)
    (same : p c = t c)
    (dest : ∀ m, p (CentreGraph.dest (CentreGraph.code c m)) =
      t (CentreGraph.dest (CentreGraph.code c m))) :
    scan p w c = scan t w c := by
  unfold scan
  rw [same]
  have eq : (fun m => next p c m (w c m)) = fun m => next t c m (w c m) := by
    funext m
    rw [next,next,dest]
  rw [eq]

/-- Incrementally combine lower-neighbour masks. In particular each mask
may be checked in its own kernel reduction, keeping large integers local. -/
def part (p : Table) (w : C → Move → Network) (c : C) (ms : List Move) : Nat :=
  hits (p c) (ms.map fun m => next p c m (w c m))

theorem part_append (p : Table) (w : C → Move → Network) (c : C)
    (xs ys : List Move) :
    part p w c (xs ++ ys) = part p w c xs ||| part p w c ys := by
  induction xs with
  | nil => simp [part,hits]
  | cons x xs ih =>
    unfold part at *
    simp only [List.cons_append,List.map_cons,hits,ih,Nat.or_assoc]

theorem scan_of_part {p : Table} {w : C → Move → Network} {c : C} {x : Nat}
    (h : part p w c (List.finRange 16) = x)
    (ok : ((high (p c) ||| seeds c SeedGraph.slots ||| x) &&& (2^Width - 1)) = 2^Width - 1) :
    scan p w c = true := by
  apply beq_iff_eq.mpr
  rw [← h] at ok
  exact ok

end Fto.Physical.ProductGraph.BitDownhill
