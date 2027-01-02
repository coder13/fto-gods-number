import SymmetryInverseData
namespace Fto.Construct23.SymmetryInverse
open Fto
set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem check0 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (0,c) (Symmetry.pos (inverseIndex (0,c)) i) = i ∧
    Symmetry.col (inverseIndex (0,c)) (Symmetry.col (0,c) i.val) = i.val := by
  decide +kernel

private theorem check1 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (1,c) (Symmetry.pos (inverseIndex (1,c)) i) = i ∧
    Symmetry.col (inverseIndex (1,c)) (Symmetry.col (1,c) i.val) = i.val := by
  decide +kernel

private theorem check2 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (2,c) (Symmetry.pos (inverseIndex (2,c)) i) = i ∧
    Symmetry.col (inverseIndex (2,c)) (Symmetry.col (2,c) i.val) = i.val := by
  decide +kernel

private theorem check3 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (3,c) (Symmetry.pos (inverseIndex (3,c)) i) = i ∧
    Symmetry.col (inverseIndex (3,c)) (Symmetry.col (3,c) i.val) = i.val := by
  decide +kernel

private theorem check4 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (4,c) (Symmetry.pos (inverseIndex (4,c)) i) = i ∧
    Symmetry.col (inverseIndex (4,c)) (Symmetry.col (4,c) i.val) = i.val := by
  decide +kernel

private theorem check5 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (5,c) (Symmetry.pos (inverseIndex (5,c)) i) = i ∧
    Symmetry.col (inverseIndex (5,c)) (Symmetry.col (5,c) i.val) = i.val := by
  decide +kernel

private theorem check6 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (6,c) (Symmetry.pos (inverseIndex (6,c)) i) = i ∧
    Symmetry.col (inverseIndex (6,c)) (Symmetry.col (6,c) i.val) = i.val := by
  decide +kernel

private theorem check7 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (7,c) (Symmetry.pos (inverseIndex (7,c)) i) = i ∧
    Symmetry.col (inverseIndex (7,c)) (Symmetry.col (7,c) i.val) = i.val := by
  decide +kernel

private theorem check8 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (8,c) (Symmetry.pos (inverseIndex (8,c)) i) = i ∧
    Symmetry.col (inverseIndex (8,c)) (Symmetry.col (8,c) i.val) = i.val := by
  decide +kernel

private theorem check9 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (9,c) (Symmetry.pos (inverseIndex (9,c)) i) = i ∧
    Symmetry.col (inverseIndex (9,c)) (Symmetry.col (9,c) i.val) = i.val := by
  decide +kernel

private theorem check10 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (10,c) (Symmetry.pos (inverseIndex (10,c)) i) = i ∧
    Symmetry.col (inverseIndex (10,c)) (Symmetry.col (10,c) i.val) = i.val := by
  decide +kernel

private theorem check11 : ∀ (c : Symmetry.Relabeling) (i : Site),
    Symmetry.pos (11,c) (Symmetry.pos (inverseIndex (11,c)) i) = i ∧
    Symmetry.col (inverseIndex (11,c)) (Symmetry.col (11,c) i.val) = i.val := by
  decide +kernel

theorem inverse_spec (a : Symmetry.Index) (i : Site) :
    Symmetry.pos a (Symmetry.pos (inverseIndex a) i) = i ∧
    Symmetry.col (inverseIndex a) (Symmetry.col a i.val) = i.val := by
  rcases a with ⟨r,c⟩
  have hr : r.val = 0 ∨ r.val = 1 ∨ r.val = 2 ∨ r.val = 3 ∨ r.val = 4 ∨ r.val = 5 ∨ r.val = 6 ∨ r.val = 7 ∨ r.val = 8 ∨ r.val = 9 ∨ r.val = 10 ∨ r.val = 11 := by
    have := r.isLt
    omega
  rcases hr with h | h | h | h | h | h | h | h | h | h | h | h
  · have e : r = 0 := Fin.ext h
    subst r
    exact check0 c i
  · have e : r = 1 := Fin.ext h
    subst r
    exact check1 c i
  · have e : r = 2 := Fin.ext h
    subst r
    exact check2 c i
  · have e : r = 3 := Fin.ext h
    subst r
    exact check3 c i
  · have e : r = 4 := Fin.ext h
    subst r
    exact check4 c i
  · have e : r = 5 := Fin.ext h
    subst r
    exact check5 c i
  · have e : r = 6 := Fin.ext h
    subst r
    exact check6 c i
  · have e : r = 7 := Fin.ext h
    subst r
    exact check7 c i
  · have e : r = 8 := Fin.ext h
    subst r
    exact check8 c i
  · have e : r = 9 := Fin.ext h
    subst r
    exact check9 c i
  · have e : r = 10 := Fin.ext h
    subst r
    exact check10 c i
  · have e : r = 11 := Fin.ext h
    subst r
    exact check11 c i

theorem undo_action (a : Symmetry.Index) (s : State) (hs : ∀ i, s i < 60) :
    Symmetry.act (inverseIndex a) (Symmetry.act a s) = s := by
  funext i
  change Symmetry.col (inverseIndex a)
    (Symmetry.col a (s (Symmetry.pos a (Symmetry.pos (inverseIndex a) i)))) = s i
  rw [(inverse_spec a i).1]
  exact (inverse_spec a ⟨s i,hs i⟩).2

theorem act_injective (a : Symmetry.Index) (s t : State)
    (hs : ∀ i, s i < 60) (ht : ∀ i, t i < 60)
    (h : Symmetry.act a s = Symmetry.act a t) : s = t := by
  exact (undo_action a s hs).symm.trans
    ((congrArg (Symmetry.act (inverseIndex a)) h).trans (undo_action a t ht))

#print axioms act_injective
end Fto.Construct23.SymmetryInverse
