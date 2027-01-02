import SynchronizedFibres
import TritOwnership

/-! Price a synchronized fibre path using actual native words. Free
    checkerboard repositioning is not silently assigned zero cost. -/
namespace Fto.Construct23.SynchronizedPhysical
open Fto SynchronizedFibres

def route {A : Type} (price : A → Nat) (a : A) (s t : State) : Prop :=
  ∃ w : List Move, w.length ≤ price a ∧ run s w = t

def total {A : Type} (price : A → Nat) (w : List A) := (w.map price).sum

theorem path_priced {A : Type} (price : A → Nat) {w : List A} {s t : State}
    (p : Path (route price) w s t) {n : Nat} (h : within s n) :
    within t (n + total price w) := by
  induction p generalizing n with
  | nil s => simpa [total] using h
  | @cons a w s v t edge rest ih =>
    obtain ⟨u, hu, he⟩ := edge
    have hv : within v (n + price a) := by
      rw [← he]
      exact weaken (TritOwnership.within_run h u) (Nat.add_le_add_left hu n)
    have ht := ih hv
    simpa only [total, List.map_cons, List.sum_cons, Nat.add_assoc] using ht

theorem lifted_priced {A X Y : Type} (price : A → Nat)
    {rx : A → X → X → Prop} {ry : A → Y → Y → Prop}
    (f : Realization rx ry (route price)) (s : State) (x : X) (y : Y)
    (w : List A) (hx : Path rx w (f.key s).1 x) (hy : Path ry w (f.key s).2 y)
    {n : Nat} (hs : within s n) :
    ∃ t, f.key t = (x,y) ∧ within t (n + total price w) := by
  obtain ⟨t, ht, hk⟩ := f.lift_path w s x y hx hy
  exact ⟨t, hk, path_priced price ht hs⟩

#print axioms path_priced
#print axioms lifted_priced
end Fto.Construct23.SynchronizedPhysical
