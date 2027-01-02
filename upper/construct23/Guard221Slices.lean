import Guard221Symmetry

namespace Fto.Construct23.Guard221Slices
open Fto.Construct23.Guard221Symmetry

def slices (i : Fin 32) : Slice :=
  let row := ([
    (false, ([39, 39, 40, 42, 43, 39, 40, 43, 42, 42, 43, 40] : List Nat)),
    (false, ([39, 39, 40, 43, 42, 39, 40, 42, 43, 43, 42, 40] : List Nat)),
    (false, ([39, 39, 40, 40, 42, 39, 43, 42, 40, 43, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 40, 43, 39, 42, 43, 40, 42, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 42, 42, 43, 43, 39, 40, 40, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 43, 43, 42, 42, 39, 40, 40, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 42, 42, 39, 40, 43, 43, 40, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 43, 43, 39, 40, 42, 42, 40, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 42, 43, 40, 42, 43, 39, 40, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 43, 42, 40, 43, 42, 39, 40, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 40, 42, 42, 43, 40, 39, 42, 43, 43] : List Nat)),
    (false, ([39, 39, 40, 40, 43, 43, 42, 40, 39, 43, 42, 42] : List Nat)),
    (false, ([39, 39, 40, 42, 42, 40, 39, 42, 43, 40, 43, 43] : List Nat)),
    (false, ([39, 39, 40, 43, 43, 40, 39, 43, 42, 40, 42, 42] : List Nat)),
    (false, ([39, 39, 40, 42, 43, 43, 39, 42, 40, 40, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 43, 42, 42, 39, 43, 40, 40, 42, 43] : List Nat)),
    (false, ([39, 40, 42, 39, 43, 42, 40, 39, 43, 42, 43, 40] : List Nat)),
    (false, ([39, 40, 43, 39, 42, 43, 40, 39, 42, 43, 42, 40] : List Nat)),
    (false, ([39, 39, 39, 40, 40, 42, 42, 40, 43, 43, 43, 42] : List Nat)),
    (false, ([39, 39, 39, 40, 40, 43, 43, 40, 42, 42, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 42, 40, 43, 39, 40, 43, 42, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 43, 40, 42, 39, 40, 42, 43, 43, 42] : List Nat)),
    (false, ([39, 39, 39, 40, 40, 42, 40, 43, 43, 43, 42, 42] : List Nat)),
    (false, ([39, 39, 39, 40, 40, 43, 40, 42, 42, 42, 43, 43] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 42, 43, 42, 43, 40, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 43, 42, 43, 42, 40, 42, 43] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 42, 40, 43, 42, 42, 43, 43] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 43, 40, 42, 43, 43, 42, 42] : List Nat)),
    (false, ([39, 39, 40, 42, 40, 42, 39, 43, 42, 43, 40, 43] : List Nat)),
    (false, ([39, 39, 40, 43, 40, 43, 39, 42, 43, 42, 40, 42] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 42, 42, 40, 43, 43, 43, 42] : List Nat)),
    (false, ([39, 39, 40, 39, 40, 43, 43, 40, 42, 42, 42, 43] : List Nat)),
  ] : List (Bool × List Nat)).getD i.val (false, [])
  ⟨row.1, fun j => row.2.getD j.val 0⟩

theorem upper_from_slices
    (solve : ∀ i s, Fto.legal s → sliceMatch (slices i) s → Fto.within s 21)
    (access : ∀ s, Fto.legal s → ∃ w : List Fto.Move, w.length ≤ 2 ∧
      ∃ a b : Fto.Symmetry.Index, ∃ i : Fin 32,
        sliceMatch (slices i) (Fto.Symmetry.act b (Fto.Symmetry.act a (Fto.run s w)))) :
    Fto.upper 23 := upper_of_transported_slices slices solve access

#print axioms upper_from_slices
end Fto.Construct23.Guard221Slices
