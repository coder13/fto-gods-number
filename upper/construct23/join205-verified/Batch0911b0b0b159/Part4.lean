import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part4
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s176 : State := readSite 0x282b27272a282926252b282a272b2a2624252629242524291d232021221f1e1c1a1b1918070206050701040200060204050301070401030003050600
def w176 : List Move := [6,8,11,2,15,6,7,6,12,10,12,10,0,6,4,6,11,7,3,4,1,12,14]
theorem receipt176 : within s176 23 := by
  refine ⟨w176, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s176 w176 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s177 : State := readSite 0x2a2b2b27282b2924242728272a2a282926292425252626251f1d222320211e1c1a1b1918060204000401030001040207050600030702060503010705
def w177 : List Move := [9,10,7,2,5,9,2,12,1,7,8,1,0,6,5,1,11,5,6,0,1,0]
theorem receipt177 : within s177 23 := by
  refine ⟨w177, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s177 w177 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s178 : State := readSite 0x28272b2b282b252424272a272a2a282924292629252626251f1d202122231e1c1a1b1918040006020600030500040103020605070301070504020701
def w178 : List Move := [14,1,0,13,2,6,13,0,9,5,6,10,12,0,14,13,2,9,13,11,9,0,10]
theorem receipt178 : within s178 23 := by
  refine ⟨w178, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s178 w178 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s179 : State := readSite 0x2b2a2a28282b2624252827272a2b272629292524242629251f1d202122231e1c1a1b1918040006020600030501040207050301070605070204010300
def w179 : List Move := [7,1,3,4,14,10,3,12,15,14,9,5,7,11,6,11,12,15,12,9,3,5,11]
theorem receipt179 : within s179 23 := by
  refine ⟨w179, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s179 w179 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s187 : State := readSite 0x2a2a2827282b2926262b2b27282a27292629252424252425201d1c2322211f1e1a1b1918040006020301070505060003050702060300040104020701
def w187 : List Move := [14,12,8,10,12,7,6,12,3,2,4,7,6,12,8,9,6,3,4,6,10,14,11]
theorem receipt187 : within s187 23 := by
  refine ⟨w187, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s187 w187 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s202 : State := readSite 0x2a28272a2b2725242927282b2a2b28262524252629292624221d1c2120231f1e1a1b1918060204000701040200030506000401030605070207050301
def w202 : List Move := [10,9,2,13,6,15,13,1,0,13,3,0,2,7,8,4,6,13,8,10,5,10,5]
theorem receipt202 : within s202 23 := by
  refine ⟨w202, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s202 w202 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt176
end Fto.Construct23.Batch0911b0b0b159.Part4
