import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s62 : State := readSite 0x2b2a272b2a282926242b272a2827282529242524292625261d1f212023221e1c1b1a1918070503010305060000060204050702060401030004020701
def w62 : List Move := [10,3,4,6,7,11,9,14,12,9,7,6,7,8,3,9,12,15,11,6,4,10,12]
theorem receipt62 : within s62 23 := by
  refine ⟨w62, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s62 w62 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s70 : State := readSite 0x2b2a2a282a2726242928272b27282b262925252426242529221d20211f231e1c1b1a1918030004010602040001070503020605070402070103050600
def w70 : List Move := [8,9,13,8,3,1,10,4,0,1,15,9,5,3,1,0,5,11,13,14,2,9,13]
theorem receipt70 : within s70 23 := by
  refine ⟨w70, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s70 w70 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s81 : State := readSite 0x282a2728272b2525292a2b272a282b2624292926262424251d22211c23201f1e1b1a1918060204000401030000030506020605070701040207050301
def w81 : List Move := [3,7,4,2,14,3,0,4,15,14,9,7,5,3,14,8,11,4,15,11,13,15,3]
theorem receipt81 : within s81 23 := by
  refine ⟨w81, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s81 w81 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s82 : State := readSite 0x282a2728272b2525292a2b272a282b2624292926262424251d22211c23201f1e1b1a1918060507020305060005030107000602040300040107010402
def w82 : List Move := [3,13,7,4,2,7,4,15,3,15,9,7,3,8,4,14,1,15,2,7,11,7,6]
theorem receipt82 : within s82 23 := by
  refine ⟨w82, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s82 w82 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s83 : State := readSite 0x282a2728272b2525292a2b272a282b2624292926262424251d22211c23201f1e1b1a1918040207010300040102060507000602040301070506000305
def w83 : List Move := [4,14,15,13,7,6,4,8,6,15,10,6,5,6,0,6,2,7,4,15,6,11,6]
theorem receipt83 : within s83 23 := by
  refine ⟨w83, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s83 w83 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s105 : State := readSite 0x2a2828272b272929252b272b2a2a282426252425242626291f20231c1d22211e1b1a1918030107050702060500030506000401030402070104000602
def w105 : List Move := [13,2,4,8,1,0,11,0,1,8,4,2,15,0,5,3,6,2,8,2,9,5,1]
theorem receipt105 : within s105 23 := by
  refine ⟨w105, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s105 w105 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt62
end Fto.Construct23.Batch0911b0b0b159.Part1
