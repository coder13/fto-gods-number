import ResidualMasks

/-! Bookkeeping for contiguous certificate chunks. Physical validity of
    each chunk is supplied separately by FixedBodyCriterion.RangeBatch. -/
namespace Fto.Construct23.RangeMasks

def span (offset count : Nat) : Nat := (2^count - 1) <<< offset

theorem span_spec (o n i : Nat) :
    (span o n).testBit i = true ↔ o ≤ i ∧ i < o+n := by
  simp only [span, Nat.testBit_shiftLeft, Nat.testBit_two_pow_sub_one,
    Bool.and_eq_true, decide_eq_true_eq]
  omega

def spans : List (Nat × Nat) → Nat
  | [] => 0
  | (o,n)::xs => span o n ||| spans xs

theorem spans_spec (xs : List (Nat × Nat)) (i : Nat) :
    (spans xs).testBit i = true ↔ ∃ x ∈ xs, x.1 ≤ i ∧ i < x.1+x.2 := by
  induction xs with
  | nil => simp [spans]
  | cons x xs ih =>
    rcases x with ⟨o,n⟩
    simp only [spans, Nat.testBit_or, Bool.or_eq_true, span_spec, ih,
      List.mem_cons, exists_eq_or_imp]

#print axioms spans_spec
end Fto.Construct23.RangeMasks
