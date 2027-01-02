import Fto.Model
namespace Fto.Construct23.SharedTrial.Part13
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s85910 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000602040001070503020605070300040104020701
def w85910 : List Move := [1,0,15,9,13,3,14,12,7,14,12,2,12,15,2,8,11,7,6,7,6,5,3]
theorem receipt85910 : within s85910 23 := by
  refine ⟨w85910, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s85910 w85910 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s86912 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010605070200030506010705030400060207010402
def w86912 : List Move := [4,6,1,5,2,0,5,0,12,7,1,8,6,8,4,11,5,2,1,8,5,0,11]
theorem receipt86912 : within s86912 23 := by
  refine ⟨w86912, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s86912 w86912 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s86968 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010305060001070503020605070400060207010402
def w86968 : List Move := [3,4,8,12,1,7,10,5,2,9,5,14,13,9,3,4,8,1,14,0,13,8,10]
theorem receipt86968 : within s86968 23 := by
  refine ⟨w86968, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s86968 w86968 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s87918 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010305060005070206050301070701040204000602
def w87918 : List Move := [13,1,11,6,3,6,5,12,6,8,4,11,9,3,7,14,11,8,13,11,14,15,10]
theorem receipt87918 : within s87918 23 := by
  refine ⟨w87918, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s87918 w87918 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s88317 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010300040100030506020605070301070504000602
def w88317 : List Move := [3,12,13,10,5,0,3,13,11,9,8,2,7,4,2,8,4,13,9,5,2,4,1]
theorem receipt88317 : within s88317 23 := by
  refine ⟨w88317, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s88317 w88317 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s88630 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040006020305060001040207000401030705030106050702
def w88630 : List Move := [7,6,2,7,10,5,10,14,9,0,2,14,2,4,11,8,1,10,8,1,7,1,2]
theorem receipt88630 : within s88630 23 := by
  refine ⟨w88630, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s88630 w88630 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt85910
end Fto.Construct23.SharedTrial.Part13
