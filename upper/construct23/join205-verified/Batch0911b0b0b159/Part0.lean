import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s48 : State := readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070503010600030502060507020400060402070103000401
def w48 : List Move := [12,7,2,5,7,11,4,14,4,14,13,15,12,14,13,12,3,2,7,12,7,11,8]
theorem receipt48 : within s48 23 := by
  refine ⟨w48, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s48 w48 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s50 : State := readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070104020605070205030107010300040600030504000602
def w50 : List Move := [10,4,14,15,8,15,3,12,15,8,10,4,15,11,13,3,7,11,9,14,7,4,7]
theorem receipt50 : within s50 23 := by
  refine ⟨w50, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s50 w50 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s51 : State := readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918030107050602040001040207000401030305060006050702
def w51 : List Move := [11,6,7,3,12,11,14,13,0,2,4,11,12,14,8,3,4,7,10,12,3,9]
theorem receipt51 : within s51 23 := by
  refine ⟨w51, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s51 w51 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s53 : State := readSite 0x2a2b27272b282429252b282a2a2728242526292625262924231d21201f221e1c1b1a1918060003050300040102060507020701040705030106020400
def w53 : List Move := [9,3,7,4,15,2,12,14,11,15,2,11,6,13,15,4,11,6,7,14,8,5,11]
theorem receipt53 : within s53 23 := by
  refine ⟨w53, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s53 w53 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s55 : State := readSite 0x2b2a2a28282b262629272727282a2b262929242424252525231d21201f221e1c1b1a1918070104020305060000060204010300040702060507050301
def w55 : List Move := [10,8,6,9,13,0,1,11,1,10,4,14,5,8,2,13,9,15,4,0,2,0,9]
theorem receipt55 : within s55 23 := by
  refine ⟨w55, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s55 w55 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s61 : State := readSite 0x272828282b2b2429252a2b272a2a272425292926262426251d1f212023221e1c1b1a1918030506000300040101070503010402070400060207020605
def w61 : List Move := [7,13,0,9,10,13,1,6,10,13,4,9,4,0,9,8,2,6,2,0,3,1,8]
theorem receipt61 : within s61 23 := by
  refine ⟨w61, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s61 w61 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt48
end Fto.Construct23.Batch0911b0b0b159.Part0
