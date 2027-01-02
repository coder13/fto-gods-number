import GuardSliceWords
namespace Fto.Construct23.GuardFinalMoveControls
open Fto Fto.Construct23.GuardSliceWords
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec
open Fto.Construct23.GuardPatternTransfer

def u0 : List Move := [13, 2, 12, 10, 5]
def v0 : List Move := [8, 14, 8, 9, 0, 6, 8, 1, 8]
def m0 : Move := 3
def p0 : Slice := ⟨false, fun i => run solved u0 (slot false i)⟩
theorem side0 : sliceMatch p0 (run solved u0) := by
  intro i
  rfl
theorem guard0 : ∀ i : Fin 12,
    (p0).colors (idxWord (p0).side v0 (idx (p0).side m0 i)) =
      (p0).colors i := by
  decide +kernel
theorem bound0 :
    legal (run solved ((u0 ++ v0) ++ [m0])) ∧
    sliceMatch p0 (run solved ((u0 ++ v0) ++ [m0])) ∧
    within (run solved ((u0 ++ v0) ++ [m0])) 15 :=
  certificate_final p0 u0 v0 m0 15 side0 guard0 (by decide)

def u1 : List Move := [13, 2, 12, 10, 5]
def v1 : List Move := [0, 9, 0, 14, 8, 1, 0, 6, 0]
def m1 : Move := 11
def p1 : Slice := ⟨false, fun i => run solved u1 (slot false i)⟩
theorem side1 : sliceMatch p1 (run solved u1) := by
  intro i
  rfl
theorem guard1 : ∀ i : Fin 12,
    (p1).colors (idxWord (p1).side v1 (idx (p1).side m1 i)) =
      (p1).colors i := by
  decide +kernel
theorem bound1 :
    legal (run solved ((u1 ++ v1) ++ [m1])) ∧
    sliceMatch p1 (run solved ((u1 ++ v1) ++ [m1])) ∧
    within (run solved ((u1 ++ v1) ++ [m1])) 15 :=
  certificate_final p1 u1 v1 m1 15 side1 guard1 (by decide)

#print axioms bound0
#print axioms bound1
end Fto.Construct23.GuardFinalMoveControls
