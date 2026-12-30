import Fto.Lower.Reverse

/-! Coverage obligations for a depth-limited streaming search. An output
may over-report corner keys, but it must include every hit at every depth. -/
namespace Fto.Lower
open Orbit

abbrev Gate := Nat → State → Prop

/-- A gate must pass every projected suffix within the budget. -/
def Safe (pass : Gate) :=
  ∀ {d b} {w : List Move} {r : Fin 12},
    w.length ≤ d → run b w = body (frame r) → pass d b

theorem safe_and {p q : Gate} (hp : Safe p) (hq : Safe q) :
    Safe (fun d b => p d b ∧ q d b) :=
  fun l h => ⟨hp l h,hq l h⟩

/-- The radius used may be larger than the budget. Outside the filter
collection (for example d > 11) one may just return true. -/
theorem safe_filters {pass : Gate}
    (h : ∀ d, (∀ b, pass d b) ∨
      (Stable (pass d) ∧ ∃ radius, d ≤ radius ∧ Seeded (pass d) radius)) :
    Safe pass := by
  intro d b w r l e
  rcases h d with all | ⟨stable,rad,le,seed⟩
  · exact all b
  · exact suffix_hit stable seed (Nat.le_trans l le) e

/-- A distance table on a projection needs goal zeros and one-sided
edge inequalities. No exact-depth, consistency across frames, or additive
independence assumptions are needed. -/
theorem safe_distance (dist : State → Nat)
    (zero : ∀ r, dist (body (frame r)) = 0)
    (edge : ∀ s m, dist s ≤ dist (step s m) + 1) :
    Safe (fun d b => dist b ≤ d) := by
  intro d b w r l e
  apply Nat.le_trans _ l
  clear l
  induction w generalizing b with
  | nil =>
    change b = _ at e
    rw [e,zero]
    exact Nat.le_refl 0
  | cons a w ih =>
    exact Nat.le_trans (edge b a) (Nat.succ_le_succ (ih (b := step b a) e))

/-- Only the previous face is used to decide whether to visit a child. -/
def nextOK (p : List Move) (m : Move) : Bool :=
  match p.getLast? with
  | none => true
  | some a => allow a m

private theorem next_of_normal {p w : List Move} {m : Move}
    (h : normal (p ++ m :: w)) : nextOK p m = true := by
  unfold nextOK
  cases e : p.getLast? with
  | none => rfl
  | some a =>
    obtain ⟨q,rfl⟩ := List.getLast?_eq_some_iff.mp e
    exact h q a m w (by simp)

/-- Tree pass out d b p says the emitted set out includes all required
keys below the prefix p with projected state b and remaining budget d.
The zero-depth node still has to record matching frames. -/
def Tree (pass : Gate) (out : State → Prop) : Nat → State → List Move → Prop
  | 0, b, p => pass 0 b → ∀ r, b = body (frame r) → out (key r p)
  | d+1, b, p => pass (d+1) b →
    (∀ r, b = body (frame r) → out (key r p)) ∧
    ∀ m, nextOK p m = true → Tree pass out d (step b m) (p ++ [m])

theorem tree_hit {pass : Gate} {out : State → Prop} (safe : Safe pass)
    {d : Nat} {b : State} {p w : List Move} {r : Fin 12}
    (tree : Tree pass out d b p) (len : w.length ≤ d)
    (norm : normal (p ++ w)) (e : run b w = body (frame r)) :
    out (key r (p ++ w)) := by
  have gate := safe len e
  induction d generalizing b p w with
  | zero =>
    have := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero len)
    subst w
    rw [List.append_nil]
    exact tree gate r e
  | succ d ih =>
    obtain ⟨record,children⟩ := tree gate
    cases w with
    | nil =>
      rw [List.append_nil]
      exact record r e
    | cons m w =>
      have l := Nat.le_of_succ_le_succ len
      have child := children m (next_of_normal norm)
      have hn : normal ((p ++ [m]) ++ w) := by simpa using norm
      simpa using ih child l hn e (safe l e)

theorem tree_complete {pass : Gate} {out : State → Prop} (safe : Safe pass)
    {d : Nat} {b k : State} (tree : Tree pass out d b [])
    (h : covered b d k) : out k := by
  obtain ⟨w,r,l,n,e,rfl⟩ := h
  exact tree_hit safe tree l n e

/-- One legal missing key suffices. This statement does not assume that
all possible corner assignments are legal for the chosen body. -/
theorem exclude23 {pass : Gate} {out : State → Prop} (safe : Safe pass)
    {s b : State} (hb : body s = b) (hs : legal s)
    (tree : Tree pass out 23 b []) (missing : ¬ out (corners s)) :
    ¬ within s 23 ∧ ¬ upper 23 := by
  have no : ¬ within s 23 := fun h =>
    missing (tree_complete safe tree ((batch_iff hb 23).mp h))
  exact ⟨no,fun up => no (up s hs)⟩

end Fto.Lower
