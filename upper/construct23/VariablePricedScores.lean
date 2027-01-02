import VariableCheckerScores8
import VariablePricedChecker

/-! A variable-price instance: 105 separated anchors and all 81
    checkerboard trits, using the actual length of each trit word. -/
namespace Fto.Construct23.VariablePricedScores
open Fto Fto.Algebra Fto.Construct23.VariableCheckerAnchor
open Fto.Construct23.VariableCheckerScores8 Fto.Construct23.ArrivalUnion

def tritWord (e : Edge) : List Shift :=
  (List.finRange 4).filterMap fun f =>
    let n := e.val / 3^f.val % 3
    if n = 0 then none else some (Fin.ofNat 8 (f.val + 4*(n-1)))

theorem trit_spec : ∀ e : Edge, eWord (tritWord e) = e ∧
    (tritWord e).length ≤ 4 := by
  decide +kernel

noncomputable def image (z : Fin 105 × Edge) : State :=
  run (anchor z.1).val ((tritWord z.2).map move)

theorem image_injective : Function.Injective image := by
  rintro ⟨i,e⟩ ⟨j,f⟩ h
  have hij : i = j := by
    apply anchor_separate
    have hh := congrArg code h
    change code (run (anchor i).val ((tritWord e).map move)) =
      code (run (anchor j).val ((tritWord f).map move)) at hh
    simpa only [code_word] using hh
  subst j
  have hh := (Fto.Construct23.BOrbitKey.legal_key (anchor i).property.1).1 h
  have hef : e = f := (trit_spec e).1.symm.trans (hh.2.trans (trit_spec f).1)
  exact Prod.ext rfl hef

theorem image_spec (z : Fin 105 × Edge) :
    legal (image z) ∧ within (image z) (2 + (tritWord z.2).length) := by
  let w := (tritWord z.2).map move
  have hl := legal_run (anchor z.1).property.1 w
  obtain ⟨v,hv,hg⟩ := (anchor z.1).property.2
  refine ⟨hl,back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    have hw : w.length = (tritWord z.2).length := List.length_map ..
    omega
  · change goal (run (run (anchor z.1).val w) (back w ++ v))
    rw [run_append, ArrivalUnion.undo]
    exact hg

theorem image_within_six (z : Fin 105 × Edge) :
    legal (image z) ∧ within (image z) 6 :=
  ⟨(image_spec z).1, weaken (image_spec z).2 (by have := (trit_spec z.2).2; omega)⟩

theorem index_count : 105 * 81 = 8505 := by decide

#print axioms trit_spec
#print axioms image_injective
#print axioms image_within_six
end Fto.Construct23.VariablePricedScores
