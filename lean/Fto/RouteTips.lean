import Fto.RouteData

namespace Fto.Physical.RouteTips
open Algebra Projection Coverage Uniform Refinement DeepUniform RouteAction RouteData KeyBatch

def Positions (s : Labels) (f : Fin 12 → Fin 24 → Gather) : Prop := ∀ r w i,
  Symmetry.pos (r,s.rel w) (tipSite 0 i) = tipSite 0 (f r w i) ∧
  Symmetry.pos (r,s.rel w) (tipSite 1 i) = tipSite 1 (other (s.mirror w) (f r w i)) ∧
  Symmetry.pos (r,s.rel w) (tipSite 2 i) = tipSite 2 (f r w i)

def pc (a : List Move) : Gather := fun i => a.foldr corner i

theorem corners (a : List Move) (i : Tip) :
    pull a (tipSite 0 i) = tipSite 0 (pc a i) ∧
    pull a (tipSite 1 i) = tipSite 1 (pc a i) := by
  induction a with
  | nil => exact ⟨rfl,rfl⟩
  | cons m a ih =>
    change src m (pull a (tipSite 0 i)) = _ ∧ src m (pull a (tipSite 1 i)) = _
    rw [ih.1,ih.2]
    exact ⟨(keySource m _).1,(keySource m _).2.1⟩

theorem pc_flip (a : List Move) (i : Tip) :
    pc a (Algebra.flip i) = Algebra.flip (pc a i) := by
  induction a with
  | nil => rfl
  | cons m a ih =>
    change corner m (pc a (Algebra.flip i)) = Algebra.flip (corner m (pc a i))
    rw [ih,flip_corner]

theorem pc_other (a : List Move) (b : Bool) (i : Tip) :
    pc a (other b i) = other b (pc a i) := by
  cases b
  · rfl
  · exact pc_flip a i

/-- Only the B-centre relation depends on the route. -/
def tips {s : Labels} {f : Fin 12 → Fin 24 → Gather}
    (hs : s.Valid) (hf : Positions s f) (q : Route)
    (hb : ∀ i, pull q.word (tipSite 2 i) = tipSite 2 (q.d (pc q.word i)))
    (r : Fin 12) (w : Fin 24) :
    Tips q (r,s.rel w) (Labels.perm hs w) := by
  refine ⟨pc q.word ∘ f r w,s.mirror w,?_,fun j => (hs w j).2.2⟩
  intro i
  obtain ⟨h0,h1,h2⟩ := hf r w i
  unfold source
  rw [h0,h1,h2,(corners q.word _).1,(corners q.word _).2,pc_other,hb]
  exact ⟨rfl,rfl,rfl⟩

end Fto.Physical.RouteTips
