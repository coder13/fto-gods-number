import Fto.Model
namespace Fto.Construct23.SharedTrial.Part14
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s88912 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18070503010305060000060204000401030701040206050702
def w88912 : List Move := [7,14,0,9,4,7,5,9,8,10,4,1,10,15,13,10,6,8,1,2,12]
theorem receipt88912 : within s88912 23 := by
  refine ⟨w88912, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s88912 w88912 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s88965 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18070503010300040100030506020400060701040206050702
def w88965 : List Move := [7,6,4,0,5,9,2,8,10,13,7,10,6,9,2,5,9,13,0,3,14,11,13]
theorem receipt88965 : within s88965 23 := by
  refine ⟨w88965, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s88965 w88965 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s89582 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18070503010605070200060204020701040300040106000305
def w89582 : List Move := [3,14,2,5,2,9,11,9,4,10,5,11,9,10,9,10,13,6,4,9,5,10,12]
theorem receipt89582 : within s89582 23 := by
  refine ⟨w89582, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s89582 w89582 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s89638 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010602040002060507050301070300040106000305
def w89638 : List Move := [2,5,12,14,7,10,9,7,14,7,11,4,8,6,0,4,7,2,5,6,3,7,12]
theorem receipt89638 : within s89638 23 := by
  refine ⟨w89638, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s89638 w89638 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s89814 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010705030105070206020400060701040206000305
def w89814 : List Move := [6,11,2,6,9,0,13,9,12,5,9,13,7,8,1,13,1,7,12,10,1,6,5]
theorem receipt89814 : within s89814 23 := by
  refine ⟨w89814, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s89814 w89814 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s90018 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18070503010401030002070104020400060605070206000305
def w90018 : List Move := [1,10,11,4,9,0,12,3,4,15,11,15,1,7,4,1,3,4,14,2,5,14,7]
theorem receipt90018 : within s90018 23 := by
  refine ⟨w90018, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s90018 w90018 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
#print axioms receipt88912
end Fto.Construct23.SharedTrial.Part14
