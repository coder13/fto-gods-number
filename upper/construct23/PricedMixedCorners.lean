import InterleavedProduct
import MixedCornerWordsVerified

/-! A reusable priced family: distinct mixed-piece bodies followed by a
    labelled-body-fixed bank. No claim that the hypotheses cover a slice. -/
namespace Fto.Construct23.PricedMixedCorners
open Fto Fto.Fibre Fto.Construct23
open InterleavedProduct Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion

theorem bank_size : MixedCornerWords.entries.length = 1326 := by decide +kernel

def body {Q X : Type} (r : Fin 12) (u : X → List Move) (v : Q → List Move)
    (z : Q × X) : State :=
  run (run (frame r) (u z.2)) (v z.1)

theorem body_legal {Q X : Type} (r : Fin 12) (u : X → List Move)
    (v : Q → List Move) (z : Q × X) : legal (body r u v z) :=
  legal_run (legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal r)) _ ) _

theorem body_within {Q X : Type} (r : Fin 12) (u : X → List Move)
    (v : Q → List Move) (z : Q × X) :
    within (body r u v z) ((u z.2).length + (v z.1).length) := by
  refine ⟨back (u z.2 ++ v z.1), ?_, ?_⟩
  · simp only [back_length, List.length_append, Nat.le_refl]
  · have e : body r u v z = run (frame r) (u z.2 ++ v z.1) := by
      simp only [body, run_append]
    change goal (run (body r u v z) (back (u z.2 ++ v z.1)))
    rw [e, undo]
    exact frame_goal r

/-- Physical hypotheses recover the middle and left choices from the
    noncorner sites. The checked bank supplies the right choices once. -/
theorem family {Q X : Type} (r : Fin 12) (u : X → List Move) (v : Q → List Move)
    (E D : Site → Prop) (he : stable E) (hd : stable D)
    (eBase : ∀ i, E i → 24 ≤ i.val) (dBase : ∀ i, D i → 24 ≤ i.val)
    (ue : ∀ t x, agree E (run t (u x)) t)
    (edge : ∀ q q', agree E (run (frame r) (v q)) (run (frame r) (v q')) → q = q')
    (left : ∀ x x', agree D (run (frame r) (u x)) (run (frame r) (u x')) → x = x')
    (zs : List ((Q × X) × Fin MixedCornerWords.entries.length))
    (hn : zs.Nodup) (n : Nat)
    (cost : ∀ z ∈ zs, (MixedCornerWords.bank z.2).length +
      ((u z.1.2).length + (v z.1.1).length) ≤ n) :
    ((zs.map (fun z => run (body r u v z.1) (MixedCornerWords.bank z.2))).Nodup ∧
      (zs.map (fun z => run (body r u v z.1) (MixedCornerWords.bank z.2))).length = zs.length) ∧
      ∀ s ∈ zs.map (fun z => run (body r u v z.1) (MixedCornerWords.bank z.2)),
        legal s ∧ within s n := by
  exact MixedCornerBank.family (body r u v) (body_legal r u v)
    (base_separate (frame r) u v E D he hd eBase dBase ue edge left)
    MixedCornerWords.bank MixedCornerWords.bank_fixed MixedCornerWords.bank_separate
    (fun z => (u z.2).length + (v z.1).length) (body_within r u v) zs hn n cost

#print axioms family
end Fto.Construct23.PricedMixedCorners
