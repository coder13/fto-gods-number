import Fto.Model
namespace Fto.Construct23.Lift78.Part5
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s165 : State := readSite 0x2b2b272a2a2829252528282a272b272625262926242429241d232021221f1e1c1a1b1918060003050701040200040103020605070301070506020400
def w165 : List Move := [10,7,8,9,2,6,13,1,0,13,8,3,10,1,4,2,13,0,4,10,0,2,8]
theorem receipt165 : within s165 23 := by
  refine ⟨w165, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s165 w165 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s172 : State := readSite 0x282b2b272a2a2425292a282827272b2526262425262929241d232021221f1e1c1a1b1918070503010402070100060204010300040702060506000305
def w172 : List Move := [13,1,2,15,10,5,11,1,8,13,4,1,15,9,0,10,13,10,1,10,15,13]
theorem receipt172 : within s172 23 := by
  refine ⟨w172, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s172 w172 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s183 : State := readSite 0x2a2828272a2b2926252b2a27282b27242629252429262425211d1c2223201f1e1a1b1918030107050401030005070206050600030402070106020400
def w183 : List Move := [2,9,2,13,8,2,12,10,15,5,2,7,2,0,12,10,0,3,9,2,9,2,1]
theorem receipt183 : within s183 23 := by
  refine ⟨w183, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s183 w183 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s189 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918040103000605070205030107010402070602040003050600
def w189 : List Move := [12,9,0,1,5,11,9,8,2,13,0,3,8,2,13,12,8,9,6,10,1,5,0]
theorem receipt189 : within s189 23 := by
  refine ⟨w189, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s189 w189 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s193 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918040103000402070102060507010705030602040006000305
def w193 : List Move := [8,5,2,13,14,10,13,0,11,5,8,12,1,15,2,13,8,13,1,7,10,8,5]
theorem receipt193 : within s193 23 := by
  refine ⟨w193, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s193 w193 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s194 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918030107050701040201030004020400060305060007020605
def w194 : List Move := [7,4,7,3,9,15,4,8,12,15,6,0,6,3,12,7,5,15,11,13,14,12,7]
theorem receipt194 : within s194 23 := by
  refine ⟨w194, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s194 w194 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt165
end Fto.Construct23.Lift78.Part5
