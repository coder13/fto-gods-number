import Fto.Model
namespace Fto.Construct23.SharedTrial.Part6
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s60281 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030107050400060201030004010402070605070203050600
def w60281 : List Move := [8,13,3,14,4,1,2,6,12,3,4,8,4,3,15,11,0,4,5,3,7,6,10]
theorem receipt60281 : within s60281 23 := by
  refine ⟨w60281, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s60281 w60281 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s62691 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18060507020400060201030004050600030705030104020701
def w62691 : List Move := [0,1,14,11,12,14,4,6,10,1,12,8,1,6,11,14,15,2,4,15,11,2,4]
theorem receipt62691 : within s62691 23 := by
  refine ⟨w62691, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s62691 w62691 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s63365 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070206050301070502040006050600030401030007010402
def w63365 : List Move := [2,5,6,15,12,14,4,2,11,8,11,9,13,6,3,12,11,13,4,14,5,14,12]
theorem receipt63365 : within s63365 23 := by
  refine ⟨w63365, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s63365 w63365 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s64397 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070503010600030505070206010402070401030004000602
def w64397 : List Move := [1,0,3,12,3,1,11,9,15,11,12,1,3,0,13,11,4,11,15,13,11,12,6]
theorem receipt64397 : within s64397 23 := by
  refine ⟨w64397, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64397 w64397 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s64449 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18060507020301070501040207010300040305060004000602
def w64449 : List Move := [5,10,14,4,3,14,15,12,8,14,3,0,5,9,13,14,12,15,12,14,1,12,11]
theorem receipt64449 : within s64449 23 := by
  refine ⟨w64449, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64449 w64449 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s64480 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040103000605070202070104050301070305060004000602
def w64480 : List Move := [2,8,11,15,12,2,4,6,12,15,12,9,2,15,14,7,9,11,12,8,11,10,15]
theorem receipt64480 : within s64480 23 := by
  refine ⟨w64480, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64480 w64480 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt60281
end Fto.Construct23.SharedTrial.Part6
