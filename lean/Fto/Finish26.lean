import Fto.NonzeroKeys
import Fto.Tail23

namespace Fto.Physical.KeyBatch.Finish26
open Algebra Coverage Projection

/-- Only the two ranges of nonzero rings are used. Both may take
23 moves. The ten-move entrance argument has its own finish checks. -/
structure Keys : Prop where
  first : ∀ x : Entry, shortKey x → LongFamily.solves23 x
  second : ∀ x : Entry, NonzeroKeys.longKey x → LongFamily.solves23 x

theorem keys {extra : List Entry}
    (doneExtra : ∀ x ∈ extra, LongFamily.solves23 x)
    (tails : Tail23.Tails extra) (rest : Tail23.Remaining extra)
    (long : NonzeroKeys.Remaining) : Keys :=
  ⟨Tail23.close extra doneExtra tails rest, NonzeroKeys.close long⟩

private theorem representative23 (cert : Keys)
    {j e} (hj : j ≠ 0) (he : representative j e = e)
    {x t : State} (hx : legal x) (ho : Orbit.From (· = x) t)
    (ht : matchesTemplate j e t) : within x 23 := by
  have small := (OneSide.normalizeFor (fun _ => False) hx (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (ringSym j e))
  have shift : shiftedRings (ringState (ringId j e)) (Symmetry.act (ringSym j e) t)
      (ringDiff j e) := by
    intro r g i
    obtain ⟨hp,hq⟩ := (normalized j e he).2 r g i
    rw [← hq]
    exact congrArg _ ((template_iff ..).mp ht _ hp).symm
  obtain ⟨b,hb,hc,hr,a,_,_,ha⟩ := strip (toFrame ⟨x,hx,moved⟩) shift
  apply RawOrbit.undo hx moved
  have key : baseKey (ringId j e) b := ⟨hb,hc,hr⟩
  rw [← ha, ← decodeKey key]
  have both := (Family.partitionLabels j).1
  rw [decide_eq_true hj, Bool.or_eq_true] at both
  rcases both with left | right
  · exact cert.first (ringId j e,bColours b)
      ⟨(Family.correspondence .eleven j e he).trans left,balancedB hb⟩ a
  · exact cert.second (ringId j e,bColours b)
      ⟨(Family.correspondence .fifteen j e he).trans right,balancedB hb⟩ a

theorem base (cert : Keys) (j : Label) (hj : j ≠ 0) (b : Side) (x : State)
    (hx : legal x) (h : canon (b,x) = target j) : within x 23 := by
  obtain ⟨t,e,ho,ht⟩ := toTemplate hx h
  by_cases hd : representative j e = e
  · exact representative23 cert hj hd hx ho ht
  have small := (OneSide.normalizeFor (fun _ => False) hx (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (toRepresentative j e))
  apply representative23 cert hj (verified j e).1 hx moved
  apply (template_iff ..).mpr
  intro i hi
  obtain ⟨hp,hq⟩ := (verified j e).2 hd i hi
  rw [← hq]
  exact congrArg _ ((template_iff ..).mp ht _ hp)

end Fto.Physical.KeyBatch.Finish26
