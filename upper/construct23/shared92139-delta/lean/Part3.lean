import Fto.Model
namespace Fto.Construct23.SharedFinalTrial.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s67491 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020701040201030004050600030705030107020605
def w67491 : List Move := [0,5,15,14,15,0,3,12,7,10,13,7,11,0,11,15,4,9,8,3,6,11,7]
theorem receipt67491 : within s67491 23 := by
  refine ⟨w67491, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67491 w67491 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s69084 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070104020401030005060003020400060702060503010705
def w69084 : List Move := [5,0,4,6,3,4,1,13,7,14,1,15,12,2,6,7,6,4,11,5,6,0,14]
theorem receipt69084 : within s69084 23 := by
  refine ⟨w69084, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s69084 w69084 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s69172 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18070503010402070105070206000305060602040004010300
def w69172 : List Move := [1,5,15,9,7,11,15,6,11,7,2,7,4,0,3,13,3,6,2,14,12,5,7]
theorem receipt69172 : within s69172 23 := by
  refine ⟨w69172, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s69172 w69172 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s82168 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000401030001070503020605070701040206020400
def w82168 : List Move := [11,12,1,12,13,10,15,5,9,5,12,9,0,13,15,9,13,4,14,0,13,2,9]
theorem receipt82168 : within s82168 23 := by
  refine ⟨w82168, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s82168 w82168 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s90234 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010402070100060204020605070301070506000305
def w90234 : List Move := [5,0,3,7,9,7,12,15,11,2,14,4,3,0,9,7,14,7,4,0,14,5,6]
theorem receipt90234 : within s90234 23 := by
  refine ⟨w90234, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s90234 w90234 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s90736 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18070503010305060000060204000401030402070107020605
def w90736 : List Move := [1,0,15,9,4,8,6,11,12,7,10,0,12,15,14,12,1,15,6,10,11,7,3]
theorem receipt90736 : within s90736 23 := by
  refine ⟨w90736, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s90736 w90736 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
#print axioms receipt67491
end Fto.Construct23.SharedFinalTrial.Part3
