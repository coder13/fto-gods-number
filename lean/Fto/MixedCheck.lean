import Fto.MixedLemma
import Fto.Second23

namespace Fto.Physical.KeyBatch.Mixed
open Algebra Sliced Coverage TwoAnchor
set_option maxRecDepth 16384
set_option maxHeartbeats 200000000

/-- Five matched stickers are a necessary condition for matching the entire
corner action. The test needs only this direction. -/
def comparison (n : Nat) (a b : Rows) (f : Tip → Tip) (c : Shell.Index) : List Tip → Nat
  | [] => 0
  | j :: js =>
    let d := a (tipSite 2 (f j)).val ^^^ b (tipSite 2 (Shell.perm c j)).val
    choose (comparison n a b f c js) (ones n) (Sliced.mask n d 0)

def compareRows (n : Nat) (a b : Rows) (f : Tip → Tip) (c : Shell.Index) :=
  comparison n a b f c [0,1,2,3,4]

theorem compareZero (t : Duo) (i : Fin t.main.count) (f : Tip → Tip) (c : Shell.Index)
    (rel : ∀ j, cWord (word i.val t.main.pairs) (f j) =
      cWord (word i.val t.pairs) (Shell.perm c j)) :
    byte (compareRows t.main.count (Second23.action t.main.count t.main.pairs)
      (Second23.action t.main.count t.pairs) f c) i.val = 0 := by
  unfold compareRows
  generalize ([0,1,2,3,4] : List Tip) = js
  induction js with
  | nil => simp [comparison,byte]
  | cons j js ih =>
    rw [comparison,byte_choose i.isLt (by decide),byte_xor,Second23.read i.isLt,
      Second23.read i.isLt,rel,Nat.xor_self,ite_eq_left rfl,ih]

def checkOne (t : Duo) (f : Tip → Tip) (c : Shell.Index) :=
  let n := t.main.count
  let a := Second23.action n t.main.pairs
  let b := Second23.action n t.pairs
  compareRows n a b f c == ones n

def cornersOK (t : Duo) := Thin9.tails.all fun p =>
  checkOne t id p.1 && checkOne t Algebra.flip p.1

theorem excludes (t : Duo) (i : Fin t.main.count) (f : Tip → Tip) (c : Shell.Index)
    (h : checkOne t f c = true) :
    cWord (back (word i.val t.pairs) ++ word i.val t.main.pairs) ∘ f ≠ Shell.perm c := by
  intro eq
  have rel (j : Tip) : cWord (word i.val t.main.pairs) (f j) =
      cWord (word i.val t.pairs) (Shell.perm c j) := by
    rw [← eq,c_append,Function.comp_apply,Function.comp_apply,c_back]
  have z := compareZero t i f c rel
  unfold checkOne at h
  rw [beq_iff_eq.mp h, show ones t.main.count = ones t.main.count * 1 by simp,
    byte_repeat i.isLt (by decide)] at z
  contradiction

theorem safe (t : Duo) (ok : cornersOK t = true) (i : Fin t.main.count) :
    ∀ u ∈ Thin9.tails,
      let d := cWord (back (word i.val t.pairs) ++ word i.val t.main.pairs)
      d ≠ Shell.perm u.1 ∧ d ∘ Algebra.flip ≠ Shell.perm u.1 := by
  intro u hu
  obtain ⟨e,f⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok u hu)
  exact ⟨excludes t i id _ e,excludes t i Algebra.flip _ f⟩

def check (t : Duo) := t.main.goodAt 13 && t.alt.goodAt 14 && cornersOK t

theorem sound {t : Duo} (h : check t = true) (i : Fin t.main.count) :
    LongFamily.solves23 (t.main.entry i.val) := by
  simp only [check,Bool.and_eq_true] at h
  exact solve t h.1.1 h.1.2 i (safe t h.2 i)

theorem allShifts {ts : List Duo} (ok : ts.all check = true) {x : Entry}
    (h : x ∈ (ts.map Duo.main).flatMap Page.entries) : LongFamily.solves23 x := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact sound (List.all_eq_true.mp ok t ht) i

end Fto.Physical.KeyBatch.Mixed
