import RadiusNinePart0
import RadiusNinePart1
import RadiusNinePart2
import RadiusNinePart3
import RadiusNinePart4
import RadiusNinePart5
import RadiusNinePart6
import RadiusNinePart7
import RadiusNinePart8
import RadiusNinePart9
import RadiusNinePart10
import RadiusNinePart11
namespace Fto.Construct23.RadiusNineResult
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
open Fto.Construct23.RadiusNineCertificate Fto.Construct23.RadiusNineData
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
def rows : List Entry := (((S0.rows ++ (S1.rows ++ S2.rows)) ++ (S3.rows ++ (S4.rows ++ S5.rows))) ++ ((S6.rows ++ (S7.rows ++ S8.rows)) ++ (S9.rows ++ (S10.rows ++ S11.rows))))
theorem cover : Covers 0 11520 rows := (covers_join (covers_join (covers_join S0.covered (covers_join S1.covered S2.covered)) (covers_join S3.covered (covers_join S4.covered S5.covered))) (covers_join (covers_join S6.covered (covers_join S7.covered S8.covered)) (covers_join S9.covered (covers_join S10.covered S11.covered))))
theorem good : ∀ z ∈ rows, Good a₀ a₁ r₀ r₁ z := (good_join (good_join (good_join S0.valid (good_join S1.valid S2.valid)) (good_join S3.valid (good_join S4.valid S5.valid))) (good_join (good_join S6.valid (good_join S7.valid S8.valid)) (good_join S9.valid (good_join S10.valid S11.valid))))

theorem first (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a₀ w) 23 :=
  conclude r₀ r₁ h₀ h₁ (by decide) rows cover good w hw

theorem second (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a₁ w) 23 := by
  apply coveredAt r₁ h₁ 9 (by decide) (by decide) ?_ w hw
  intro c e hc
  have co := cover ⟨c.val,c.isLt⟩ e
  have ce : Fin.ofNat 11520 (0+c.val) = c := by
    apply Fin.ext
    simp
  rw [ce] at co
  rcases co with co | ⟨z,hz,hzc,hze⟩
  · rw [hc] at co
    contradiction
  obtain ⟨hx,he,hk,hl,h₀,h₁⟩ := good z hz
  exact ⟨z.x,z.k₁, (funext hx).trans (by rw [hzc]),
    he.trans hze,hl,funext h₁⟩

#print axioms first
#print axioms second
end Fto.Construct23.RadiusNineResult
