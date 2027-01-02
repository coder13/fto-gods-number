import Fto.Model
namespace Fto.Construct23.Index307.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1525 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000301070505060003020605070701040206020400
def w1525 : List Move := [9,15,14,8,2,5,8,3,0,13,6,10,4,13,9,2,13,3,0,2,8,13,1]
theorem receipt1525 : within s1525 23 := by
  refine ⟨w1525, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1525 w1525 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s1547 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010301070501040207050600030605070206020400
def w1547 : List Move := [2,3,4,7,11,13,2,14,3,4,1,15,5,6,0,11,12,9,12,15,3,4]
theorem receipt1547 : within s1547 23 := by
  refine ⟨w1547, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1547 w1547 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s1572 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020705030105060003010300040605070206020400
def w1572 : List Move := [4,2,0,9,10,9,4,10,7,9,3,5,10,8,10,5,11,14,13,2,1,0,2]
theorem receipt1572 : within s1572 23 := by
  refine ⟨w1572, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1572 w1572 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s1595 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000600030505030107020701040605070206020400
def w1595 : List Move := [9,7,12,6,3,9,6,11,14,1,7,12,0,6,5,12,11,2,11,1,4,14,3]
theorem receipt1595 : within s1595 23 := by
  refine ⟨w1595, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1595 w1595 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s1638 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020605070205030107000401030600030506020400
def w1638 : List Move := [4,14,3,14,11,15,1,3,8,4,13,9,11,14,12,7,11,9,3,12,7,1,4]
theorem receipt1638 : within s1638 23 := by
  refine ⟨w1638, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1638 w1638 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s1640 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020705030101040207000401030600030506020400
def w1640 : List Move := [0,2,1,5,8,11,2,13,15,10,4,3,0,1,8,6,13,8,11,9,2,5,10]
theorem receipt1640 : within s1640 23 := by
  refine ⟨w1640, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1640 w1640 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt1525
end Fto.Construct23.Index307.Part3
