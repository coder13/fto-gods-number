import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part6
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s259 : State := readSite 0x2b2a272b2827242925272a2b2a2828262524252629292624221f1c21201d231e1a1b1918070503010701040205060003010300040602040006050702
def w259 : List Move := [1,5,1,2,7,9,2,9,6,15,14,13,11,8,10,5,12,8,2,0,1,13]
theorem receipt259 : within s259 23 := by
  refine ⟨w259, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s259 w259 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s260 : State := readSite 0x2b2a272b2827242925272a2b2a2828262524252629292624221f1c21201d231e1a1b1918060507020602040005060003000401030701040203010705
def w260 : List Move := [10,13,0,9,2,13,6,2,0,3,14,11,13,15,0,5,0,9,12,10,13,10,0]
theorem receipt260 : within s260 23 := by
  refine ⟨w260, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s260 w260 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s289 : State := readSite 0x2b2a272b2b282924252728282a2a27242625262925242629221f1c21201d231e1a1b1918060003050605070201030004010402070400060207050301
def w289 : List Move := [9,8,12,5,1,13,2,11,1,13,4,14,3,8,13,1,6,13,9,8,1,2,1]
theorem receipt289 : within s289 23 := by
  refine ⟨w289, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s289 w289 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s290 : State := readSite 0x2b2a272b2b282924252728282a2a27242625262925242629221f1c21201d231e1a1b1918070503010401030005070206020701040602040006000305
def w290 : List Move := [5,3,10,5,15,2,13,1,0,5,12,8,9,8,13,1,3,5,7,9,10,4,13]
theorem receipt290 : within s290 23 := by
  refine ⟨w290, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s290 w290 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s335 : State := readSite 0x2b282a2a2b2b2924242a27282728272626252925242529261d1e231f1a211c1b22201918040207010602040000030506010705030605070203000401
def w335 : List Move := [15,11,15,3,2,13,3,14,11,15,5,12,15,11,6,1,12,7,11,0,6,11,8]
theorem receipt335 : within s335 23 := by
  refine ⟨w335, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s335 w335 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s336 : State := readSite 0x2b282a2a2b2b2924242a27282728272626252925242529261d1e231f1a211c1b22201918060003050701040205070206000602040301070503000401
def w336 : List Move := [13,8,5,14,2,15,13,10,1,10,12,9,13,9,0,2,4,2,8,14,1,11,13]
theorem receipt336 : within s336 23 := by
  refine ⟨w336, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s336 w336 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt259
end Fto.Construct23.Batch0911b0b0b159.Part6
