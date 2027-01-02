import ParametricFamily

/-! Exact residual obligations on the physical center-fixed catalogue. -/
namespace Fto.Construct23.CenterFamilyBank
open Fto Fto.Construct23.CenterFixedFiber
noncomputable section
open scoped Classical

abbrev Key := Index

def state (i : Key) : State := (enumeration i).val.val

/-- A mask is credited only with a word and a physical goal replay. -/
structure Bank (n : Nat) where
  mask : Key → Bool
  word : Key → List Move
  price : ∀ i, mask i = true → (word i).length ≤ n
  replay : ∀ i, mask i = true → goal (run (state i) (word i))

theorem Bank.hit {n : Nat} (b : Bank n) (i : Key) (h : b.mask i = true) :
    within (state i) n := ⟨b.word i, b.price i h, b.replay i h⟩

/-- A missing bit is an obligation. It does not assert a lower bound. -/
def hole {n : Nat} (b : Bank n) (i : Key) : Prop := b.mask i = false

theorem residual_iff {n : Nat} (b : Bank n) :
    (∀ s, legal s → fixed s → within s n) ↔
      ∀ i, hole b i → within (state i) n := by
  constructor
  · intro h i _
    exact h _ (enumeration i).val.property (enumeration i).property
  · intro h
    apply (coverage_iff n).mpr
    intro e c
    cases hm : b.mask (e,c) with
    | false => exact h (e,c) hm
    | true => exact b.hit (e,c) hm

/-- Union preserves soundness with a left-biased choice on overlaps. -/
def merge {n : Nat} (a b : Bank n) : Bank n where
  mask := fun i => a.mask i || b.mask i
  word := fun i => if a.mask i then a.word i else b.word i
  price := by
    intro i h
    cases ha : a.mask i with
    | false => simpa [ha] using b.price i (by simpa [ha] using h)
    | true => simpa [ha] using a.price i ha
  replay := by
    intro i h
    cases ha : a.mask i with
    | false => simpa [ha] using b.replay i (by simpa [ha] using h)
    | true => simpa [ha] using a.replay i ha

theorem merge_hole {n : Nat} (a b : Bank n) (i : Key) :
    hole (merge a b) i ↔ hole a i ∧ hole b i := by
  cases ha : a.mask i <;> cases hb : b.mask i <;> simp [hole, merge, ha, hb]

/-- Exact worst-edge accounting. A per-edge upper bound on remaining
    corners transfers directly to the merged certificate. -/
def holesAt {n : Nat} (b : Bank n) (e : Fin 239500800) : List (Fin 11520) :=
  (List.finRange 11520).filter (fun c => !(b.mask (e,c)))

theorem mem_holesAt {n : Nat} (b : Bank n) (e : Fin 239500800) (c : Fin 11520) :
    c ∈ holesAt b e ↔ hole b (e,c) := by
  cases h : b.mask (e,c) <;> simp [holesAt, hole, h]

theorem close_by_edge {n : Nat} (b : Bank n)
    (repair : ∀ e c, c ∈ holesAt b e → within (state (e,c)) n) :
    ∀ s, legal s → fixed s → within s n := by
  apply (residual_iff b).mpr
  intro i hi
  exact repair i.1 i.2 ((mem_holesAt b i.1 i.2).mpr hi)

#print axioms residual_iff
#print axioms merge_hole
#print axioms close_by_edge
end
end Fto.Construct23.CenterFamilyBank
