import Std

/-! Exact partition of indexed corner obligations by a native mask and
    an explicitly enumerated complement. This proves bookkeeping only.
    Physical soundness of the covered bits is a separate obligation. -/
namespace Fto.Construct23.ResidualMasks

def bits : List Nat → Nat
  | [] => 0
  | i :: xs => 2^i ||| bits xs

theorem bits_spec (xs : List Nat) (i : Nat) :
    (bits xs).testBit i = true ↔ i ∈ xs := by
  induction xs with
  | nil => simp [bits]
  | cons a xs ih =>
    simp only [bits, Nat.testBit_or, Nat.testBit_two_pow, Bool.or_eq_true,
      decide_eq_true_eq, List.mem_cons, ih]
    constructor
    · intro h
      rcases h with h|h
      · exact Or.inl h.symm
      · exact Or.inr h
    · intro h
      rcases h with h|h
      · exact Or.inl h.symm
      · exact Or.inr h

theorem complement {a b n i : Nat} (hi : i < n)
    (union : a ||| b = 2^n - 1) (disjoint : a &&& b = 0) :
    a.testBit i = false ↔ b.testBit i = true := by
  have hu := congrArg (fun x : Nat => x.testBit i) union
  have hd := congrArg (fun x : Nat => x.testBit i) disjoint
  simp only [Nat.testBit_or, Nat.testBit_two_pow_sub_one, decide_eq_true hi] at hu
  simp only [Nat.testBit_and, Nat.zero_testBit] at hd
  cases ha : a.testBit i <;> cases hb : b.testBit i <;> simp_all

theorem list_complement {a n : Nat} (holes : List Nat) (i : Fin n)
    (union : a ||| bits holes = 2^n - 1) (disjoint : a &&& bits holes = 0) :
    a.testBit i.val = false ↔ i.val ∈ holes :=
  (complement i.isLt union disjoint).trans (bits_spec holes i.val)

#print axioms list_complement
end Fto.Construct23.ResidualMasks
