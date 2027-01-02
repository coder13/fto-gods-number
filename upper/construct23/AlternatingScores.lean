import AlternatingScoreData
import VariablePricedScores
import AlternatingKernel

/-! A concrete A-short / B-one / A-full family. The conserved A scores
    separate its anchors even after the final full A action. -/
namespace Fto.Construct23.AlternatingScores
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.VariableCheckerAnchor Fto.Construct23.FullBPhysical
open Fto.Construct23.VariableCheckerScores8 Fto.Construct23.VariablePricedScores
open Fto.Construct23.AlternatingScoreData Fto.Construct23.ArrivalUnion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def headWord (i : Fin 158) : List Move :=
  let z := pairs.getD i.val (0,0)
  (tritWord z.1).map move ++ [bmove z.2]

def start (i : Fin 158) : State := run solved (headWord i)

private theorem pairs_length : pairs.length = 158 := by decide +kernel

private theorem head_cost : ∀ i : Fin 158, (headWord i).length ≤ 4 := by
  decide +kernel

private theorem start_cost (i : Fin 158) : legal (start i) ∧ within (start i) 4 := by
  refine ⟨⟨headWord i,rfl⟩,back (headWord i),?_,?_⟩
  · rw [back_length]
    exact head_cost i
  · rw [start,ArrivalUnion.undo]
    exact solved_goal

private theorem sig_nodup :
    (((List.finRange 158).map (fun i => code (start i))) ++
      Fto.Construct23.VariableCheckerScores8Data.codes).Nodup := by
  decide +kernel

private theorem prior_link : ∀ i : Fin 105,
    code (run solved (prefixWord i)) =
      Fto.Construct23.VariableCheckerScores8Data.codes.getD i.val 0 := by
  decide +kernel

private theorem sig_inj : Function.Injective (fun i : Fin 158 => code (start i)) := by
  intro i j h
  have hn := (List.nodup_append.mp sig_nodup).1
  have hi : i.val < ((List.finRange 158).map (fun i => code (start i))).length := by simp
  have hj : j.val < ((List.finRange 158).map (fun i => code (start i))).length := by simp
  have he : ((List.finRange 158).map (fun i => code (start i)))[i.val] =
      ((List.finRange 158).map (fun i => code (start i)))[j.val] := by
    simpa using h
  exact Fin.ext ((hn.getElem_inj).mp he)

private theorem sig_new (i : Fin 158) (j : Fin 105) :
    code (start i) ≠ code (run solved (prefixWord j)) := by
  intro h
  have hn := (List.nodup_append.mp sig_nodup).2.2
  have hlen : Fto.Construct23.VariableCheckerScores8Data.codes.length = 105 := by
    decide +kernel
  have hj : j.val < Fto.Construct23.VariableCheckerScores8Data.codes.length := by
    rw [hlen]
    exact j.isLt
  have hm : code (run solved (prefixWord j)) ∈
      Fto.Construct23.VariableCheckerScores8Data.codes := by
    rw [prior_link]
    simpa only [List.getD, List.getElem?_eq_getElem hj, Option.getD_some] using
      (List.getElem_mem (l := Fto.Construct23.VariableCheckerScores8Data.codes) hj)
  exact hn _ (List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩) _ hm h

noncomputable def image (z : Fin 158 × (Shell.Index × Edge)) : State :=
  run (start z.1) ((wordAt z.2.1 z.2.2).map move)

theorem image_priced (z : Fin 158 × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) (11 + (headWord z.1).length) := by
  have h := Fto.Construct23.AlternatingKernel.point_cost headWord z.1 z.2 11
    ⟨wordAt z.2.1 z.2.2,(wordAt_spec _ _).1,(wordAt_spec _ _).2.1,
      (wordAt_spec _ _).2.2⟩
  exact ⟨h.1, weaken h.2 (by omega)⟩

theorem image_spec (z : Fin 158 × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) 15 :=
  ⟨(image_priced z).1, weaken (image_priced z).2 (by have := head_cost z.1; omega)⟩

/-- A shorter labelled A key replaces the eleven-turn tail on the same
    physical anchor. Its cost is charged separately from the head. -/
theorem image_key_cost (i : Fin 158) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    within (image (i,z)) ((headWord i).length + d) :=
  (Fto.Construct23.AlternatingKernel.point_cost headWord i z d hz).2

theorem cheap_count :
    ((List.finRange 158).filter (fun i => (headWord i).length ≤ 3)).length = 94 := by
  decide +kernel

theorem cheap_bound (z : Fin 158 × (Shell.Index × Edge))
    (h : (headWord z.1).length ≤ 3) : within (image z) 14 :=
  weaken (image_priced z).2 (by omega)

theorem image_injective : Function.Injective image :=
  Fto.Construct23.AlternatingKernel.point_injective headWord sig_inj

/-- Disjoint from the earlier A-full family on 105 short anchors. -/
theorem disjoint_prior (z : Fin 158 × (Shell.Index × Edge))
    (y : Fin 105 × (Shell.Index × Edge)) :
    image z ≠ Fto.Construct23.VariableCheckerScores8.image y := by
  intro h
  apply sig_new z.1 y.1
  have hh := congrArg code h
  change code (run (start z.1) ((wordAt z.2.1 z.2.2).map move)) =
    code (run (run solved (prefixWord y.1)) ((wordAt y.2.1 y.2.2).map move)) at hh
  simpa only [code_word] using hh

theorem count : 158 * (11520 * 81) = 147432960 := by decide

#print axioms image_spec
#print axioms image_priced
#print axioms image_key_cost
#print axioms cheap_bound
#print axioms image_injective
#print axioms disjoint_prior
end Fto.Construct23.AlternatingScores
