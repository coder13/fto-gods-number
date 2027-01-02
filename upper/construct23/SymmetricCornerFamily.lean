import ExtendedCorner
import SymmetryInverse

/-! Transport the priced corner families through paired symmetries.
    Freeness of the transported bodies is an explicit premise. -/
namespace Fto.Construct23.SymmetricCornerFamily
open Fto Fto.Fibre Fto.Construct23.ExtendedCorner
open Fto.Construct23.WeakestMixedCorner
open Fto.Construct23.MixedCornerBank Fto.Construct23.PhysicalTipPairs

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem position_base_table : ∀ (r : Symmetry.Rotation)
    (c : Symmetry.Relabeling) (i : Site),
    24 ≤ i.val → 24 ≤ (Symmetry.pos (r,c) i).val := by decide +kernel

theorem position_base (a : Symmetry.Index) (i : Site) (h : 24 ≤ i.val) :
    24 ≤ (Symmetry.pos a i).val := position_base_table a.1 a.2 i h

theorem action_base (a : Symmetry.Index) {s t : State} (h : sameBase s t) :
    sameBase (Symmetry.act a s) (Symmetry.act a t) := by
  intro i hi
  exact congrArg (Symmetry.col a) (h _ (position_base a i hi))

theorem transport {s : State} (hs : legal s) {n : Nat} (hw : within s n)
    (a : Symmetry.Index) : legal (Symmetry.act a s) ∧ within (Symmetry.act a s) n :=
  ⟨(Fto.Construct23.SymmetryLegalTransfer.paired_transfer hs a n).1,
    Symmetry.expand (Symmetry.legal_labels hs) hw a⟩

/-- Distinguish transformed bodies once for each base and symmetry.
    The remaining corner choice is separated by the checked bank.
    The injection premise can be restricted to legal states. -/
theorem separated
    (bodyFree : ∀ i j a b,
      sameBase (Symmetry.act a (base i)) (Symmetry.act b (base j)) →
        (i,a) = (j,b))
 :
    Function.Injective (fun z : ((Fin 29 × Index) × Symmetry.Index) =>
      Symmetry.act z.2 (run (base z.1.1) (word z.1.2))) := by
  rintro ⟨⟨i,e⟩,a⟩ ⟨⟨j,f⟩,b⟩ eq
  change Symmetry.act a (run (base i) (word e)) =
    Symmetry.act b (run (base j) (word f)) at eq
  have e1 : sameBase (Symmetry.act a (run (base i) (word e)))
      (Symmetry.act a (base i)) :=
    action_base a (base_fixed _ _ (word_fixed e))
  have e2 : sameBase (Symmetry.act b (run (base j) (word f)))
      (Symmetry.act b (base j)) :=
    action_base b (base_fixed _ _ (word_fixed f))
  have h : sameBase (Symmetry.act a (base i)) (Symmetry.act b (base j)) :=
    fun p hp => (e1 p hp).symm.trans ((congrFun eq p).trans (e2 p hp))
  have ijab := bodyFree i j a b h
  have hi : i = j := congrArg Prod.fst ijab
  have ha : a = b := congrArg Prod.snd ijab
  subst j
  subst b
  have hs := legal_run (base_legal i) (word e)
  have ht := legal_run (base_legal i) (word f)
  have eq' := Fto.Construct23.SymmetryInverse.act_injective a _ _
    (Symmetry.legal_labels hs) (Symmetry.legal_labels ht) eq
  have ef : e = f := right_from_solved (base i) (base_legal i)
    word word_separate eq'
  subst f
  rfl

/-- Price the original word before applying a goal-preserving symmetry. -/
theorem family
    (bodyFree : ∀ i j a b,
      sameBase (Symmetry.act a (base i)) (Symmetry.act b (base j)) →
        (i,a) = (j,b))

    (zs : List ((Fin 29 × Index) × Symmetry.Index)) (hn : zs.Nodup)
    (cost : ∀ z ∈ zs, (row z.1.1).1.2.length + (word z.1.2).length ≤ 23) :
    ((zs.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2)))).Nodup ∧
      (zs.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2)))).length = zs.length) ∧
      ∀ s ∈ zs.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2))),
        legal s ∧ within s 23 := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images _ _ hn
    (separated bodyFree), by simp⟩, ?_⟩
  intro s hs
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hs
  have hw := weaken (covered (base_within z.1.1) (word z.1.2))
    (show (word z.1.2).length + (row z.1.1).1.2.length ≤ 23 by
      have := cost z hz
      omega)
  exact transport (legal_run (base_legal _) _) hw _

#print axioms action_base
#print axioms separated
#print axioms family
end Fto.Construct23.SymmetricCornerFamily
