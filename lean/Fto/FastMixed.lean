import Lean.Elab.Tactic.ElabTerm
import Fto.MixedLemma
import Fto.Second23

namespace Fto.Physical.KeyBatch.FastMixed
open Algebra Sliced Coverage TwoAnchor
set_option maxRecDepth 16384
set_option maxHeartbeats 200000000

private def distinctFrom (prev : Nat) : List Nat → List Nat
  | [] => []
  | x :: xs => if x = prev then distinctFrom x xs else x :: distinctFrom x xs

private theorem mem_distinct {x : Nat} (xs : List Nat) (h : x ∈ xs) (p : Nat) :
    x = p ∨ x ∈ distinctFrom p xs := by
  induction xs generalizing p with
  | nil => contradiction
  | cons y ys ih =>
    have hx : x = y ∨ x ∈ distinctFrom y ys := by
      rcases List.mem_cons.mp h with e | e
      · exact .inl e
      · exact ih e y
    rw [distinctFrom]
    split
    · subst y; exact hx
    · exact .inr (List.mem_cons.mpr hx)

private def packedTails := Thin9.tails.map fun u => Shell.packed u.1

/-- Compute once at elaboration, then certify all generated literals in the kernel. -/
private def codes : List Nat := by
  run_tac
    Lean.Elab.Tactic.closeMainGoalUsing `codes fun _ _ =>
      pure (Lean.toExpr (distinctFrom (2^48) packedTails))

private theorem codes_eq : codes = distinctFrom (2^48) packedTails := by decide +kernel

private theorem covered (u : Multi.Coord) (h : u ∈ Thin9.tails) : Shell.packed u.1 ∈ codes := by
  rw [codes_eq]
  exact (mem_distinct packedTails (List.mem_map.mpr ⟨u,h,rfl⟩) _).resolve_left
    (Nat.ne_of_lt (Nat.mod_lt _ (by decide)))

private abbrev Five := Nat × Nat × Nat × Nat × Nat

private def tips (c : Nat) : Five :=
  ((lookup c 0).val, (lookup c 1).val, (lookup c 2).val, (lookup c 3).val, (lookup c 4).val)

/-- Store the five compared tips as literals so the kernel can reuse
the same difference expressions across all corners. -/
private def cases5 : List Five := by
  run_tac
    Lean.Elab.Tactic.closeMainGoalUsing `cases5 fun _ _ =>
      pure (Lean.toExpr (codes.map tips))

private theorem cases5_eq : cases5 = codes.map tips := by decide +kernel

private theorem byte_or (a b i : Nat) :
    byte (a ||| b) i = byte a i ||| byte b i := by
  simp only [byte, Nat.shiftRight_or_distrib, show 256 = 2^8 from rfl, Nat.or_mod_two_pow]

private def diff (n : Nat) (a b : Rows) (j k : Tip) :=
  let d := a (tipSite 2 j).val ^^^ b (tipSite 2 k).val
  choose 0 (ones n) (Sliced.mask n d 0)

private def compareRows (n : Nat) (a b : Rows) (f : Tip → Tip) : Five → Nat
  | (u,v,w,x,y) =>
    let atTip := fun j k => diff n a b (f j) (Fin.ofNat 12 k)
    atTip 0 u ||| atTip 1 v ||| atTip 2 w ||| atTip 3 x ||| atTip 4 y

private theorem restore (k : Tip) : Fin.ofNat 12 k.val = k := Fin.ext (Nat.mod_eq_of_lt k.isLt)

theorem compareZero (t : Duo) (i : Fin t.main.count) (f : Tip → Tip) (c : Nat)
    (rel : ∀ j, cWord (word i.val t.main.pairs) (f j) =
      cWord (word i.val t.pairs) (lookup c j)) :
    byte (compareRows t.main.count (Second23.action t.main.count t.main.pairs)
      (Second23.action t.main.count t.pairs) f (tips c)) i.val = 0 := by
  have z (j : Tip) : byte (diff t.main.count (Second23.action t.main.count t.main.pairs)
      (Second23.action t.main.count t.pairs) (f j) (lookup c j)) i.val = 0 := by
    rw [diff,byte_choose i.isLt (by decide),byte_xor,Second23.read i.isLt,
      Second23.read i.isLt,rel,Nat.xor_self,ite_eq_left rfl]
    simp [byte]
  simp only [tips,compareRows,restore,byte_or,z,Nat.or_zero]

private def checkOne (t : Duo) (f : Tip → Tip) (c : Five) :=
  let n := t.main.count
  let a := Second23.action n t.main.pairs
  let b := Second23.action n t.pairs
  compareRows n a b f c == ones n

def cornersOK (t : Duo) := cases5.all fun p =>
  checkOne t id p && checkOne t Algebra.flip p

theorem excludes (t : Duo) (i : Fin t.main.count) (f : Tip → Tip) (c : Nat)
    (h : checkOne t f (tips c) = true) :
    cWord (back (word i.val t.pairs) ++ word i.val t.main.pairs) ∘ f ≠ lookup c := by
  intro eq
  have rel (j : Tip) : cWord (word i.val t.main.pairs) (f j) =
      cWord (word i.val t.pairs) (lookup c j) := by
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
  unfold cornersOK at ok
  rw [cases5_eq,List.all_map] at ok
  obtain ⟨e,f⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok _ (covered u hu))
  exact ⟨excludes t i id _ e,excludes t i Algebra.flip _ f⟩

def check (t : Duo) := t.main.goodAt 13 && t.alt.goodAt 14 && cornersOK t

theorem sound {t : Duo} (h : check t = true) (i : Fin t.main.count) :
    LongFamily.solves23 (t.main.entry i.val) := by
  simp only [check,Bool.and_eq_true] at h
  exact Mixed.solve t h.1.1 h.1.2 i (safe t h.2 i)

theorem allShifts {ts : List Duo} (ok : ts.all check = true) {x : Entry}
    (h : x ∈ (ts.map Duo.main).flatMap Page.entries) : LongFamily.solves23 x := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact sound (List.all_eq_true.mp ok t ht) i

end Fto.Physical.KeyBatch.FastMixed
