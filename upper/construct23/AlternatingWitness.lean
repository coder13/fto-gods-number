import AlternatingRecognition
import AlternatingScores

/-! Instantiate three-run recognition on the certified alternating family. -/
namespace Fto.Construct23.AlternatingWitness
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.AlternatingRecognition Fto.Construct23.AlternatingScores
open Fto.Construct23.AlternatingScoreData Fto.Construct23.VariablePricedScores
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion

noncomputable section

/-- The route retains the physical head, the intervening B turn and the
    individually priced final A action. -/
theorem witness (i : Fin 158) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    routeABA solved (image (i,z)) ((headWord i).length + d) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  let a := pairs.getD i.val (0,0)
  let v := (tritWord a.1).map move
  let w := u.map move
  have hv : ∀ m ∈ v, onA m := by
    intro m hm
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp hm
    exact ⟨j,rfl⟩
  have hw : ∀ m ∈ w, onA m := by
    intro m hm
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp hm
    exact ⟨j,rfl⟩
  have eq : run (start i) w = image (i,z) :=
    Algebra.sameRun (hc.trans (wordAt_spec z.1 z.2).2.1.symm)
      (he.trans (wordAt_spec z.1 z.2).2.2.symm) _
  refine ⟨v,[bmove a.2],w,hv,?_,hw,?_,?_⟩
  · intro m hm
    have : m = bmove a.2 := List.mem_singleton.mp hm
    subst m
    exact bmove_onB _
  · have hw' : w.length = u.length := List.length_map ..
    have hh : (headWord i).length = v.length + 1 := by
      simp only [headWord, List.length_append, List.length_singleton, v, a]
    simp only [List.length_singleton]
    omega
  · change run (run (run solved v) [bmove a.2]) w = image (i,z)
    have hh : run (run solved v) [bmove a.2] = start i := by
      change run (run solved v) [bmove a.2] = run solved (headWord i)
      rw [← run_append]
      rfl
    rw [hh,eq]

theorem full_tail (i : Fin 158) (z : Shell.Index × Edge) :
    routeABA solved (image (i,z)) 15 := by
  have hz : Fto.Construct23.BOrbitForest.shortKey 11 z :=
    ⟨wordAt z.1 z.2,(wordAt_spec _ _).1,(wordAt_spec _ _).2.1,(wordAt_spec _ _).2.2⟩
  obtain ⟨u,v,w,hu,hv,hw,hk,he⟩ := witness i z 11 hz
  have hl : ∀ j : Fin 158, (headWord j).length ≤ 4 := by decide +kernel
  exact ⟨u,v,w,hu,hv,hw,by have := hl i; omega,he⟩

/-! `route_iff` can now certify these endpoints using the three key prices.
    This family does not cover a full named slice. -/
#print axioms witness
#print axioms full_tail
end
end Fto.Construct23.AlternatingWitness
