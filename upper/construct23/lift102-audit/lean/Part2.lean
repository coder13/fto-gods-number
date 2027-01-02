import Fto.Model
namespace Fto.Construct23.Lift102.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s157 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020301070500030506020400060300040107020605
def w157 : List Move := [7,0,5,6,1,13,2,8,1,10,7,0,9,2,13,7,13,2,13,15,12,5]
theorem receipt157 : within s157 23 := by
  refine ⟨w157, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s157 w157 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s162 : State := readSite 0x2a2b282b2a2726262427282b272a282926252425252924291d202322211f1e1c1a1b1918030107050701040201030004000602040305060006050702
def w162 : List Move := [5,0,2,0,5,14,9,4,9,5,10,0,12,9,12,9,5,8,9,7,13,10,9]
theorem receipt162 : within s162 23 := by
  refine ⟨w162, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s162 w162 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s171 : State := readSite 0x282b2b272a2a2425292a282827272b2526262425262929241d232021221f1e1c1a1b1918040207010401030005030107000305060702060504000602
def w171 : List Move := [12,0,3,12,3,14,12,9,11,15,11,4,10,14,4,7,2,3,4,11,13,15,4]
theorem receipt171 : within s171 23 := by
  refine ⟨w171, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s171 w171 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s192 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918030107050402070102060507000401030600030504000602
def w192 : List Move := [6,15,3,9,12,0,12,11,4,6,15,6,0,12,1,3,4,11,6,0,4,3,12]
theorem receipt192 : within s192 23 := by
  refine ⟨w192, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s192 w192 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s220 : State := readSite 0x272b272a2b28242529282a2a2b2728262524262925242926221d1c2120231f1e1a1b1918070104020401030000060204050702060305060003010705
def w220 : List Move := [4,3,12,15,10,15,12,8,3,14,4,3,5,7,9,3,15,9,7,12,14,15,11]
theorem receipt220 : within s220 23 := by
  refine ⟨w220, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s220 w220 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s230 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918070206050701040200040103050301070305060006020400
def w230 : List Move := [10,13,9,10,3,9,5,0,4,5,1,13,15,10,6,5,9,3,8,9,10,9,2]
theorem receipt230 : within s230 23 := by
  refine ⟨w230, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s230 w230 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt157
end Fto.Construct23.Lift102.Part2
