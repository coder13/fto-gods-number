import Fto.Counting

namespace Fto.TerminalLoad
open Counting

/-- One layer, with repetitions for projection and target multiplicities.
In the intended interpretation each load sums spatial counts over 288
projection symmetries. The conversion to fixed-corner counts also divides
by 12. The census, physical injections and tail bounds are external. -/
structure Layer (p q tail : Nat) where
  starts : List Nat
  targets : List (Fin 27)
  routes : Nat → List (Fin 27)
  source : Nat → Nat
  dest : Fin 27 → Nat
  census : ∀ u : Fin 27 → Bool,
    q * starts.countP (fun x => (routes x).all u) ≤ p * targets.countP u
  transport : ∀ x ∈ starts, ∀ j ∈ routes x, source x ≤ dest j
  finish : (targets.map dest).sum ≤ 3456 * tail

def Layer.load {p q tail} (l : Layer p q tail) := (l.starts.map l.source).sum

theorem Layer.limit {p q tail} (l : Layer p q tail) :
    q * l.load ≤ p * (3456 * tail) := by
  have h : ∀ k, q * capped l.starts l.source k ≤ p * capped l.targets l.dest k := by
    intro k
    induction k with
    | zero => simp [atZero]
    | succ k ih =>
      rw [nextLayer,nextLayer,Nat.mul_add,Nat.mul_add]
      apply Nat.add_le_add ih
      apply Nat.le_trans _ (l.census (fun j => decide (k < l.dest j)))
      apply Nat.mul_le_mul_left
      apply List.countP_mono_left
      intro x hx hk
      apply List.all_eq_true.mpr
      intro j hj
      exact decide_eq_true (Nat.lt_of_lt_of_le (of_decide_eq_true hk) (l.transport x hx j hj))
  specialize h ((l.starts.map l.source).sum + (l.targets.map l.dest).sum)
  rw [full _ _ (by omega),full _ _ (by omega)] at h
  exact Nat.le_trans h (Nat.mul_le_mul_left p l.finish)

-- From the radius-one counts, replacing depths 24 and 25 with the
-- published certificate lengths. The final three have length 22.
abbrev h22 := 307366026849 + 56604290
abbrev h21 := h22 + 5888866994371 + 25644745 + 3
abbrev h20 := h21 + 23052443371951 + 7233174
abbrev h19 := h20 + 40267258644491 + 1612670

abbrev R7 := Layer 906801504 72
abbrev R8 := Layer 449491646892 5508
abbrev R9 := Layer 563400143844 5508
abbrev R10 := Layer 6617546556 5508

-- Charge the whole rank-eleven layer, regardless of the opposite side.
abbrev last := 3456 * 96 * 28740096000

theorem beyond31 (a : R9 h22) (b : R10 h21) {n : Nat}
    (split : 3456 * n ≤ a.load + b.load + last) :
    n ≤ 38890046219688212131 := by
  have ha := a.limit
  have hb := b.limit
  unfold h21 h22 last at *
  omega

theorem beyond30 (a : R8 h22) (b : R9 h21) (c : R10 h20) {n : Nat}
    (split : 3456 * n ≤ a.load + b.load + c.load + last) :
    n ≤ 694034841033298123696 := by
  have ha := a.limit
  have hb := b.limit
  have hc := c.limit
  unfold h20 h21 h22 last at *
  omega

theorem beyond29 (a : R7 h22) (b : R8 h21) (c : R9 h20) (d : R10 h19) {n : Nat}
    (split : 3456 * n ≤ a.load + b.load + c.load + d.load + last) :
    n ≤ 3584840671066648474746 := by
  have ha := a.limit
  have hb := b.limit
  have hc := c.limit
  have hd := d.limit
  unfold h19 h20 h21 h22 last at *
  omega

