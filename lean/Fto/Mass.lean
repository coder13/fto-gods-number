import Fto.Counting

namespace Fto.Mass
open Fto.Counting

variable {α β : Type}

/-- The four proper-subset estimates use only marginal frequencies and
    mask sizes. See upper/MASS.md for their derivation. -/
structure Census (n w : Nat) : Prop where
  empty : w < 36 → n = 0
  small : w < 1764 → n ≤ 16713780
  medium : w < 3492 → n ≤ 1809459732
  large : w < 5472 → n ≤ 3520003068
  proper : w < 5508 → n ≤ 4902839844
  total : n ≤ 6617546556

theorem ratio {n w : Nat} (h : Census n w) :
    5508 * n ≤ 6617546556 * w := by
  rcases h with ⟨a,b,c,d,e,f⟩
  omega

theorem fractional (xs : List α) (ys : List β) (routes : α → List β)
    (f : α → Nat) (g : β → Nat) (unresolved : Nat)
    (hist : ∀ u : β → Bool, Census (xs.countP (fun x => (routes x).all u)) (ys.countP u))
    (inj : ∀ x ∈ xs, ∀ j ∈ routes x, f x ≤ g j)
    (tail : (ys.map g).sum ≤ 288 * (307366026849 + 56604290))
    (split : 288 * unresolved ≤ (xs.map f).sum + 288 * 20576747520) :
    unresolved ≤ 369350705749287063 := by
  have hc : ∀ k, 5508 * capped xs f k ≤ 6617546556 * capped ys g k := by
    intro k
    induction k with
    | zero => simp [atZero]
    | succ k ih =>
      rw [nextLayer,nextLayer,Nat.mul_add,Nat.mul_add]
      apply Nat.add_le_add ih
      apply Nat.le_trans _ (ratio (hist (fun j => decide (k < g j))))
      apply Nat.mul_le_mul_left
      apply List.countP_mono_left
      intro x hx ht
      apply List.all_eq_true.mpr
      intro j hj
      exact decide_eq_true (Nat.lt_of_lt_of_le (of_decide_eq_true ht) (inj x hx j hj))
  specialize hc ((xs.map f).sum + (ys.map g).sum)
  rw [full xs f (by omega),full ys g (by omega)] at hc
  omega

variable [DecidableEq β]

def excess (tickets cols : List β) (cap : Nat) :=
  (cols.map fun j => tickets.count j - cap).sum

private theorem upperSum (tickets cols : List β) (cap : Nat) :
    (cols.map fun j => tickets.count j).sum ≤ cap * cols.length + excess tickets cols cap := by
  induction cols with
  | nil => simp [excess]
  | cons j cols ih =>
    simp only [excess,List.map_cons,List.sum_cons,List.length_cons,Nat.mul_succ] at *
    omega

private theorem lowerSum (tickets cols : List β) (h : ∀ j ∈ tickets, j ∈ cols) :
    tickets.length ≤ (cols.map fun j => tickets.count j).sum := by
  induction tickets with
  | nil => simp
  | cons j rest ih =>
    have hj : j ∈ cols := h j (by simp)
    specialize ih (fun k hk => h k (by simp [hk]))
    have step (cs : List β) :
        (cs.map fun k => (j :: rest).count k).sum =
        (cs.map fun k => rest.count k).sum + cs.count j := by
      induction cs with
      | nil => simp
      | cons k cs hi =>
        simp only [List.map_cons,List.sum_cons,hi]
        by_cases e : k = j
        · subst k
          simp
          <;> omega
        · simp [e,Ne.symm e]
          <;> omega
    rw [step,List.length_cons]
    have := List.count_pos_iff.mpr hj
    omega

/-- A row holds up to thirteen distinct side-tagged terminal witnesses.
    Lists of rows and columns are in the same frame convention. -/
theorem incidence (rows : List α) (ends : α → List β) (hard : List β)
    (cap budget : Nat)
    (targets : ∀ x ∈ rows, ∀ j ∈ ends x, j ∈ hard)
    (thin : ∀ x ∈ rows, (ends x).length < 13 →
      (ends x).length = 4 ∨ (ends x).length = 8 ∨ (ends x).length = 12)
    (four : rows.countP (fun x => (ends x).length == 4) ≤ 414720)
    (eight : rows.countP (fun x => (ends x).length == 8) ≤ 898560)
    (twelve : rows.countP (fun x => (ends x).length == 12) ≤ 1382400)
    (tail : hard.length ≤ 2 * 307422631139)
    (bound : excess (rows.flatMap ends) hard cap ≤ budget) :
    13 * rows.length ≤ cap * (2 * 307422631139) + budget + 9607680 := by
  have deficit (rs : List α) (sub : ∀ x ∈ rs, x ∈ rows) :
      13 * rs.length ≤ (rs.flatMap ends).length +
        9 * rs.countP (fun x => (ends x).length == 4) +
        5 * rs.countP (fun x => (ends x).length == 8) +
        rs.countP (fun x => (ends x).length == 12) := by
    induction rs with
    | nil => simp
    | cons x rs ih =>
      specialize ih (fun y hy => sub y (by simp [hy]))
      have h := thin x (sub x (by simp))
      simp only [List.length_cons,List.flatMap_cons,List.length_append,List.countP_cons,
        beq_iff_eq]
      split <;> split <;> split <;> omega
  have d := deficit rows (fun _ hx => hx)
  have lo := lowerSum (rows.flatMap ends) hard (by
    intro j hj
    obtain ⟨x,hx,hj⟩ := List.mem_flatMap.mp hj
    exact targets x hx j hj)
  have hi := upperSum (rows.flatMap ends) hard cap
  have ht := Nat.mul_le_mul_left cap tail
  omega

end Fto.Mass
