import Fto.BitDownhill

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection SingleSide

abbrev Labels := Site → Nat → Nat

def onEdges := (List.finRange 60).filter fun j => decide (edge j)

def unionMask {α : Type} (f : α → Nat) (xs : List α) :=
  xs.foldr (fun x s => f x ||| s) 0

private theorem clear {α : Type} {f : α → Nat} {xs : List α} {k : Nat}
    (h : (unionMask f xs).testBit k = false) :
    ∀ x ∈ xs, (f x).testBit k = false := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [unionMask,List.foldr_cons,Nat.testBit_or,Bool.or_eq_false_iff] at h
    intro y hy
    rcases List.mem_cons.mp hy with rfl|hy
    · exact h.1
    exact ih h.2 y hy

/-- At a fixed offset every one of the three piece names must agree at all
twelve sites. A single nonzero bit witnesses a mismatch for that offset. -/
def mismatch (a b : Labels) (f : Face) (d : Trit) :=
  unionMask (fun j => unionMask (fun i =>
    a j (piece false f i).val ^^^ b j (piece false f (i+d)).val)
    (List.finRange 3)) onEdges

def rejected (a b : Labels) (f : Face) :=
  mismatch a b f 0 &&& mismatch a b f 1 &&& mismatch a b f 2

theorem choices {a b : Labels} {f : Face} {k : Nat}
    (h : (rejected a b f).testBit k = false) :
    ∃ d : Trit, ∀ j, edge j → ∀ i : Trit,
      (a j (piece false f i).val).testBit k =
        (b j (piece false f (i+d)).val).testBit k := by
  simp only [rejected,Nat.testBit_and,Bool.and_eq_false_iff] at h
  have selected : ∃ d, (mismatch a b f d).testBit k = false := by
    rcases h with (h|h)|h
    · exact ⟨0,h⟩
    · exact ⟨1,h⟩
    · exact ⟨2,h⟩
  obtain ⟨d,hd⟩ := selected
  refine ⟨d,?_⟩
  intro j hj i
  have member : j ∈ onEdges := List.mem_filter.mpr ⟨List.mem_finRange j,decide_eq_true hj⟩
  have e := clear (clear hd j member) i (List.mem_finRange i)
  simpa [Nat.testBit_xor] using e

def routed (w : Network) (p : Labels) : Labels := fun j x => BitRoute.route w (p j x)

theorem verified {c : C} {m : Move} {w : Network} {p b : Labels}
    (hw : BitRoute.valid w = true)
    (hpad : BitRoute.route w (2^Width - 1) = 2^Width - 1)
    (hp : ∀ (i : E) (j : Site) (x : Nat),
      (p j x).testBit i.val = decide (EdgeCodec.state i j = x))
    (hb : ∀ q : Slot, row q = c → ∀ (j : Site) (x : Nat), x < 60 →
      (b j x).testBit (col q).val = decide (edgeAfter q m j = x))
    (good : ∀ f : Face, rejected (routed w p) b f &&& (2^Width - 1) = 0) :
    Verified c m w := by
  refine ⟨hw,hpad,?_⟩
  intro q hq j he
  have ready (f : Face) : (rejected (routed w p) b f).testBit (col q).val = false := by
    have e := congrArg (fun n : Nat => n.testBit (col q).val) (good f)
    simpa [(col q).isLt] using e
  have ex := fun f => choices (ready f)
  let d : Shifts := fun f => Classical.choose (ex f)
  refine ⟨d,?_⟩
  intro l hl f i
  have e := Classical.choose_spec (ex f) l hl i
  rw [routed,he,hp,hb q hq _ _ (Fin.isLt _)] at e
  exact of_decide_eq_true (by simp [d,e])

end Fto.Physical.ProductGraph.BitDownhill
