import Fto.Model
namespace Fto.Construct23.SharedTrial.Part10
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s74623 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18040006020301070505070206010300040600030504020701
def w74623 : List Move := [8,13,3,6,7,10,1,12,3,4,3,12,10,12,0,6,2,4,11,7,11,15,9]
theorem receipt74623 : within s74623 23 := by
  refine ⟨w74623, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74623 w74623 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s76110 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060003050401030005070206010402070705030104000602
def w76110 : List Move := [9,5,10,6,12,14,7,12,0,6,1,12,6,5,3,15,2,14,3,15,1,12]
theorem receipt76110 : within s76110 23 := by
  refine ⟨w76110, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s76110 w76110 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s76233 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010702060505030107050600030402070104000602
def w76233 : List Move := [2,8,11,12,3,0,14,4,8,3,15,8,12,11,8,10,7,12,10,14,15,11,7]
theorem receipt76233 : within s76233 23 := by
  refine ⟨w76233, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s76233 w76233 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s76277 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030506000300040101070503050702060402070104000602
def w76277 : List Move := [9,5,7,6,13,6,11,7,1,11,14,4,1,11,15,3,4,14,12,15,8,10,13]
theorem receipt76277 : within s76277 23 := by
  refine ⟨w76277, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s76277 w76277 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s77137 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010701040205060003000602040705030106050702
def w77137 : List Move := [1,5,10,15,3,14,4,7,1,6,4,14,5,11,4,9,15,5,7,14,12,13,15]
theorem receipt77137 : within s77137 23 := by
  refine ⟨w77137, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s77137 w77137 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s77989 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18070206050701040200040103000602040705030106000305
def w77989 : List Move := [0,1,8,7,14,4,14,7,11,10,6,4,0,7,5,14,4,2,9,4,6,11,12]
theorem receipt77989 : within s77989 23 := by
  refine ⟨w77989, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s77989 w77989 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt74623
end Fto.Construct23.SharedTrial.Part10
