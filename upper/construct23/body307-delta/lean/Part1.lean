import Fto.Model
namespace Fto.Construct23.BankDelta307.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1645 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050701040200040103010705030600030506020400
def w1645 : List Move := [3,1,15,5,4,11,4,11,12,10,1,11,15,14,4,0,14,1,3,4,14,9,11]
theorem receipt1645 : within s1645 23 := by
  refine ⟨w1645, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1645 w1645 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s1829 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050300040102070104050600030301070506020400
def w1829 : List Move := [1,11,13,1,0,14,12,2,13,0,9,3,0,9,0,9,7,10,7,4,1,13,8]
theorem receipt1829 : within s1829 23 := by
  refine ⟨w1829, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1829 w1829 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s3601 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020300040105060003000602040605070207050301
def w3601 : List Move := [3,9,11,4,10,6,15,5,4,3,1,5,15,12,6,15,6,3,5,15,8,12,11]
theorem receipt3601 : within s3601 23 := by
  refine ⟨w3601, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3601 w3601 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s3611 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000600030501040207000602040605070207050301
def w3611 : List Move := [1,4,10,0,5,9,0,14,10,13,6,4,0,12,7,2,9,13,2,13,8,6,8]
theorem receipt3611 : within s3611 23 := by
  refine ⟨w3611, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3611 w3611 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s4473 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020600030505030107020400060605070203000401
def w4473 : List Move := [1,7,9,8,13,1,0,10,15,5,7,12,10,5,12,10,15,2,0,13,10,8,11]
theorem receipt4473 : within s4473 23 := by
  refine ⟨w4473, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4473 w4473 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s9356 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000705030102040006020701040605070206000305
def w9356 : List Move := [1,11,2,6,8,10,8,6,5,0,2,14,5,12,0,5,7,10,13,10,1,0,12]
theorem receipt9356 : within s9356 23 := by
  refine ⟨w9356, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9356 w9356 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt1645
end Fto.Construct23.BankDelta307.Part1
