import Fto.Model
namespace Fto.Construct23.Batcha6ce3f5573dd.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s99 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918030506000401030005030107010402070602040006050702
def w99 : List Move := [11,7,3,9,7,3,4,9,7,5,7,10,6,3,5,12,14,7,11,6,0,14,3]
theorem receipt99 : within s99 23 := by
  refine ⟨w99, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s99 w99 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s107 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918030107050600030502060507000602040701040204010300
def w107 : List Move := [6,8,6,2,12,6,3,7,3,8,3,7,6,10,7,3,1,4,14,11,5,3,15]
theorem receipt107 : within s107 23 := by
  refine ⟨w107, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s107 w107 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s108 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918070104020702060500060204010300040705030103050600
def w108 : List Move := [6,8,6,11,2,4,7,11,7,8,4,14,2,7,11,12,14,7,2,7,9,12,3]
theorem receipt108 : within s108 23 := by
  refine ⟨w108, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s108 w108 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s109 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918070104020305060000060204000401030605070207050301
def w109 : List Move := [13,3,12,9,14,3,14,15,2,7,14,0,4,3,14,10,14,0,6,15,6,3]
theorem receipt109 : within s109 23 := by
  refine ⟨w109, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s109 w109 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s269 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060507020300040101040207050600030301070506020400
def w269 : List Move := [10,5,1,7,14,10,9,10,5,6,5,6,0,13,0,5,9,15,5,2,11,5,2]
theorem receipt269 : within s269 23 := by
  refine ⟨w269, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s269 w269 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s272 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918070104020400060201030004000305060605070207050301
def w272 : List Move := [3,13,9,10,6,10,0,5,10,14,10,12,9,13,2,13,10,11,9,7,2,8,9]
theorem receipt272 : within s272 23 := by
  refine ⟨w272, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s272 w272 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt99
end Fto.Construct23.Batcha6ce3f5573dd.Part0
