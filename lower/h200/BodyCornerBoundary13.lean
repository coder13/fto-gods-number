import Std

/-! Conditional cost consequences of the B04 body-distance computation.
    The native alignment exclusion and the bank histogram are separate premises. -/
namespace Fto.Construct23.BodyCornerBoundary13

theorem no_nonempty_at_22 {d c : Nat} (body : 14 ≤ d) (bank : 9 ≤ c) :
    ¬ d + c ≤ 22 := by omega

theorem only_boundary_at_23 {d c : Nat} (body : 14 ≤ d) (bank : 9 ≤ c)
    (budget : d + c ≤ 23) : d = 14 ∧ c = 9 := by omega

theorem need_nonempty_alignments {n : Nat} (cover : 11520 ≤ n * 16) :
    720 ≤ n := by omega

theorem need_alignments_including_identity {n : Nat} (cover : 11520 ≤ n * 17) :
    678 ≤ n := by omega

#print axioms no_nonempty_at_22
#print axioms only_boundary_at_23
#print axioms need_nonempty_alignments
end Fto.Construct23.BodyCornerBoundary13
