import Fto.DeepLayout
import Fto.Frames
import Fto.DeepShort

namespace Fto.Physical.DeepUniform.CornerSpan
open Algebra Uniform SingleSide Refinement
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192

def fixedPerm (j : Fin 960) : Perm :=
  ⟨forward j,fixed j,fun i => (fixedOK j i).1,fun i => (fixedOK j i).2⟩

def action (r : Fin 12) : Action :=
  ⟨⟨rot r,rot (back r),fun i => (rotationOK r i).1,fun i => (rotationOK r i).2⟩,
    paint r,paint (back r),fun i => (colourOK r i).1,fun i => (colourOK r i).2⟩

theorem compose (r s : Fin 12) (x : Colours) :
    (action r).apply ((action s).apply x) = (action (join r s)).apply x := by
  funext i
  change paint r (paint s (x (rot s (rot r i)))) = paint (join r s) (x (rot (join r s) i))
  rw [productPos,productColour]

theorem identity (x : Colours) : (action 0).apply x = x := by
  funext i
  have a : ∀ i, rot 0 i = i := by decide +kernel
  have b : ∀ n : Fin 44, paint 0 n.val = n.val := by decide +kernel
  change paint 0 (x (rot 0 i)) = x i
  rw [a]
  by_cases h : x i < 44
  · exact b ⟨_,h⟩
  · simp [paint,h]

/-- Deduplication here specifies a set. It is never evaluated on the
large input by the kernel. A supplied list can use any order. -/
private theorem finiteSet (xs : List Colours) :
    ∃ ys : List Colours, ys.Nodup ∧ ∀ y, y ∈ ys ↔ y ∈ xs := by
  classical
  induction xs with
  | nil => exact ⟨[],by simp⟩
  | cons x xs ih =>
    obtain ⟨ys,nd,same⟩ := ih
    by_cases h : x ∈ ys
    · refine ⟨ys,nd,fun y => ?_⟩
      rw [List.mem_cons,← same]
      exact ⟨Or.inr,fun hy => hy.elim (fun e => e.symm ▸ h) id⟩
    · exact ⟨x::ys,List.nodup_cons.mpr ⟨h,nd⟩,fun y => by simp only [List.mem_cons,same]⟩

def orbit (xs : List Colours) :=
  xs.flatMap fun x => (List.finRange 12).map fun r => (action r).apply x

private theorem member {xs : List Colours} {y : Colours} :
    y ∈ orbit xs ↔ ∃ x ∈ xs, ∃ r, (action r).apply x = y := by
  simp [orbit]

/-- Retaining entire rotation orbits makes the closure test independent
of the size of the failure list. -/
noncomputable def table (xs : List Colours) : Table := by
  classical
  let ys := Classical.choose (finiteSet (orbit xs))
  have spec := Classical.choose_spec (finiteSet (orbit xs))
  refine ⟨ys,spec.1,fun x => decide (x ∈ ys),fun _ h => decide_eq_true h,
    fixedPerm,action,?_,inverse,fun c => ⟨column c,frame c,rfl⟩⟩
  intro r y hy
  obtain ⟨x,hx,s,rfl⟩ := member.mp ((spec.2 y).mp hy)
  exact (spec.2 _).mpr (member.mpr ⟨x,hx,join r s,(compose r s x).symm⟩)

theorem listed {xs : List Colours} {y : Colours} :
    y ∈ (table xs).failures ↔ ∃ x ∈ xs, ∃ r, (action r).apply x = y :=
  ((Classical.choose_spec (finiteSet (orbit xs))).2 y).trans member

theorem contains {xs : List Colours} {y : Colours} (h : y ∈ xs) :
    y ∈ (table xs).failures := listed.mpr ⟨y,h,0,identity y⟩

theorem decode (xs : List Colours) (u : State) : Decodes u (table xs) (start u) :=
  decodes (fun c => ⟨c,complete c⟩) Frames.legalFrame u

theorem scatter {xs : List Colours} {rows : Rows}
    (mark : ∀ x ∈ xs, ∀ r j, (rows (Transposed.wordOf j)
      ((action r).apply x ∘ forward j)).toNat.testBit (j.val % 32) = true) :
    Scatter (table xs) rows := by
  intro j y hy
  obtain ⟨x,hx,r,rfl⟩ := listed.mp hy
  exact mark x hx r j

theorem short32 {xs : List Colours} {p : Plan} {u : State}
    {norm : Normalizers} {rows : Rows}
    (cert : Uniform.Covers (table xs) norm)
    (routes : DeepShort.Routes (table xs) p (start u) norm)
    (mark : Scatter (table xs) rows)
    (zero : ∀ j z, z ∈ (table xs).failures →
      live p rows j (z ∘ forward j) = false) : Fibre32 u :=
  DeepShort.empty32 (decode xs u) cert routes mark zero

end Fto.Physical.DeepUniform.CornerSpan