/-- A common capacity on all targets, and extra capacity on the short
family. The two lists are weighted by projection orbit size. Short
targets also occur in the full list. No independence of routes is used. -/
structure TwoCaps (q common extra allTail shortTail : Nat) where
  starts : List Nat
  targets : List (Fin 27)
  shortTargets : List (Fin 27)
  routes : Nat → List (Fin 27)
  source : Nat → Nat
  dest : Fin 27 → Nat
  census : ∀ u : Fin 27 → Bool, q * starts.countP (fun x => (routes x).all u) ≤
    common * targets.countP u + extra * shortTargets.countP u
  transport : ∀ x ∈ starts, ∀ j ∈ routes x, source x ≤ dest j
  finish : (targets.map dest).sum ≤ 3456 * allTail
  shortFinish : (shortTargets.map dest).sum ≤ 3456 * shortTail

def TwoCaps.load {q a b h t} (l : TwoCaps q a b h t) := (l.starts.map l.source).sum

theorem TwoCaps.limit {q a b h t} (l : TwoCaps q a b h t) :
    q * l.load ≤ a * (3456 * h) + b * (3456 * t) := by
  have h₁ : ∀ k, q * capped l.starts l.source k ≤
      a * capped l.targets l.dest k + b * capped l.shortTargets l.dest k := by
    intro k
    induction k with
    | zero => simp [atZero]
    | succ k ih =>
      have step : q * above l.starts l.source k ≤
          a * above l.targets l.dest k + b * above l.shortTargets l.dest k := by
        apply Nat.le_trans _ (l.census (fun j => decide (k < l.dest j)))
        apply Nat.mul_le_mul_left
        apply List.countP_mono_left
        intro x hx hk
        apply List.all_eq_true.mpr
        intro j hj
        exact decide_eq_true (Nat.lt_of_lt_of_le (of_decide_eq_true hk) (l.transport x hx j hj))
      simp only [nextLayer, Nat.mul_add]
      omega
  specialize h₁ ((l.starts.map l.source).sum + (l.targets.map l.dest).sum +
    (l.shortTargets.map l.dest).sum)
  rw [full _ _ (by omega), full _ _ (by omega), full _ _ (by omega)] at h₁
  exact Nat.le_trans h₁ (Nat.add_le_add (Nat.mul_le_mul_left a l.finish)
    (Nat.mul_le_mul_left b l.shortFinish))

abbrev scale := 2592 * 2916
abbrev common (long : Nat) := long * 2592
abbrev premium (total long : Nat) := (total - long) * 2916 - common long
abbrev Allocation (total long : Nat) := TwoCaps scale (common long) (premium total long)
abbrev Split8 := Allocation 449491646892 202155423028
abbrev Split9 := Allocation 563400143844 56215569576
abbrev Split10 := Allocation 6617546556 4836
abbrev short21 := 2660541035864
abbrev short22 := 42371536344 - 8 * 21874291

-- These inequalities are conditional on both the subset checks and
-- the finish tail counts. The numbers of shifts are external inputs.
theorem split31 (a : Split9 h22 short22) (b : Split10 h21 short21) {n : Nat}
    (split : 3456 * n ≤ a.load + b.load + last) :
    n ≤ 20162378900547311980 := by
  have ha := a.limit
  have hb := b.limit
  unfold premium common scale h21 h22 short21 short22 last at *
  omega

theorem split30 (a : Split8 h22 short22) (b : Split9 h21 short21) (c : R10 h20)
    {n : Nat} (split : 3456 * n ≤ a.load + b.load + c.load + last) :
    n ≤ 646314356340639260840 := by
  have ha := a.limit
  have hb := b.limit
  have hc := c.limit
  unfold premium common scale h20 h21 h22 short21 short22 last at *
  omega

theorem split29 (a : R7 h22) (b : Split8 h21 short21) (c : R9 h20) (d : R10 h19)
    {n : Nat} (split : 3456 * n ≤ a.load + b.load + c.load + d.load + last) :
    n ≤ 3578176316740931726426 := by
  have ha := a.limit
  have hb := b.limit
  have hc := c.limit
  have hd := d.limit
  unfold premium common scale h19 h20 h21 h22 short21 last at *
  omega

end Fto.TerminalLoad

#print axioms Fto.TerminalLoad.beyond29
#print axioms Fto.TerminalLoad.beyond30
#print axioms Fto.TerminalLoad.beyond31
#print axioms Fto.TerminalLoad.split29
#print axioms Fto.TerminalLoad.split30
#print axioms Fto.TerminalLoad.split31
