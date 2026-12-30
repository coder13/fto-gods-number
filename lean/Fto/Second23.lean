import Fto.TwoAnchor
import Fto.LongFamily

namespace Fto.Physical.KeyBatch.Second23
open Algebra Sliced Coverage TwoAnchor

/-- Each lane starts with distinct corner-site labels. All lanes play
their shifts simultaneously, independently of their puzzle colours. -/
def action (n : Nat) (xs : List Nat) : Rows :=
  xs.foldl (advanceA n) (fun j => ones n * j)

theorem read {n i} (hi : i < n) (xs : List Nat) (j : Tip) :
    byte (action n xs (tipSite 2 j).val) i =
      (tipSite 2 (cWord (word i xs) j)).val := by
  change lane (action n xs) i (tipSite 2 j) = _
  rw [action, ← replay hi,turns,tips]
  exact byte_repeat hi (by have := (tipSite 2 (cWord (word i xs) j)).isLt; omega)

/-- Write a one wherever at least one pair of sites differs. -/
def difference (n : Nat) (a b : Rows) (f : Tip → Tip) : List Tip → Nat
  | [] => 0
  | j :: js =>
    let diff := a (tipSite 2 j).val ^^^ b (tipSite 2 (f j)).val
    choose (difference n a b f js) (ones n) (Sliced.mask n diff 0)

theorem equalByte {n i} (hi : i < n) (a b : Rows) (f : Tip → Tip)
    (same : ∀ j, byte (a (tipSite 2 j).val) i = byte (b (tipSite 2 (f j)).val) i)
    (js : List Tip) : byte (difference n a b f js) i = 0 := by
  induction js with
  | nil => simp [difference,byte]
  | cons j js ih =>
    rw [difference,byte_choose hi (by decide),byte_xor,same,Nat.xor_self,ite_eq_left rfl,ih]

def apart (t : Duo) (f : Tip → Tip) :=
  difference t.main.count (action t.main.count t.main.pairs)
    (action t.main.count t.pairs) f (List.finRange 12) == ones t.main.count

theorem separate (t : Duo) (i : Fin t.main.count) {f} (h : apart t f = true) :
    cWord (word i.val t.main.pairs) ≠ cWord (word i.val t.pairs) ∘ f := by
  intro eq
  have z := equalByte i.isLt (action _ t.main.pairs) (action _ t.pairs) f
    (by intro j; rw [read i.isLt,read i.isLt,eq]; rfl) (List.finRange 12)
  rw [beq_iff_eq.mp h,show ones t.main.count = ones t.main.count * 1 by simp,
      byte_repeat i.isLt (by decide)] at z
  contradiction

def check (t : Duo) :=
  t.main.goodAt 13 && t.alt.goodAt 13 && apart t id && apart t Algebra.flip

theorem sound {t : Duo} (h : check t = true) (i : Fin t.main.count) :
    LongFamily.solves23 (t.main.ring,t.main.key i) := by
  simp only [check,Bool.and_eq_true] at h
  intro w
  refine Algebra.twoWitnesses HA.short _ _ _ (n := 13) ?_
    (TwoAnchor.anchored t.main h.1.1.1 i) (TwoAnchor.anchored t.alt h.1.1.2 i) w
  rintro (e|e)
  · exact separate t i h.1.2 e
  · apply separate t i h.2
    funext j
    rw [e]
    exact (c_flip _ _).symm

theorem allShifts {ts : List Duo} (ok : ts.all check = true) {x : Entry}
    (h : x ∈ (ts.map Duo.main).flatMap Page.entries) : LongFamily.solves23 x := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact sound (List.all_eq_true.mp ok t ht) i

end Fto.Physical.KeyBatch.Second23
