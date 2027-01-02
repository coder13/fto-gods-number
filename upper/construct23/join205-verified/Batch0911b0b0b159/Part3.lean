import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s137 : State := readSite 0x27282a2b272a2529262a2b2828272b252624242529242926231f2021221d1e1c1a1b1918060507020400060200030506010705030300040107010402
def w137 : List Move := [1,8,5,8,12,5,2,5,0,11,14,10,9,8,2,4,0,6,13,8,5,3,2]
theorem receipt137 : within s137 23 := by
  refine ⟨w137, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s137 w137 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s158 : State := readSite 0x272a28282b272526292a272b282a2b2429252524262624291d202322211f1e1c1a1b1918040006020702060500030506050301070701040203000401
def w158 : List Move := [11,15,6,11,6,15,2,13,15,13,0,4,0,6,7,4,11,8,3,12,15,12,3]
theorem receipt158 : within s158 23 := by
  refine ⟨w158, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s158 w158 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s161 : State := readSite 0x272a28282b272526292a272b282a2b2429252524262624291d202322211f1e1c1a1b1918060204000600030500040103010705030402070106050702
def w161 : List Move := [5,1,10,12,1,2,13,8,5,15,12,13,1,8,3,15,0,10,9,7,10,9]
theorem receipt161 : within s161 23 := by
  refine ⟨w161, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s161 w161 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s166 : State := readSite 0x2b2b272a2a2829252528282a272b272625262926242429241d232021221f1e1c1a1b1918070104020702060500060204000305060300040107050301
def w166 : List Move := [10,7,5,8,13,2,6,10,5,3,1,5,4,1,0,2,9,4,10,8,2,0,5]
theorem receipt166 : within s166 23 := by
  refine ⟨w166, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s166 w166 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s173 : State := readSite 0x27272b28282a2429262a2a282b272b2524242629292525261d232021221f1e1c1a1b1918060003050300040101040207010705030702060506020400
def w173 : List Move := [1,0,9,13,6,9,8,7,1,2,11,7,11,8,10,13,7,5,10,8,13,9,10]
theorem receipt173 : within s173 23 := by
  refine ⟨w173, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s173 w173 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s175 : State := readSite 0x27272b28282a2429262a2a282b272b2524242629292525261d232021221f1e1c1a1b1918030107050702060502040006000401030600030507010402
def w175 : List Move := [12,14,3,1,12,7,3,0,14,5,15,6,3,6,3,0,14,11,4,3,8,7,13]
theorem receipt175 : within s175 23 := by
  refine ⟨w175, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s175 w175 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
#print axioms receipt137
end Fto.Construct23.Batch0911b0b0b159.Part3
