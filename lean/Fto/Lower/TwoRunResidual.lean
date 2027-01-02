import Std
namespace Fto.Lower.TwoRunResidual

variable {L R X U V : Type} (f : L → R → X) (left : L → U) (right : R → V)
  (a : X → U) (b : X → V)

def tied {I J : Type} (g : I → J) (x : I) : Prop := ∃ y, x ≠ y ∧ g x = g y

-- The cost test need not factor. Ties may be computed on the larger
-- rectangular domain, then exact membership checked only at collisions.
theorem selfCollision
    (ha : ∀ i j, a (f i j) = left i) (hb : ∀ i j, b (f i j) = right j)
    (lc : ∀ i j k, f i j = f i k → j = k)
    (rc : ∀ i j k, f i k = f j k → i = j)
    {i i' : L} {j j' : R} (h : f i j = f i' j') (hne : (i,j) ≠ (i',j')) :
    tied left i ∧ tied right j := by
  constructor
  · refine ⟨i', ?_, by rw [← ha i j, h, ha]⟩
    intro e
    subst i'
    exact hne (congrArg (fun x => (i,x)) (lc i j j' h))
  · refine ⟨j', ?_, by rw [← hb i j, h, hb]⟩
    intro e
    subst j'
    exact hne (congrArg (fun x => (x,j)) (rc i i' j h))

theorem crossCollision {L' R' : Type} (g : L' → R' → X)
    (left' : L' → U) (right' : R' → V)
    (ha : ∀ i j, a (f i j) = left i) (hb : ∀ i j, b (f i j) = right j)
    (hc : ∀ i j, a (g i j) = left' i) (hd : ∀ i j, b (g i j) = right' j)
    {i : L} {j : R} {k : L'} {l : R'} (h : f i j = g k l) :
    left i = left' k ∧ right j = right' l := by
  exact ⟨by rw [← ha i j, h, hc], by rw [← hb i j, h, hd]⟩
#print axioms selfCollision
#print axioms crossCollision
end Fto.Lower.TwoRunResidual
