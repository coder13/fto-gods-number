import Fto.Model
namespace Fto.Construct23.SharedTrial.Part11
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s80047 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060003050400060205070206010402070300040103010705
def w80047 : List Move := [9,5,15,11,8,3,6,3,0,3,1,3,6,4,10,8,12,7,6,8,3,7]
theorem receipt80047 : within s80047 23 := by
  refine ⟨w80047, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s80047 w80047 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s80860 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000402070105070206000602040705030104010300
def w80860 : List Move := [5,1,11,14,15,13,3,7,1,7,6,9,2,7,6,3,6,3,14,5,6,4,0]
theorem receipt80860 : within s80860 23 := by
  refine ⟨w80860, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s80860 w80860 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s81112 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000705030100060204020605070701040204010300
def w81112 : List Move := [5,2,3,6,4,7,5,14,4,11,4,5,9,11,15,3,5,9,7,12,7,8,4]
theorem receipt81112 : within s81112 23 := by
  refine ⟨w81112, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s81112 w81112 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s81233 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000701040200060204010705030605070204010300
def w81233 : List Move := [1,5,11,15,11,10,12,13,6,7,6,3,5,12,9,6,11,12,14,11,1,14,2]
theorem receipt81233 : within s81233 23 := by
  refine ⟨w81233, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s81233 w81233 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s81522 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18060204000305060005070206020701040301070504010300
def w81522 : List Move := [8,13,14,7,9,7,10,4,14,12,7,1,10,7,11,1,11,12,15,11,5,15,12]
theorem receipt81522 : within s81522 23 := by
  refine ⟨w81522, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s81522 w81522 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s81974 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010305060001070503020605070300040106020400
def w81974 : List Move := [2,8,11,4,14,3,4,6,12,10,4,10,1,14,4,0,4,3,7,12,10,9,4]
theorem receipt81974 : within s81974 23 := by
  refine ⟨w81974, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s81974 w81974 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt80047
end Fto.Construct23.SharedTrial.Part11
