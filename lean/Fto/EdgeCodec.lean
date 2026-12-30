import Fto.EdgeClosure
import Fto.EdgeNumber

namespace Fto.Physical.ProductGraph.EdgeCodec
open Projection Unshuffle EdgeLayout EdgeNumber
open EdgeSites (tp site)
set_option maxHeartbeats 6000000
set_option maxRecDepth 8192

/-- The solver numbers edge sites in a different order. Values away
from edge sites are irrelevant to the projection. -/
def address (j : Site) : Fin 12 :=
  [11,8,10,9,3,0,2,1,7,6,5,4].getD (j.val - 24) 0

private theorem addr : ∀ i, address (site i) = i := by decide +kernel

def state (i : E) (j : Site) := EdgeClosure.all.draw (decode i) (address j)

theorem read (i : E) : EdgeClosure.read (state i) = EdgeClosure.all.draw (decode i) := by
  funext j
  exact congrArg _ (addr j)

theorem valid (i : E) : EdgeClosure.odd (state i) := by
  unfold EdgeClosure.odd
  rw [read,← EdgeClosure.reference]
  have h := EdgeClosure.all.reach (decode i)
  rw [show EdgeClosure.all.sign (decode i) = true from EdgeNumber.odd i] at h
  exact h

theorem small (i : E) : Small (state i) := by
  intro j
  have h := EdgeClosure.smallRow (valid i) (address j)
  rw [read] at h
  exact h

private def Rel (s : Shifts) (x y : Nat) : Prop :=
  ∀ f i, x = (piece false f i).val ↔ y = (piece false f (i + s f)).val

private def Aligned {n} (s : Shifts) (x y : Row n) := ∀ i, Rel s (x i) (y i)

private theorem merge {n r} (L : Layer n r) (d : Fin r) {s : Shifts}
    {x y : Row 3} {u v : Row n} (a : Aligned s x y) (b : Aligned s u v) :
    Aligned s (L.shuffle d x u) (L.shuffle d y v) := by
  intro i
  simp only [Layer.shuffle,Function.comp_apply,concat]
  split
  · exact a _
  · exact b _

private def face (k : Fin 4) : Face := [2,0,1,3].getD k.val 0
private def signed (k : Fin 4) (j : Fin 3) := if k = 0 ∨ k = 2 then -j else j

/-- For two triples the solver order reverses the native cycle. -/
private theorem orientation : ∀ (k : Fin 4) (b : Bool) (z j : Fin 3)
    (f : Face) (i t : Trit), (f = face k → t = signed k z) →
    (tp k (tri (b,0) j) = (piece false f i).val ↔
     tp k (tri (b,z) j) = (piece false f (i+t)).val) := by decide +kernel

private theorem rotate (k : Fin 4) (x : Choice3) {s : Shifts}
    (h : s (face k) = signed k x.2) :
    Aligned s ((triple (tp k)).draw (x.1,0)) ((triple (tp k)).draw x) := by
  intro j f i
  exact orientation k x.1 x.2 j f i (s f) (fun eq => eq.symm ▸ h)

private theorem offsets (c : Code) : ∃ s, Aligned s
    (EdgeClosure.all.draw (clean c)) (EdgeClosure.all.draw c) := by
  rcases c with ⟨a,x,b,y,d,z,w⟩
  let s : Shifts := fun f =>
    if f = 0 then y.2 else if f = 1 then -z.2 else if f = 2 then -x.2 else w.2
  exact ⟨s,merge twelve a (rotate 0 x (s := s) rfl)
    (merge nine b (rotate 1 y (s := s) rfl)
      (merge six d (rotate 2 z (s := s) rfl) (rotate 3 w (s := s) rfl)))⟩

theorem covers (v : State) (h : EdgeClosure.odd v) : ∃ i, Match (state i) v := by
  obtain ⟨c,e,sign⟩ := EdgeClosure.contains h
  obtain ⟨s,rel⟩ := offsets c
  refine ⟨encode c,s,fun j hj => ?_⟩
  obtain ⟨i,rfl⟩ := EdgeSites.cover j hj
  have eq := read (encode c)
  rw [roundtrip c sign] at eq
  have ok := rel i
  rw [e,← eq] at ok
  exact ok

theorem checked : EdgeChecks state := EdgeClosure.checked valid covers

end Fto.Physical.ProductGraph.EdgeCodec
