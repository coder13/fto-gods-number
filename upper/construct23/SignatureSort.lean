/-! Structural sorting for small certificate checks in the kernel. -/
namespace Fto.Construct23.SignatureSort

def insert (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys => if x ≤ y then x :: y :: ys else y :: insert x ys

def sort : List Nat → List Nat
  | [] => []
  | x :: xs => insert x (sort xs)

theorem insert_perm (x : Nat) (xs : List Nat) :
    (insert x xs).Perm (x :: xs) := by
  induction xs with
  | nil => exact .refl _
  | cons y ys ih =>
    simp only [insert]
    split
    · exact .refl _
    · exact (List.Perm.cons y ih).trans (List.Perm.swap _ _ _)

theorem sort_perm (xs : List Nat) : (sort xs).Perm xs := by
  induction xs with
  | nil => exact .refl _
  | cons x xs ih => exact (insert_perm x _).trans (List.Perm.cons x ih)

private theorem insert_sorted (x : Nat) (xs : List Nat)
    (h : xs.Pairwise (· ≤ ·)) : (insert x xs).Pairwise (· ≤ ·) := by
  induction xs with
  | nil => simp [insert]
  | cons y ys ih =>
    obtain ⟨hy,hys⟩ := List.pairwise_cons.mp h
    simp only [insert]
    split
    · rename_i hxy
      exact List.Pairwise.cons (by
        intro z hz
        rcases List.mem_cons.mp hz with rfl | hz
        · exact hxy
        · exact Nat.le_trans hxy (hy _ hz)) h
    · rename_i hxy
      apply List.Pairwise.cons
      · intro z hz
        have hh := (insert_perm x ys).mem_iff.mp hz
        rcases List.mem_cons.mp hh with rfl | hz
        · omega
        · exact hy _ hz
      · exact ih hys

theorem sort_sorted (xs : List Nat) : (sort xs).Pairwise (· ≤ ·) := by
  induction xs with
  | nil => simp [sort]
  | cons x xs ih => exact insert_sorted x _ ih

theorem sort_congr {xs ys : List Nat} (h : xs.Perm ys) :
    sort xs = sort ys :=
  List.Perm.eq_of_pairwise
    (fun _ _ _ _ ha hb => Nat.le_antisymm ha hb)
    (sort_sorted xs) (sort_sorted ys)
    ((sort_perm xs).trans (h.trans (sort_perm ys).symm))
end Fto.Construct23.SignatureSort
