import Std

/-! A linear adjacency certificate for distinct natural fingerprints. -/
namespace Fto.Construct23.OrderedFingerprint

def increasing : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: xs => (a < b) && increasing (b :: xs)

theorem above (a : Nat) (xs : List Nat) (h : increasing (a :: xs) = true) :
    ∀ b ∈ xs, a < b := by
  induction xs generalizing a with
  | nil => simp
  | cons c xs ih =>
    have hc : a < c ∧ increasing (c :: xs) = true := by
      simpa [increasing, Bool.and_eq_true] using h
    intro b hb
    rcases List.mem_cons.mp hb with hb | hb
    · simpa [hb] using hc.1
    · exact Nat.lt_trans hc.1 (ih c hc.2 b hb)

theorem nodup (xs : List Nat) (h : increasing xs = true) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    apply List.nodup_cons.mpr
    refine ⟨?_, ih ?_⟩
    · intro ha
      exact Nat.lt_irrefl a (above a xs h a ha)
    · cases xs with
      | nil => rfl
      | cons b xs =>
        have hh : a < b ∧ increasing (b :: xs) = true := by
          simpa [increasing, Bool.and_eq_true] using h
        exact hh.2

theorem nodup_of_sorted (xs : List Nat)
    (h : increasing (xs.mergeSort (· ≤ ·)) = true) : xs.Nodup :=
  (List.mergeSort_perm xs (· ≤ ·)).nodup_iff.mp (nodup _ h)

#print axioms nodup_of_sorted
end Fto.Construct23.OrderedFingerprint
