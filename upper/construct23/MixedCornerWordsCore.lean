import MixedCornerBank

namespace Fto.Construct23.MixedCornerWords
open Fto Fto.Fibre Fto.Construct23.MixedCornerBank

def signature (s : State) : Nat :=
  (((List.finRange 24).map fun i => s (Fin.ofNat 60 i.val))).foldl
    (fun a b => 8*a + b) 0

theorem same_signature {s t : State} (h : sameCorners s t) :
    signature s = signature t := by
  have e : (fun i : Fin 24 => s (Fin.ofNat 60 i.val)) =
      (fun i : Fin 24 => t (Fin.ofNat 60 i.val)) := by
    funext i
    apply h
    simp only [Fin.val_ofNat]
    omega
  unfold signature
  rw [e]

abbrev Entry := List Move × Nat

def valid (e : Entry) : Prop :=
  fixed e.1 ∧ signature (run solved e.1) = e.2

instance (w : List Move) : Decidable (fixed w) := by unfold fixed; infer_instance
instance (e : Entry) : Decidable (valid e) := by unfold valid; infer_instance

def rising : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: xs => (a < b) && rising (b :: xs)

theorem rising_pairwise (xs : List Nat) (h : rising xs = true) :
    xs.Pairwise (· < ·) := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    cases xs with
    | nil => simp
    | cons b xs =>
      have hh : a < b ∧ rising (b :: xs) = true := by
        simpa only [rising, Bool.and_eq_true, decide_eq_true_eq] using h
      have ht := ih hh.2
      apply List.pairwise_cons.mpr
      refine ⟨?_,ht⟩
      intro c hc
      rcases List.mem_cons.mp hc with rfl | hc
      · exact hh.1
      · exact Nat.lt_trans hh.1 ((List.pairwise_cons.mp ht).1 c hc)

theorem rising_nodup (xs : List Nat) (h : rising xs = true) : xs.Nodup :=
  List.nodup_iff_pairwise_ne.mpr ((rising_pairwise xs h).imp (fun e => Nat.ne_of_lt e))

end Fto.Construct23.MixedCornerWords
