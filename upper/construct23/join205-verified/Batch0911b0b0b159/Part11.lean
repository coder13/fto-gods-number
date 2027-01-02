import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part11
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s429 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18060003050605070202040006020701040705030104010300
def w429 : List Move := [6,5,10,9,5,2,12,8,2,8,7,10,0,1,10,13,11,0,14,0,4,0,1]
theorem receipt429 : within s429 23 := by
  refine ⟨w429, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s429 w429 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s430 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18040006020402070105030107000305060702060504010300
def w430 : List Move := [2,12,10,5,11,5,0,1,8,4,10,9,13,11,5,9,8,13,15,12,5,10,8]
theorem receipt430 : within s430 23 := by
  refine ⟨w430, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s430 w430 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s432 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18070503010602040000040103020701040605070203050600
def w432 : List Move := [11,2,9,8,13,0,10,9,3,0,6,0,13,2,4,10,15,13,8,13,2,5,3]
theorem receipt432 : within s432 23 := by
  refine ⟨w432, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s432 w432 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s433 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18060507020602040002070104010300040705030106000305
def w433 : List Move := [5,14,9,0,15,2,9,0,10,0,4,10,0,5,11,0,15,14,10,8,2,1,13]
theorem receipt433 : within s433 23 := by
  refine ⟨w433, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s433 w433 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s440 : State := readSite 0x2828282a27272925252b272b2a2a2b2629262424292425261c21201d1b22191e231f1a18040006020605070200040103010705030305060004020701
def w440 : List Move := [9,5,15,9,13,9,11,13,0,13,6,1,10,13,0,1,10,12,9,6,2,7]
theorem receipt440 : within s440 23 := by
  refine ⟨w440, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s440 w440 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
#print axioms receipt429
end Fto.Construct23.Batch0911b0b0b159.Part11
