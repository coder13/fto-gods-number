import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part5
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s203 : State := readSite 0x2a28272a2b2725242927282b2a2b28262524252629292624221d1c2120231f1e1a1b1918060003050300040101070503020605070402070104000602
def w203 : List Move := [11,7,3,6,12,3,6,0,3,1,5,7,3,6,13,10,6,3,15,5,11,7]
theorem receipt203 : within s203 23 := by
  refine ⟨w203, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s203 w203 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s213 : State := readSite 0x2727282a2a2a292524282b282b2b27252624252926292426221d1c2120231f1e1a1b1918040006020300040102060507010705030701040203050600
def w213 : List Move := [13,1,8,2,14,0,4,2,1,5,14,1,13,10,1,12,0,2,3,1,4,2,8]
theorem receipt213 : within s213 23 := by
  refine ⟨w213, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s213 w213 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s221 : State := readSite 0x2827272b2a2a2425292b272a2b2828262425292526262429221d1c2120231f1e1a1b1918030004010705030101040207020605070602040003050600
def w221 : List Move := [9,8,3,15,3,12,6,12,15,11,1,0,3,2,7,11,15,5,14,11,14,15,11]
theorem receipt221 : within s221 23 := by
  refine ⟨w221, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s221 w221 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s222 : State := readSite 0x2827272b2a2a2425292b272a2b2828262425292526262429221d1c2120231f1e1a1b1918040207010305060002060507020400060401030007050301
def w222 : List Move := [4,8,5,10,8,11,5,1,8,5,4,0,13,10,15,3,1,0,2,0,13,1,7]
theorem receipt222 : within s222 23 := by
  refine ⟨w222, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s222 w222 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s257 : State := readSite 0x2b2a272b2827242925272a2b2a2828262524252629292624221f1c21201d231e1a1b1918070206050305060002040006010705030701040204010300
def w257 : List Move := [9,10,5,2,0,6,10,0,10,3,14,11,13,15,9,8,5,12,9,0,1,2,13]
theorem receipt257 : within s257 23 := by
  refine ⟨w257, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s257 w257 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s258 : State := readSite 0x2b2a272b2827242925272a2b2a2828262524252629292624221f1c21201d231e1a1b1918040207010705030105070206000305060300040104000602
def w258 : List Move := [14,9,2,0,9,11,2,9,0,10,6,15,3,9,8,13,7,10,1,13,1,10]
theorem receipt258 : within s258 23 := by
  refine ⟨w258, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s258 w258 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt203
end Fto.Construct23.Batch0911b0b0b159.Part5
