import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part7
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s345 : State := readSite 0x282a2b272a2b262926282a2827272b2424252529252429261a1d1b1c231f211e22201918040207010605070200040103010705030602040006000305
def w345 : List Move := [11,4,1,8,7,11,4,5,15,13,11,6,15,11,6,5,7,6,4,2,4]
theorem receipt345 : within s345 23 := by
  refine ⟨w345, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s345 w345 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s346 : State := readSite 0x272b282a2b2b252424282a282a2727292925292626242526231e1b211d1c1a1f22201918070503010600030500060204020701040605070203000401
def w346 : List Move := [14,4,7,11,5,7,3,7,9,11,9,6,12,5,4,8,12,15,13,14,12,14,12]
theorem receipt346 : within s346 23 := by
  refine ⟨w346, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s346 w346 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s370 : State := readSite 0x2b282b2a2a2a2426262b27272828272929262525252429241e22211b1c231d1f20191a18030506000602040001070503020701040605070204010300
def w370 : List Move := [4,2,9,4,10,1,8,2,5,6,2,8,1,15,6,0,5,2,5,0,11,9]
theorem receipt370 : within s370 23 := by
  refine ⟨w370, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s370 w370 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s372 : State := readSite 0x2b2b272a2a2a2426262728272b28282929262525252429241e221c1b1f231d2120191a18070104020605070201070503050600030400060204010300
def w372 : List Move := [13,12,6,7,3,7,11,13,6,3,9,3,15,2,9,7,6,7,14,4,3,0,14]
theorem receipt372 : within s372 23 := by
  refine ⟨w372, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s372 w372 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s374 : State := readSite 0x2b2b272a2a282426262b2827272a282925242925252429261e211c1b1f201d2223191a18070503010400060200030506020605070402070104010300
def w374 : List Move := [2,0,4,5,2,0,2,13,12,1,15,8,2,8,9,8,10,1,3,5,6,4,2]
theorem receipt374 : within s374 23 := by
  refine ⟨w374, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s374 w374 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s377 : State := readSite 0x2a2a2b2b27272429252728282a2b282626292429262425251921221f1e1c1d23201b1a18070104020400060201030004010705030600030507020605
def w377 : List Move := [9,4,1,10,13,0,13,4,2,1,11,1,13,9,3,15,9,2,1,2,1,15,5]
theorem receipt377 : within s377 23 := by
  refine ⟨w377, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s377 w377 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt345
end Fto.Construct23.Batch0911b0b0b159.Part7
