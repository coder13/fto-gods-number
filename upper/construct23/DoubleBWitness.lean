import DoubleBScores
import AlternatingRecognition
import MultiRunRecognition

namespace Fto.Construct23.DoubleBWitness
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.DoubleBScores Fto.Construct23.AlternatingRecognition
open Fto.Construct23.AlternatingKernel Fto.Construct23.ArrivalUnion
open Fto.Construct23.DoubleBScoreData Fto.Construct23.FullBPhysical
noncomputable section

theorem witness (i : Fin 384) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    routeABA solved (DoubleBScores.image (i,z)) ((DoubleBScores.head i).length + d) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  let a := pairs.getD i.val (0,0)
  let v := aw a.1
  let w := (bw.getD a.2.val []).map bmove
  let x := u.map move
  have hv : ∀ m ∈ v, onA m := by
    intro m hm
    unfold v aw at hm
    split at hm
    · simp at hm
    · have h := List.mem_singleton.mp hm
      subst m
      exact ⟨_,rfl⟩
  have hw : ∀ m ∈ w, onB m := by
    intro m hm
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp hm
    exact bmove_onB _
  have hx : ∀ m ∈ x, onA m := by
    intro m hm
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp hm
    exact ⟨j,rfl⟩
  have hh : DoubleBScores.head i = v ++ w := rfl
  have eq : run (start DoubleBScores.head i) x = DoubleBScores.image (i,z) :=
    Algebra.sameRun (hc.trans (wordAt_spec z.1 z.2).2.1.symm)
      (he.trans (wordAt_spec z.1 z.2).2.2.symm) _
  refine ⟨v,w,x,hv,hw,hx,?_,?_⟩
  · rw [hh,List.length_append]
    have hx' : x.length = u.length := List.length_map ..
    omega
  · calc
      _ = run (run solved (v ++ w)) x := by rw [run_append]
      _ = _ := by rw [← hh]; exact eq

#print axioms witness

theorem key_certificate (i : Fin 384) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    Fto.Construct23.MultiRunRecognition.keys [false,true,false] solved
      (DoubleBScores.image (i,z)) ((DoubleBScores.head i).length + d) :=
  Fto.Construct23.MultiRunRecognition.aba_keys ⟨[],rfl⟩ (witness i z d hz)

#print axioms key_certificate
end
end Fto.Construct23.DoubleBWitness
