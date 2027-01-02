import Fto.Model
namespace Fto.Construct23.SharedTrial.Part7
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s64936 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070503010305060002070104010300040605070204000602
def w64936 : List Move := [5,1,6,15,1,15,4,14,3,1,7,10,7,9,11,7,4,7,8,4,3,4,13]
theorem receipt64936 : within s64936 23 := by
  refine ⟨w64936, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64936 w64936 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s65188 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070206050401030002070104050600030301070504000602
def w65188 : List Move := [10,5,1,6,15,2,15,11,7,12,11,2,14,3,14,3,5,15,3,0,14,7,13]
theorem receipt65188 : within s65188 23 := by
  refine ⟨w65188, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65188 w65188 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s65660 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040103000305060002040006010402070705030106050702
def w65660 : List Move := [1,5,15,10,3,13,11,4,14,11,7,5,9,11,14,3,15,12,11,7,11,1,2]
theorem receipt65660 : within s65660 23 := by
  refine ⟨w65660, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65660 w65660 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s67419 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030107050400060202070104010300040305060007020605
def w67419 : List Move := [8,13,2,4,11,6,12,13,6,7,4,2,7,6,2,7,3,6,4,0,7,10,15]
theorem receipt67419 : within s67419 23 := by
  refine ⟨w67419, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67419 w67419 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s67682 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020401030001070503050600030402070107020605
def w67682 : List Move := [2,5,12,1,12,2,6,7,12,11,15,9,2,3,8,14,11,12,5,11,12,7,14]
theorem receipt67682 : within s67682 23 := by
  refine ⟨w67682, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67682 w67682 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s67717 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020301070505060003010300040402070107020605
def w67717 : List Move := [1,10,3,4,3,9,3,15,11,6,0,4,1,11,8,13,3,12,15,12,3,13,15]
theorem receipt67717 : within s67717 23 := by
  refine ⟨w67717, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67717 w67717 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
#print axioms receipt64936
end Fto.Construct23.SharedTrial.Part7
