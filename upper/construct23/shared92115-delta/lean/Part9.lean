import Fto.Model
namespace Fto.Construct23.SharedTrial.Part9
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s72211 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18040207010400060205070206010300040305060007050301
def w72211 : List Move := [2,5,11,12,2,12,11,4,14,7,13,10,11,15,5,3,7,14,5,1,4,6,4]
theorem receipt72211 : within s72211 23 := by
  refine ⟨w72211, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s72211 w72211 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s72317 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18040207010600030505070206000602040300040107050301
def w72317 : List Move := [5,9,4,7,14,7,9,10,15,3,6,9,7,6,11,15,6,5,14,5,11,7,1]
theorem receipt72317 : within s72317 23 := by
  refine ⟨w72317, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s72317 w72317 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s74214 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010605070202040006050600030705030104020701
def w74214 : List Move := [1,0,4,7,14,12,5,6,12,0,14,8,15,12,8,7,10,5,7,14,11,14,11]
theorem receipt74214 : within s74214 23 := by
  refine ⟨w74214, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74214 w74214 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s74407 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010301070505070206050600030400060204020701
def w74407 : List Move := [1,8,7,12,11,7,3,2,4,5,14,13,4,6,8,7,3,15,1,4,13,7,14]
theorem receipt74407 : within s74407 23 := by
  refine ⟨w74407, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74407 w74407 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s74555 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060003050300040105030107000602040605070204020701
def w74555 : List Move := [8,13,15,14,4,14,11,14,8,3,8,5,11,9,0,7,11,6,12,3,8,3,15]
theorem receipt74555 : within s74555 23 := by
  refine ⟨w74555, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74555 w74555 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s74579 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010400060205030107000305060605070204020701
def w74579 : List Move := [1,5,12,11,7,12,1,15,4,6,3,0,2,0,11,12,1,6,11,12,14,15,9]
theorem receipt74579 : within s74579 23 := by
  refine ⟨w74579, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74579 w74579 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
#print axioms receipt72211
end Fto.Construct23.SharedTrial.Part9
