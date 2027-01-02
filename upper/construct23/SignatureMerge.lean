import SignatureSort
/-! A structural, permutation-certified merge tree for kernel checks.
    Sorting need not be trusted. The caller checks strict adjacent gaps. -/
namespace Fto.Construct23.SignatureMerge
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def merge : Nat → List Nat → List Nat → List Nat
  | 0, xs, ys => xs ++ ys
  | _+1, [], ys => ys
  | _+1, xs, [] => xs
  | n+1, x::xs, y::ys =>
    if x ≤ y then x :: merge n xs (y::ys) else y :: merge n (x::xs) ys

theorem merge_perm (n : Nat) (xs ys : List Nat) :
    (merge n xs ys).Perm (xs ++ ys) := by
  induction n generalizing xs ys with
  | zero => exact .refl _
  | succ n ih =>
    cases xs with
    | nil => exact .refl _
    | cons x xs =>
      cases ys with
      | nil => simpa [merge] using (List.append_nil (x::xs)).symm ▸ (List.Perm.refl (x::xs))
      | cons y ys =>
        simp only [merge]
        split
        · exact List.Perm.cons x (ih _ _)
        · exact (List.Perm.cons y (ih _ _)).trans List.perm_middle.symm

def tree : Nat → List Nat → List Nat
  | 0, xs => xs
  | n+1, xs =>
    if xs.length ≤ 1 then xs
    else merge xs.length (tree n (xs.take (xs.length / 2)))
      (tree n (xs.drop (xs.length / 2)))

theorem tree_perm (n : Nat) (xs : List Nat) : (tree n xs).Perm xs := by
  induction n generalizing xs with
  | zero => exact .refl _
  | succ n ih =>
    simp only [tree]
    split
    · exact .refl _
    · exact (merge_perm _ _ _).trans
        (((ih _).append (ih _)).trans (List.Perm.of_eq (List.take_append_drop _ _)))

def sort (xs : List Nat) : List Nat := tree xs.length xs

theorem sort_perm (xs : List Nat) : (sort xs).Perm xs := tree_perm _ _
end Fto.Construct23.SignatureMerge
