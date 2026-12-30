import Std

namespace Fto.Selection

abbrev Row := List Nat
def hits (s : Nat) (row : Row) := row.any (fun i => s.testBit i)
def covers (rows : List Row) (s : Nat) := rows.all (hits s)
def subset (s t : Nat) := ∀ i, s.testBit i = true → t.testBit i = true

def cost (s : Nat) : List Nat → Nat
  | [] => 0
  | w :: ws => (if s.testBit ws.length then w else 0) + cost s ws

theorem cost_mono {s t : Nat} (h : subset s t) (ws : List Nat) :
    cost s ws ≤ cost t ws := by
  induction ws with
  | nil => exact Nat.le_refl _
  | cons w ws ih =>
    simp only [cost]
    apply Nat.add_le_add _ ih
    split
    · rename_i e; simp [h _ e]
    · exact Nat.zero_le _

-- A successful tree certifies a lower bound. Every extension hitting an
-- uncovered clause chooses at least one of the children of the current node.
def check (rows : List Row) (ws : List Nat) (bound : Nat) : Nat → Nat → Bool
  | 0, s => decide (bound ≤ cost s ws)
  | n+1, s =>
    if bound ≤ cost s ws then true else
    match rows.find? (fun r => !hits s r) with
    | none => false
    | some r => r.all fun i => check rows ws bound n (s ||| 2^i)

theorem sound {rows : List Row} {ws : List Nat} {bound t : Nat} (ht : covers rows t = true)
    (n s : Nat) (hs : subset s t) (h : check rows ws bound n s = true) : bound ≤ cost t ws := by
  induction n generalizing s with
  | zero => exact Nat.le_trans (of_decide_eq_true h) (cost_mono hs ws)
  | succ n ih =>
    rw [check] at h
    split at h
    · exact Nat.le_trans (by assumption) (cost_mono hs ws)
    split at h
    · contradiction
    · rename_i r hr
      have hit := List.all_eq_true.mp ht r (List.mem_of_find?_eq_some hr)
      obtain ⟨i, hi, he⟩ := List.any_eq_true.mp hit
      refine ih _ ?_ (List.all_eq_true.mp h i hi)
      intro j hj
      simp only [Nat.testBit_or, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq] at hj
      rcases hj with hj | rfl
      · exact hs _ hj
      · exact he

theorem lower {rows : List Row} {ws : List Nat} {bound fuel : Nat}
    (certificate : check rows ws bound fuel 0 = true)
    (t : Nat) (ht : covers rows t = true) : bound ≤ cost t ws :=
  sound ht fuel 0 (by intro i hi; simp at hi) certificate

def joint : List Row := [
  [11],
  [12],
  [15],
  [23],
  [24],
  [14, 17],
  [4, 18],
  [14, 25],
  [19, 25],
  [4, 14, 16],
  [4, 5, 7, 8],
  [2, 6, 8, 9],
  [2, 7, 9, 10],
  [1, 3, 6, 14],
  [3, 7, 16, 17],
  [2, 13, 17, 18],
  [1, 6, 16, 19],
  [2, 6, 9, 26],
  [1, 2, 4, 7, 13],
  [2, 4, 6, 13, 14],
  [2, 3, 6, 9, 16],
  [2, 3, 5, 10, 16],
  [1, 5, 9, 13, 16],
  [1, 2, 13, 16, 18],
  [2, 8, 10, 17, 19],
  [1, 3, 4, 17, 21],
  [4, 6, 16, 17, 22],
  [1, 3, 4, 17, 26],
  [3, 4, 9, 10, 13, 14],
  [3, 5, 7, 9, 14, 16],
  [2, 3, 10, 13, 14, 16],
  [1, 2, 6, 13, 14, 21],
  [3, 7, 9, 14, 18, 21],
  [3, 8, 10, 17, 21, 22],
  [1, 3, 6, 7, 8, 9, 13],
  [1, 3, 5, 7, 9, 13, 14],
  [1, 2, 3, 8, 9, 10, 16],
  [2, 4, 6, 10, 19, 20, 21],
  [9, 10, 13, 16, 17, 19, 22],
  [2, 3, 6, 13, 18, 20, 26],
  [4, 6, 7, 13, 17, 21, 26],
  [1, 6, 7, 8, 13, 16, 17, 21],
  [2, 4, 6, 9, 10, 14, 19, 21],
  [5, 6, 8, 13, 16, 18, 19, 21],
  [1, 3, 4, 5, 7, 13, 17, 22],
  [1, 5, 6, 8, 10, 13, 17, 22],
  [1, 2, 4, 6, 9, 10, 13, 16, 17],
  [1, 2, 4, 5, 6, 10, 13, 19, 22],
  [2, 6, 7, 9, 14, 16, 18, 21, 22],
  [2, 3, 9, 13, 16, 18, 19, 21, 22],
  [2, 3, 5, 8, 10, 17, 22, 25, 26],
  [2, 3, 4, 6, 10, 13, 16, 17, 20, 21],
  [3, 5, 6, 8, 9, 16, 17, 21, 25, 26],
  [1, 6, 9, 10, 13, 16, 17, 18, 21, 22, 26],
  [5, 6, 7, 8, 9, 10, 13, 16, 17, 18, 22, 25, 26]]

-- Reversed because cost uses the length of the tail as the bit index.
def weights := [12,288,288,288,288,96,288,288,96,288,288,144,288,288,
  288,288,288,288,144,96,36,144,144,144,288,72,72].reverse
def units := List.replicate 27 1
def selected : Nat := 26138916
theorem feasible : covers joint selected = true ∧ cost selected weights = 2448 ∧
    cost selected units = 12 := by decide +kernel
theorem fewest : covers joint 25753628 = true ∧ cost 25753628 units = 11 := by decide +kernel

set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
theorem minimumWeight : ∀ t, covers joint t = true → 2448 ≤ cost t weights :=
  lower (fuel := 16) (by decide +kernel)
theorem minimumCount : ∀ t, covers joint t = true → 11 ≤ cost t units :=
  lower (fuel := 11) (by decide +kernel)
end Fto.Selection
