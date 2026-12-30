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
    simp only [excess,List.map_cons,List.sum_cons,List.length_cons,Nat.mul_succ] at ih ⊢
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

/-- Count how far short rows fall below a chosen number of witnesses.
    Long rows need not be truncated for this inequality. -/
def shortage (k : Nat) (rows : List α) (ends : α → List β) :=
  (rows.map fun x => k - (ends x).length).sum

theorem generalIncidence (rows : List α) (ends : α → List β) (hard : List β)
    (k cap budget loss : Nat)
    (targets : ∀ x ∈ rows, ∀ j ∈ ends x, j ∈ hard)
    (deficit : shortage k rows ends ≤ loss)
    (tail : hard.length ≤ 2 * 307422631139)
    (bound : excess (rows.flatMap ends) hard cap ≤ budget) :
    k * rows.length ≤ cap * (2 * 307422631139) + budget + loss := by
  have short (rs : List α) : k * rs.length ≤ (rs.flatMap ends).length + shortage k rs ends := by
    induction rs with
    | nil => simp [shortage]
    | cons x rs ih =>
      simp only [shortage,List.map_cons,List.sum_cons,List.flatMap_cons,
        List.length_append,List.length_cons,Nat.mul_succ] at ih ⊢
      omega
  have lo := lowerSum (rows.flatMap ends) hard (by
    intro j hj
    obtain ⟨x,hx,hj⟩ := List.mem_flatMap.mp hj
    exact targets x hx j hj)
  have hi := upperSum (rows.flatMap ends) hard cap
  have ht := Nat.mul_le_mul_left cap tail
  have hr := short rows
  omega

omit [DecidableEq β] in
/-- A certified direct table can only decrease the shortage when rows
    are removed. There is no hypothesis about statistical independence. -/
theorem restrictShortage (k : Nat) (ends : α → List β) {xs ys : List α}
    (sub : xs.Sublist ys) : shortage k xs ends ≤ shortage k ys ends := by
  induction sub with
  | slnil => exact Nat.le_refl _
  | cons a _ ih => simp only [shortage,List.map_cons,List.sum_cons] at *; omega
  | cons_cons a _ ih => simp only [shortage,List.map_cons,List.sum_cons] at *; omega


/-- Short rows of the external census after removing the direct cases.
    The list stores a count at each length from 0 through 32. -/
def histogram : List Nat := [
  0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0,
  1105920, 0, 552960, 0, 691200, 0, 2211840, 2764800,
  2488320, 1105920, 3594240, 2211840, 24744960, 12718080, 12165120, 25989120,
  64212480]


def prefixCount (hist : List Nat) : Nat → Nat
  | 0 => 0
  | k+1 => prefixCount hist k + hist[k]?.getD 0

def weightedLoss (hist : List Nat) : Nat → Nat
  | 0 => 0
  | k+1 => weightedLoss hist k + prefixCount hist (k+1)

theorem totals : histogram.length = 33 ∧ histogram.sum = 156556800 ∧
    weightedLoss histogram 33 = 485015040 := by decide +kernel

omit [DecidableEq β] in
theorem shortageBound (rows : List α) (ends : α → List β) (hist : List Nat) (k : Nat)
    (census : ∀ i < k, rows.countP (fun x => (ends x).length == i) ≤ hist[i]?.getD 0) :
    shortage k rows ends ≤ weightedLoss hist k := by
  let before (n : Nat) (rs : List α) := rs.countP (fun x => decide ((ends x).length < n))
  have inc (n : Nat) (rs : List α) :
      before (n+1) rs = before n rs + rs.countP (fun x => (ends x).length == n) := by
    induction rs with
    | nil => rfl
    | cons x rs ih =>
      simp only [before,List.countP_cons,decide_eq_true_eq,beq_iff_eq] at ih ⊢
      split <;> split <;> split <;> omega
  have advance (n : Nat) (rs : List α) :
      shortage (n+1) rs ends = shortage n rs ends + before (n+1) rs := by
    induction rs with
    | nil => rfl
    | cons x rs ih =>
      simp only [shortage,before,List.map_cons,List.sum_cons,List.countP_cons,decide_eq_true_eq]
        at ih ⊢
      split <;> omega
  have pre (i : Nat) (hi : i ≤ k) : before i rows ≤ prefixCount hist i := by
    induction i with
    | zero => simp [prefixCount,before]
    | succ i ih =>
      rw [inc,prefixCount]
      exact Nat.add_le_add (ih (by omega)) (census i hi)
  suffices ∀ i, i ≤ k → shortage i rows ends ≤ weightedLoss hist i from this k (Nat.le_refl _)
  intro i hi
  induction i with
  | zero =>
    rw [weightedLoss]
    clear pre census hi
    induction rows with
    | nil => exact Nat.le_refl _
    | cons x xs ih => simpa [shortage] using ih
  | succ i ih =>
    rw [advance,weightedLoss]
    exact Nat.add_le_add (ih (by omega)) (pre _ hi)

theorem deepIncidence (rows : List α) (ends : α → List β) (hard : List β)
    (cap budget : Nat)
    (targets : ∀ x ∈ rows, ∀ j ∈ ends x, j ∈ hard)
    (census : ∀ i < 33, rows.countP (fun x => (ends x).length == i) ≤ histogram[i]?.getD 0)
    (tail : hard.length ≤ 2 * 307422631139)
    (bound : excess (rows.flatMap ends) hard cap ≤ budget) :
    33 * rows.length ≤ cap * (2 * 307422631139) + budget + 485015040 := by
  have h := shortageBound rows ends histogram 33 census
  rw [totals.2.2] at h
  exact generalIncidence rows ends hard _ _ _ _ targets h tail bound

end Fto.Mass
