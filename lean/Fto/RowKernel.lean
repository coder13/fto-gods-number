import Fto.CentreData
import Fto.RankPlanes
import Fto.Model

/- The isolated row calculation. RowKernelBridge proves its equality to the
physical graph scan so a checker need not load any of the finish catalogues. -/
namespace Fto.RowKernel
open RankPlanes Physical.ProductGraph.CentreData
abbrev C := Fin 1396
abbrev Gen := Fin 5
abbrev Width := 2956800
abbrev Network := List (Nat × Nat)
abbrev Table := C → Plane

namespace CentreGraph
private def decode : Nat → Nat → List Gen
  | 0, _ => []
  | n+1, x => if x = 0 then [] else Fin.ofNat 5 (x-1) :: decode n ((x-1)/5)

def word (k : Fin 288) := decode 12 ((words >>> (32*k.val)) % (2^32))
def code (c : C) (m : Move) :=
  Nat.mod (Nat.shiftRight turns (Nat.mul 20 (Nat.add (Nat.mul 16 c.val) m.val))) 1048576
def dest (z : Nat) : C := Fin.ofNat 1396 (Nat.mod z 2048)
def sym (z : Nat) := Fin.ofNat 288 (Nat.shiftRight z 11)
end CentreGraph

def combined (moves : Move → Network) (frames : Gen → Network) (c : C) (m : Move) :=
  (CentreGraph.word (CentreGraph.sym (CentreGraph.code c m))).flatMap frames ++ moves m

def next (p : Table) (c : C) (m : Move) (w : Network) :=
  Plane.route w (p (CentreGraph.dest (CentreGraph.code c m)))

def targets : List (Fin 4127692800) := [2214056, 32364236, 35320678, 38287358, 64297426, 67264106, 85143209, 88099651, 401974792, 404931234, 445883015, 531914257, 552611840, 555716649, 638506985, 659204561, 756779000, 777476577, 780581377, 833644453, 1161786729, 1209095465, 1226836241, 1448803949, 1463587925, 1735576561, 1812453400]

def seeds (c : C) : List (Fin 4127692800) → Nat
  | [] => 0
  | q :: qs =>
    (if (⟨q.val / Width, by unfold Width; omega⟩ : C) = c then 1 <<< (q.val % Width) else 0) ||| seeds c qs

def unionMask {α : Type} (f : α → Nat) (xs : List α) :=
  xs.foldr (fun x s => f x ||| s) 0

def scan (p : Table) (w : C → Move → Network) (c : C) : Bool :=
  passed Width (p c) (seeds c targets)
    ((List.finRange 16).map fun m => next p c m (w c m))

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
    (ok : ((high (p c) ||| seeds c targets ||| x) &&& (2^Width - 1)) = 2^Width - 1) :
    scan p w c = true := by
  apply beq_iff_eq.mpr
  rw [← h] at ok
  exact ok

end Fto.RowKernel
