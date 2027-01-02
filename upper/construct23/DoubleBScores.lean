import DoubleBScoreData
import AlternatingScores

/-! A-one / B-two / A-full. The finite heads are selected by conserved
    physical score and checked against both preceding A-tail families. -/
namespace Fto.Construct23.DoubleBScores
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.VariableCheckerScores8 Fto.Construct23.AlternatingKernel
open Fto.Construct23.DoubleBScoreData Fto.Construct23.ArrivalUnion
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def aw (a : Fin 9) : List Move :=
  if a.val = 0 then [] else [move (Fin.ofNat 8 (a.val-1))]

def bw : List (List Shift) := [[]] ++ ((List.finRange 8).map fun m => [m]) ++
  ((List.finRange 8).flatMap fun m => (List.finRange 8).map fun n => [m,n])

def head (i : Fin 384) : List Move :=
  let z := pairs.getD i.val (0,0)
  aw z.1 ++ (bw.getD z.2.val []).map bmove

private theorem head_cost : ∀ i : Fin 384, (head i).length ≤ 3 := by
  decide +kernel

private def fresh : List Nat := (List.finRange 384).map fun i => code (start head i)
private def old : List Nat :=
  ((List.finRange 158).map fun i => code (Fto.Construct23.AlternatingScores.start i)) ++
  ((List.finRange 105).map fun i => code (run solved (prefixWord i)))

private theorem fresh_link : fresh = codes := by decide +kernel
private theorem old_link : old = priorCodes := by decide +kernel
private theorem fresh_old_nodup : (fresh ++ old).Nodup := by
  rw [fresh_link,old_link]
  decide +kernel

private theorem score_injective : Function.Injective (fun i => code (start head i)) := by
  intro i j h
  have hn := (List.nodup_append.mp fresh_old_nodup).1
  have hi : i.val < fresh.length := by simp [fresh]
  have hj : j.val < fresh.length := by simp [fresh]
  have he : fresh[i.val] = fresh[j.val] := by simpa [fresh] using h
  exact Fin.ext ((hn.getElem_inj).mp he)

noncomputable def image := point head

theorem image_injective : Function.Injective image :=
  point_injective head score_injective

theorem image_key_cost (i : Fin 384) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (image (i,z)) ∧ within (image (i,z)) ((head i).length + d) :=
  point_cost head i z d hz

theorem image_bound (z : Fin 384 × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) 14 := by
  have hz : Fto.Construct23.BOrbitForest.shortKey 11 z.2 :=
    ⟨Fto.Construct23.FullBPhysical.wordAt z.2.1 z.2.2,
      (Fto.Construct23.FullBPhysical.wordAt_spec _ _).1,
      (Fto.Construct23.FullBPhysical.wordAt_spec _ _).2.1,
      (Fto.Construct23.FullBPhysical.wordAt_spec _ _).2.2⟩
  have h := point_cost head z.1 z.2 11 hz
  exact ⟨h.1,weaken h.2 (by have := head_cost z.1; omega)⟩

theorem disjoint_old (z : Fin 384 × (Shell.Index × Edge))
    (y : Fin 158 × (Shell.Index × Edge)) :
    image z ≠ Fto.Construct23.AlternatingScores.image y := by
  intro h
  have hn := (List.nodup_append.mp fresh_old_nodup).2.2
  have hh := congrArg code h
  change code (run (start head z.1)
    ((Fto.Construct23.FullBPhysical.wordAt z.2.1 z.2.2).map move)) =
    code (run (Fto.Construct23.AlternatingScores.start y.1)
      ((Fto.Construct23.FullBPhysical.wordAt y.2.1 y.2.2).map move)) at hh
  simp only [code_word] at hh
  apply hn (code (start head z.1))
    (List.mem_map.mpr ⟨z.1,List.mem_finRange _,rfl⟩)
    (code (Fto.Construct23.AlternatingScores.start y.1))
  · exact List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨y.1,List.mem_finRange _,rfl⟩))
  · exact hh

theorem disjoint_prior (z : Fin 384 × (Shell.Index × Edge))
    (y : Fin 105 × (Shell.Index × Edge)) :
    image z ≠ Fto.Construct23.VariableCheckerScores8.image y := by
  intro h
  have hn := (List.nodup_append.mp fresh_old_nodup).2.2
  have hh := congrArg code h
  change code (run (start head z.1)
    ((Fto.Construct23.FullBPhysical.wordAt z.2.1 z.2.2).map move)) =
    code (run (run solved (prefixWord y.1))
      ((Fto.Construct23.FullBPhysical.wordAt y.2.1 y.2.2).map move)) at hh
  simp only [code_word] at hh
  apply hn (code (start head z.1))
    (List.mem_map.mpr ⟨z.1,List.mem_finRange _,rfl⟩)
    (code (run solved (prefixWord y.1)))
  · exact List.mem_append.mpr (Or.inr (List.mem_map.mpr ⟨y.1,List.mem_finRange _,rfl⟩))
  · exact hh

theorem count : 384 * (11520 * 81) = 358318080 := by decide

#print axioms image_injective
#print axioms image_key_cost
#print axioms image_bound
#print axioms disjoint_old
#print axioms disjoint_prior
end Fto.Construct23.DoubleBScores
