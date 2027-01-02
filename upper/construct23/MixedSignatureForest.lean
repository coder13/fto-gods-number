import TipMultisetKey
import SignatureMerge
import CyclicPrefixForest

/-! A compact distinctness check for a larger physical mixed-prefix forest.
    Sorted numeric signatures are checked for strict adjacent inequalities. -/
namespace Fto.Construct23.MixedSignatureForest
open Fto Fto.Algebra Fto.Construct23.BOrbitForest
open Fto.Construct23.TipMultisetKey Fto.Construct23.CyclicRingKey
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def signature (s : State) : Nat :=
  ((CyclicRingKey.key s) ++ (TipMultisetKey.key s)).foldl
    (fun n x => n * 16777216 + x) 0

theorem invariant {s t : State} (h : Reaches s t) :
    signature s = signature t := by
  unfold signature
  rw [CyclicRingKey.invariant h, TipMultisetKey.invariant h]

def gaps : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: xs => a < b ∧ gaps (b :: xs)

def gapsB : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: xs => decide (a < b) && gapsB (b :: xs)

theorem gaps_of_bool (xs : List Nat) (h : gapsB xs = true) : gaps xs := by
  induction xs with
  | nil => trivial
  | cons a xs ih =>
    cases xs with
    | nil => trivial
    | cons b xs =>
      have hh : decide (a < b) = true ∧ gapsB (b :: xs) = true :=
        Bool.and_eq_true_iff.mp h
      exact ⟨of_decide_eq_true hh.1, ih hh.2⟩

theorem gaps_pairwise (xs : List Nat) (h : gaps xs) :
    xs.Pairwise (· < ·) := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    cases xs with
    | nil => simp
    | cons b xs =>
      obtain ⟨hab,hbs⟩ := h
      have hp := ih hbs
      apply List.Pairwise.cons
      · intro c hc
        rcases List.mem_cons.mp hc with hc | hc
        · simpa [hc] using hab
        · exact Nat.lt_trans hab ((List.pairwise_cons.mp hp).1 c hc)
      · exact hp

theorem nodup_of_gaps (xs : List Nat)
    (h : gaps (SignatureMerge.sort xs)) : xs.Nodup := by
  have hp := gaps_pairwise _ h
  have hn : (SignatureMerge.sort xs).Nodup :=
    hp.imp (fun hab => Nat.ne_of_lt hab)
  exact (SignatureMerge.sort_perm xs).nodup hn

#print axioms invariant
#print axioms nodup_of_gaps
end Fto.Construct23.MixedSignatureForest
