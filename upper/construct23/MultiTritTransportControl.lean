import MultiTritSymmetry

/-! Two actual transported families from the native selection.
    This checks the physical-to-signature interface at nontrivial frames. -/
namespace Fto.Construct23.MultiTritTransportControl
open Fto Fto.Construct23.MultiTritSymmetry

def pick (i : Fin 2) : Symmetry.Index × Family :=
  if i.val = 0 then ((3,30), .inl 75) else ((8,38), .inl 75)

private theorem separate : Function.Injective
    (fun i => edgeImage (pick i).1 (signature (pick i).2)) := by
  have h : ∀ i j : Fin 2,
      edgeImage (pick i).1 (signature (pick i).2) 3 =
        edgeImage (pick j).1 (signature (pick j).2) 3 → i = j := by
    decide +kernel
  intro i j hij
  exact h i j (congrFun hij 3)

theorem distinct : Function.Injective (transported pick) :=
  selected_inj pick separate

theorem bounded (i : Fin 2 × Shell.Index) :
    legal (transported pick i) ∧ within (transported pick i) 23 :=
  transported_spec pick i

#print axioms distinct
#print axioms bounded
end Fto.Construct23.MultiTritTransportControl
