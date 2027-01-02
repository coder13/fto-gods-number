import Fto.Lower.ExitMenuPhysical

namespace Fto.Lower.ExitMenu.Cover
open Fto.Lower.ExitMenu.Physical Fto.Lower.ExitMenu.Replay

-- A physical scramble starts at a solved frame. The checkerboard
-- turns are all on the other side from the first exit, if present.
def Route (u : List Move) (x : State) : Prop :=
  ∃ (start : State) (p h : List Move) (b : Bool),
    goal start ∧ p.length + h.length + u.length ≤ 23 ∧
    p.length ≤ (if u.length = 2 then 13 else 14) ∧
    (∀ m ∈ h, side m.val = b) ∧
    (∀ m ∈ u.head?, side m.val ≠ b) ∧
    run (run (run start p) h) u = x

def Short (x : State) := ∃ u : List Move, u.length ≤ 1 ∧ Route u x

theorem mapRoute (i : Fin 48) {u x} (r : Route u x) :
    Route (u.map (image i)) (Symmetry.act (sym i) x) := by
  obtain ⟨s,p,h,b,g,n,k,hb,ub,rfl⟩ := r
  refine ⟨_,p.map (image i),h.map (image i),if b then side (image i 0).val else
    !(side (image i 0).val),preserves i g,by simpa using n,by simpa using k,?_,?_,?_⟩
  · intro m hm
    obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hm
    have a := sides i t
    rw [hb t ht] at a
    cases b <;> cases e : side (image i 0).val <;> simp [e] at a ⊢ <;> simp_all
  · cases u with
    | nil => simp
    | cons t ts =>
      have a := sides i t
      have z := ub t (by simp)
      simp only [List.map_cons,List.head?_cons,Option.mem_some_iff]
      intro m eq
      subst m
      cases b <;> cases e : side (image i 0).val <;> simp [e] at a ⊢ <;> simp_all
  · simp only [transport]

theorem inverseMove : ∀ (i : Fin 48) (m : Move), ∃ n : Move, image i n = m := by
  decide +kernel

theorem preimage (i : Fin 48) {x : State} (hx : legal x) :
    ∃ y, legal y ∧ Symmetry.act (sym i) y = x := by
  obtain ⟨w,rfl⟩ := hx
  have lift : ∃ v, List.map (image i) v = w := by
    induction w with
    | nil => exact ⟨[], rfl⟩
    | cons m ms ih =>
      obtain ⟨t,ht⟩ := inverseMove i m
      obtain ⟨v,hv⟩ := ih
      exact ⟨t :: v, by simp [ht,hv]⟩
  obtain ⟨v,hv⟩ := lift
  exact ⟨run solved v,⟨v,rfl⟩,by rw [transport,hv,show Symmetry.act (sym i) solved = solved from funext (fixes i)]⟩

theorem lengthBound {α : Type} (xs ys : List α) (nd : xs.Nodup) (h : xs ⊆ ys) :
    xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨a,b,rfl⟩ := List.append_of_mem (h (by simp : x ∈ x :: xs))
    obtain ⟨fresh,tail⟩ := List.nodup_cons.mp nd
    have sub : xs ⊆ a ++ b := by
      intro z hz
      have hz' := h (List.mem_cons_of_mem x hz)
      have ne : z ≠ x := by intro e; exact fresh (e ▸ hz)
      simpa [ne] using hz'
    have le := ih _ tail sub
    simp at le ⊢
    omega

def Covers (es : List Nat) := ∀ y, legal y →
    Short y ∨ ∃ e ∈ es, Route (ending e) y

theorem byteBound : endings.all (fun e => decide (e < 256)) = true := by decide +kernel

theorem unionBound (es : List Nat) (sets : Nat → List State) (cost : Nat → Nat)
    (h : ∀ e ∈ es, (sets e).length ≤ cost e) :
    (es.flatMap sets).length ≤ (es.map cost).sum := by
  induction es with
  | nil => simp
  | cons e es ih =>
    have first := h e (by simp)
    have tail := ih (fun x hx => h x (by simp [hx]))
    simp only [List.flatMap_cons,List.length_append,List.map_cons,List.sum_cons]
    exact Nat.add_le_add first tail

theorem supported : endings.all (fun e => actions.all (fun g =>
    get gross (pull g e) != 0)) = true := by decide +kernel

-- All three census obligations concern just the reference edge.
theorem necessary (targets cheap : List State) (offers : Nat → List State)
    (nd : targets.Nodup) (count : demand ≤ targets.length)
    (legalTargets : ∀ x ∈ targets, legal x)
    (shortBudget : cheap.length ≤ base)
    (shortComplete : ∀ x ∈ targets, Short x → x ∈ cheap)
    (budget : ∀ e, (offers e).length ≤ get gross e - get losses e)
    (complete : ∀ e x, get gross e ≠ 0 → x ∈ targets → Route (ending e) x → x ∈ offers e)
    (es : List Nat) (ok : ∀ e ∈ es, e ∈ endings) (all : Covers es) :
    49 ≤ es.length ∧ (es.length = 49 → (es.filter switched).length ≤ 19) := by
  apply bound es ok
  intro i
  let sets := fun e => offers (pull (code i) e)
  have sub : targets ⊆ cheap ++ es.flatMap sets := by
    intro x hx
    obtain ⟨y,hy,eq⟩ := preimage i (legalTargets x hx)
    apply List.mem_append.mpr
    rcases all y hy with ⟨u,hu,r⟩ | ⟨e,he,r⟩
    · left
      apply shortComplete x hx
      exact ⟨_,by simpa using hu,eq ▸ mapRoute i r⟩
    · right
      have small : e < 256 := of_decide_eq_true (List.all_eq_true.mp byteBound e (ok e he))
      have h := mapRoute i r
      rw [eq, show (ending e).map (image i) = ending (pull (code i) e) from decode i ⟨e,small⟩] at h
      have mem : code i ∈ actions := by
        rw [ordered]
        exact List.mem_map.mpr ⟨i, by simp, rfl⟩
      have pos := List.all_eq_true.mp (List.all_eq_true.mp supported e (ok e he)) (code i) mem
      exact List.mem_flatMap.mpr ⟨e,he,complete _ x (by simpa using pos) hx h⟩
  have le := lengthBound _ _ nd sub
  rw [List.length_append] at le
  exact Nat.le_trans count (Nat.le_trans le (Nat.add_le_add shortBudget
    (unionBound es sets (amount (code i)) (fun e _ => budget _))))

#print axioms mapRoute
#print axioms preimage
#print axioms necessary
end Fto.Lower.ExitMenu.Cover
