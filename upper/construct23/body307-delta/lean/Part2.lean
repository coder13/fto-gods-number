import Fto.Model
namespace Fto.Construct23.BankDelta307.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s9837 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050300040102040006020701040305060007020605
def w9837 : List Move := [1,7,8,1,8,1,4,9,10,4,8,11,5,8,3,13,1,13,11,13,0,14,10]
theorem receipt9837 : within s9837 23 := by
  refine ⟨w9837, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9837 w9837 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s11151 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050600030502070104000401030400060203010705
def w11151 : List Move := [1,7,10,5,1,11,8,9,13,3,14,3,1,10,12,10,1,2,0,5,11,13,9]
theorem receipt11151 : within s11151 23 := by
  refine ⟨w11151, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s11151 w11151 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt9837
end Fto.Construct23.BankDelta307.Part2
