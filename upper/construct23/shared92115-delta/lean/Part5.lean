import Fto.Model
namespace Fto.Construct23.SharedTrial.Part5
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s53461 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18070503010300040105060003010402070605070204000602
def w53461 : List Move := [1,8,1,3,5,14,12,3,4,14,7,8,9,4,11,14,15,5,2,12,6,7,3]
theorem receipt53461 : within s53461 23 := by
  refine ⟨w53461, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s53461 w53461 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s53661 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18070503010300040100030506010402070702060504000602
def w53661 : List Move := [2,5,6,8,3,12,0,6,15,3,12,13,9,15,11,13,6,8,14,11,6,15,3]
theorem receipt53661 : within s53661 23 := by
  refine ⟨w53661, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s53661 w53661 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s57663 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030506000702060502070104050301070602040004010300
def w57663 : List Move := [8,2,3,0,4,15,12,0,11,6,2,6,1,12,1,14,12,0,4,6,15,4]
theorem receipt57663 : within s57663 23 := by
  refine ⟨w57663, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57663 w57663 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s57697 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070206050400060202070104010705030305060004010300
def w57697 : List Move := [8,2,3,4,15,12,8,11,15,6,7,2,1,12,14,1,10,3,4,15,14,9,11]
theorem receipt57697 : within s57697 23 := by
  refine ⟨w57697, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57697 w57697 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s57926 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030506000605070201070503020400060402070104010300
def w57926 : List Move := [1,5,10,4,3,1,15,6,11,15,11,8,6,12,6,1,5,15,14,3,15,13,14]
theorem receipt57926 : within s57926 23 := by
  refine ⟨w57926, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57926 w57926 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s58471 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070104020400060205070206050600030301070504010300
def w58471 : List Move := [1,8,14,5,6,15,6,11,12,2,7,2,6,2,3,8,11,15,11,13,6,7,6]
theorem receipt58471 : within s58471 23 := by
  refine ⟨w58471, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s58471 w58471 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt53461
end Fto.Construct23.SharedTrial.Part5
