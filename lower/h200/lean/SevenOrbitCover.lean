import TwoEntryBody0
import TwoEntryBody1
import TwoEntryBody3
import TwoEntryBody5
import TwoEntryBody16
import TwoEntryBody22
import TwoEntryBody24
import Fto.Lower.TargetSlackSym

/-! The union of all symmetry images of the seven checked body ledgers.
Source modules are extracted from the frozen compressed certificates. -/
namespace Fto.Lower.SevenOrbitCover
open Fto

def base (k : Fin 7) : State :=
  if k.val = 0 then Fto.Examples.TwoEntryBody0.base
  else if k.val = 1 then Fto.Examples.TwoEntryBody1.base
  else if k.val = 2 then Fto.Examples.TwoEntryBody3.base
  else if k.val = 3 then Fto.Examples.TwoEntryBody5.base
  else if k.val = 4 then Fto.Examples.TwoEntryBody16.base
  else if k.val = 5 then Fto.Examples.TwoEntryBody22.base
  else Fto.Examples.TwoEntryBody24.base

theorem source (k : Fin 7) (i : Fin 11520) :
    within (Fibre.join (base k) (Fibre.corner i)) 23 := by
  have cases : k.val = 0 ∨ k.val = 1 ∨ k.val = 2 ∨ k.val = 3 ∨
      k.val = 4 ∨ k.val = 5 ∨ k.val = 6 := by have := k.isLt; omega
  rcases cases with h|h|h|h|h|h|h
  · have e : k = 0 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody0.all_corners i
  · have e : k = 1 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody1.all_corners i
  · have e : k = 2 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody3.all_corners i
  · have e : k = 3 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody5.all_corners i
  · have e : k = 4 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody16.all_corners i
  · have e : k = 5 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody22.all_corners i
  · have e : k = 6 := Fin.ext h
    subst k
    exact Fto.Examples.TwoEntryBody24.all_corners i

/-- Every image of a checked source state has a 23-turn solution. -/
theorem image (k : Fin 7) (i : Fin 11520) (a : Symmetry.Index) :
    within (Symmetry.act a (Fibre.join (base k) (Fibre.corner i))) 23 := by
  have h := source k i
  exact Symmetry.expand (TargetSlack.withinBounded h) h a

theorem union {s : State}
    (h : ∃ (k : Fin 7) (i : Fin 11520) (a : Symmetry.Index),
      s = Symmetry.act a (Fibre.join (base k) (Fibre.corner i))) : within s 23 := by
  obtain ⟨k,i,a,rfl⟩ := h
  exact image k i a

end Fto.Lower.SevenOrbitCover
#print axioms Fto.Lower.SevenOrbitCover.union
