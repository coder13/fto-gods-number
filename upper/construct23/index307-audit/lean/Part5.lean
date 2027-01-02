import Fto.Model
namespace Fto.Construct23.Index307.Part5
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s2822 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050402070101030004000602040301070503050600
def w2822 : List Move := [1,8,10,0,4,3,5,9,13,10,0,11,8,6,1,8,11,4,2,1,5,1,10]
theorem receipt2822 : within s2822 23 := by
  refine ⟨w2822, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2822 w2822 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s2884 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020605070202040006050600030401030007050301
def w2884 : List Move := [14,8,11,7,4,3,1,11,5,9,12,7,6,5,12,3,6,4,3,9,11,15,11]
theorem receipt2884 : within s2884 23 := by
  refine ⟨w2884, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2884 w2884 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s3060 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000402070105060003020605070602040007050301
def w3060 : List Move := [1,12,2,1,12,5,9,0,9,0,6,0,5,7,0,13,2,7,13,2,4,0,13]
theorem receipt3060 : within s3060 23 := by
  refine ⟨w3060, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3060 w3060 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s3136 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010602040002070104050702060305060007050301
def w3136 : List Move := [4,10,15,11,13,11,15,14,4,15,8,3,8,14,4,15,3,9,6,0,14,3,15]
theorem receipt3136 : within s3136 23 := by
  refine ⟨w3136, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3136 w3136 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s3173 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020702060502040006050600030300040107050301
def w3173 : List Move := [1,15,6,11,15,8,14,11,12,6,5,4,15,13,7,14,15,1,4,15,13,7,11]
theorem receipt3173 : within s3173 23 := by
  refine ⟨w3173, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3173 w3173 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3297 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050400060200030506010300040402070107050301
def w3297 : List Move := [1,6,11,8,12,7,6,11,12,14,5,12,15,13,1,15,14,13,15,12,11,15,12]
theorem receipt3297 : within s3297 23 := by
  refine ⟨w3297, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3297 w3297 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt2822
end Fto.Construct23.Index307.Part5
