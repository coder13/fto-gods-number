import Fto.Model
namespace Fto.Construct23.Indexed205.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1 : State := readSite 0x2b2a2a28272a262929282728272b2b262926252425242524211d23221f201e1c1b1a1918030004010605070201040207000305060602040007050301
def w1 : List Move := [2,15,9,8,5,0,13,4,8,1,8,12,8,13,14,10,0,4,0,5,8,1]
theorem receipt1 : within s1 23 := by
  refine ⟨w1, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1 w1 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3 : State := readSite 0x2b2a2a28272a262929282728272b2b262926252425242524211d23221f201e1c1b1a1918060507020300040101070503020400060402070106000305
def w3 : List Move := [8,4,13,0,5,9,5,0,14,9,5,2,6,8,3,14,8,13,1,2,13,8,5]
theorem receipt3 : within s3 23 := by
  refine ⟨w3, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3 w3 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s17 : State := readSite 0x28272a2b272a252929282a28272b2b262426252925242624201d22231f211e1c1b1a1918070104020605070201070503050600030602040003000401
def w17 : List Move := [2,7,13,1,8,1,0,12,5,2,0,4,5,9,3,12,2,0,5,10,1,13,9]
theorem receipt17 : within s17 23 := by
  refine ⟨w17, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s17 w17 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s18 : State := readSite 0x28272a2b272a252929282a28272b2b262426252925242624201d22231f211e1c1b1a1918030107050305060000040103010402070602040006050702
def w18 : List Move := [2,6,13,0,9,0,5,1,11,1,5,3,2,8,4,11,1,10,1,8,2,0,9]
theorem receipt18 : within s18 23 := by
  refine ⟨w18, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s18 w18 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s19 : State := readSite 0x2a2b2a27282729242928282b272a2b262629252526242425201d22231f211e1c1b1a1918040006020705030105070206000401030600030504020701
def w19 : List Move := [1,0,6,8,5,8,2,0,7,2,9,14,15,10,5,9,8,12,2,1,0,2]
theorem receipt19 : within s19 23 := by
  refine ⟨w19, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s19 w19 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s20 : State := readSite 0x2a2b2a27282729242928282b272a2b262629252526242425201d22231f211e1c1b1a1918070503010701040202060507000602040300040106000305
def w20 : List Move := [10,5,7,0,9,0,9,2,13,4,8,14,13,1,5,1,11,9,11,13,1,8]
theorem receipt20 : within s20 23 := by
  refine ⟨w20, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s20 w20 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s28 : State := readSite 0x2827282b272a2625242a2a282b2b27252924262429292526201d22231f211e1c1b1a1918030506000602040001030004020701040301070506050702
def w28 : List Move := [15,9,4,3,4,6,15,6,3,8,14,15,2,9,15,3,1,15,12,3,6,4,3]
theorem receipt28 : within s28 23 := by
  refine ⟨w28, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s28 w28 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s36 : State := readSite 0x28272a2b272a292925282a28272b2b242626292525262424231d21201f221e1c1b1a1918030506000705030102040006010402070300040107020605
def w36 : List Move := [14,15,12,6,7,13,15,4,6,3,9,11,5,4,3,12,1,11,13,6,7,6]
theorem receipt36 : within s36 23 := by
  refine ⟨w36, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s36 w36 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s37 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918060507020300040101040207050600030705030104000602
def w37 : List Move := [13,6,4,6,3,13,3,6,4,11,0,14,5,7,4,6,12,8,15,6,11,4,14]
theorem receipt37 : within s37 23 := by
  refine ⟨w37, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s37 w37 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s38 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918030004010701040201070503000305060602040007020605
def w38 : List Move := [7,14,4,14,2,3,7,6,15,3,13,2,14,7,3,7,5,4,7,6,1,7,14]
theorem receipt38 : within s38 23 := by
  refine ⟨w38, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38 w38 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s39 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918030506000401030002040006010402070702060503010705
def w39 : List Move := [3,12,11,8,3,6,8,12,15,11,14,10,11,8,14,3,7,3,14,0,4,15,12]
theorem receipt39 : within s39 23 := by
  refine ⟨w39, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s39 w39 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s47 : State := readSite 0x2827282b2b2a2525252a2a282b2727242426292929262624231d21201f221e1c1b1a1918070206050701040205030107000305060300040104000602
def w47 : List Move := [3,15,4,11,4,6,10,9,6,15,6,0,6,15,14,12,3,2,9,12,11,7,11]
theorem receipt47 : within s47 23 := by
  refine ⟨w47, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s47 w47 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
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
def s56 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918030107050701040201030004000305060605070206020400
def w56 : List Move := [3,7,3,5,11,14,15,5,12,6,15,8,12,7,3,9,4,3,6,3,7,13,12]
theorem receipt56 : within s56 23 := by
  refine ⟨w56, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s56 w56 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s57 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918060507020401030001040207000305060301070506020400
def w57 : List Move := [4,0,5,8,10,0,4,0,2,1,13,4,2,0,5,1,4,13,2,9,10,0,12]
theorem receipt57 : within s57 23 := by
  refine ⟨w57, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57 w57 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s58 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918060507020401030002040006050301070600030504020701
def w58 : List Move := [11,7,5,4,7,3,10,15,6,11,12,8,3,7,5,6,3,15,6,12,6,13,12]
theorem receipt58 : within s58 23 := by
  refine ⟨w58, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s58 w58 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s59 : State := readSite 0x2a2b2a27272a262425282828272b2b242925292426262529231d21201f221e1c1b1a1918030004010702060501070503050600030402070106020400
def w59 : List Move := [4,7,5,3,7,13,11,15,12,6,11,5,7,12,3,14,13,11,14,5,7,12,11]
theorem receipt59 : within s59 23 := by
  refine ⟨w59, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s59 w59 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s60 : State := readSite 0x2a2b2a27272a262425282828272b2b242925292426262529231d21201f221e1c1b1a1918060507020600030501070503010402070400060203000401
def w60 : List Move := [4,7,14,7,6,9,11,15,11,2,14,8,4,14,7,4,15,5,15,12,9,15]
theorem receipt60 : within s60 23 := by
  refine ⟨w60, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s60 w60 j =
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
def s62 : State := readSite 0x2b2a272b2a282926242b272a2827282529242524292625261d1f212023221e1c1b1a1918070503010305060000060204050702060401030004020701
def w62 : List Move := [10,3,4,6,7,11,9,14,12,9,7,6,7,8,3,9,12,15,11,6,4,10,12]
theorem receipt62 : within s62 23 := by
  refine ⟨w62, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s62 w62 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s64 : State := readSite 0x2a2b2a27272a292929282828272b2b262626252525242424221d20211f231e1c1b1a1918030004010301070502060507000602040701040203050600
def w64 : List Move := [1,13,15,10,9,8,5,9,0,12,6,0,5,9,0,5,15,2,12,9,2,0,10]
theorem receipt64 : within s64 23 := by
  refine ⟨w64, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64 w64 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s65 : State := readSite 0x2a2b2a27272a292929282828272b2b262626252525242424221d20211f231e1c1b1a1918060003050300040101070503010402070602040007020605
def w65 : List Move := [13,12,11,7,14,3,1,15,6,3,8,12,14,13,3,7,6,15,1,11,12,11]
theorem receipt65 : within s65 23 := by
  refine ⟨w65, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65 w65 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s66 : State := readSite 0x2a2b2727272a2929242b28282a2b28252626262525292424221d20211f231e1c1b1a1918070104020605070201030004000305060705030104000602
def w66 : List Move := [2,12,13,2,5,6,13,2,9,8,10,14,8,2,0,15,6,0,10,5,1,0,1]
theorem receipt66 : within s66 23 := by
  refine ⟨w66, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s66 w66 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s67 : State := readSite 0x2827272b272a2529242b2a282a2b28252426262925292624221d20211f231e1c1b1a1918060003050605070201070503020400060402070103000401
def w67 : List Move := [11,5,6,3,15,6,15,6,5,11,4,0,6,12,6,7,13,9,11,6,12,7,11]
theorem receipt67 : within s67 23 := by
  refine ⟨w67, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67 w67 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s70 : State := readSite 0x2b2a2a282a2726242928272b27282b262925252426242529221d20211f231e1c1b1a1918030004010602040001070503020605070402070103050600
def w70 : List Move := [8,9,13,8,3,1,10,4,0,1,15,9,5,3,1,0,5,11,13,14,2,9,13]
theorem receipt70 : within s70 23 := by
  refine ⟨w70, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s70 w70 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s74 : State := readSite 0x2b2b2b2a2a2a2925252828282727272626262425242929241c212223201f1e1d1b1a1918040103000402070102040006050600030702060507050301
def w74 : List Move := [10,7,8,5,1,2,0,9,4,0,9,11,1,5,2,6,5,10,14,0,2,0,10]
theorem receipt74 : within s74 23 := by
  refine ⟨w74, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74 w74 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s76 : State := readSite 0x2a2827272b2a2629242b27282a2b282529262526292425241c202322211f1e1d1b1a1918070104020300040105030107050600030605070204000602
def w76 : List Move := [4,15,11,9,15,12,6,8,4,7,11,14,13,10,4,6,15,4,3,6,11,12,8]
theorem receipt76 : within s76 23 := by
  refine ⟨w76, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s76 w76 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s77 : State := readSite 0x2a2827272b2a2629242b27282a2b282529262526292425241c232021221f1e1d1b1a1918060507020300040102040006010705030305060007010402
def w77 : List Move := [13,9,13,2,7,0,9,0,6,0,7,5,1,11,1,13,10,0,2,4,10,0,5]
theorem receipt77 : within s77 23 := by
  refine ⟨w77, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s77 w77 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s78 : State := readSite 0x27272b2a2a2a2525292828282b272b2626262429242529241c222120231f1e1d1b1a1918040006020701040200030506000401030702060507050301
def w78 : List Move := [0,2,0,6,8,13,10,9,13,2,4,7,0,1,0,7,13,10,8,9,10,13,15]
theorem receipt78 : within s78 23 := by
  refine ⟨w78, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s78 w78 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s80 : State := readSite 0x27272b2a2a2a2525292828282b272b2626262429242529241c222120231f1e1d1b1a1918040103000602040002060507050600030701040203010705
def w80 : List Move := [9,0,2,0,1,6,1,5,14,0,9,11,9,10,13,0,1,15,5,7,1,8,9]
theorem receipt80 : within s80 23 := by
  refine ⟨w80, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s80 w80 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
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
def s87 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918040006020705030102070104050702060305060004010300
def w87 : List Move := [7,12,8,12,15,3,12,6,8,6,2,4,6,4,13,7,12,2,11,12,1,11,7]
theorem receipt87 : within s87 23 := by
  refine ⟨w87, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s87 w87 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s91 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918070503010400060205060003010402070401030007020605
def w91 : List Move := [12,6,7,14,8,4,9,11,6,4,5,3,14,2,7,14,13,11,4,14,2,4,14]
theorem receipt91 : within s91 23 := by
  refine ⟨w91, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91 w91 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s92 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918070104020301070502040006010300040305060007020605
def w92 : List Move := [8,11,2,13,9,5,9,0,12,9,6,5,3,0,10,8,1,13,8,12,2,7,8]
theorem receipt92 : within s92 23 := by
  refine ⟨w92, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s92 w92 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s93 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918060204000401030002070104050301070305060007020605
def w93 : List Move := [3,7,12,7,6,4,8,4,9,4,10,4,0,4,1,4,2,15,14,3,12,7,12]
theorem receipt93 : within s93 23 := by
  refine ⟨w93, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s93 w93 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s95 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918030107050305060005070206000602040701040204010300
def w95 : List Move := [4,3,14,12,10,7,14,15,8,14,13,14,2,14,0,15,14,7,5,14,3,6,15]
theorem receipt95 : within s95 23 := by
  refine ⟨w95, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s95 w95 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s99 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918030506000401030005030107010402070602040006050702
def w99 : List Move := [11,7,3,9,7,3,4,9,7,5,7,10,6,3,5,12,14,7,11,6,0,14,3]
theorem receipt99 : within s99 23 := by
  refine ⟨w99, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s99 w99 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s100 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918060507020301070501030004010402070602040006000305
def w100 : List Move := [7,4,7,4,11,6,10,15,13,15,9,15,2,15,5,15,1,4,15,11,6,3,6]
theorem receipt100 : within s100 23 := by
  refine ⟨w100, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s100 w100 j =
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
def s106 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918070104020605070200030506000602040705030104010300
def w106 : List Move := [3,6,4,3,6,11,8,12,10,12,9,12,0,12,2,4,14,4,1,4,7,14,7]
theorem receipt106 : within s106 23 := by
  refine ⟨w106, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s106 w106 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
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
def s112 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918060204000300040105030107010402070605070206000305
def w112 : List Move := [5,14,8,2,9,15,1,10,5,9,4,11,9,0,13,15,5,3,8,2,13,10,9]
theorem receipt112 : within s112 23 := by
  refine ⟨w112, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s112 w112 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s120 : State := readSite 0x2a2728272b282929252b272a2b2a282429242525262426261f22211c1d20231e1b1a1918060003050602040001040207020605070301070503000401
def w120 : List Move := [6,12,15,10,11,14,0,12,14,13,11,12,11,7,10,6,4,5,7,2,3,12,7]
theorem receipt120 : within s120 23 := by
  refine ⟨w120, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s120 w120 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s121 : State := readSite 0x2a2728272b282929252b272a2b2a282429242525262426261f22211c1d20231e1b1a1918060003050400060205070206000401030705030104020701
def w121 : List Move := [12,7,12,10,15,14,15,1,3,8,11,15,4,6,15,5,3,1,15,3,8,4,11]
theorem receipt121 : within s121 23 := by
  refine ⟨w121, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s121 w121 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s123 : State := readSite 0x2b27272a2a2b2929262b2a2827282826262924252524252423201c22211e1d1b1f1a1918070206050301070500030506000602040402070103000401
def w123 : List Move := [12,7,4,15,9,3,9,6,11,12,6,5,15,11,14,5,11,8,14,4,3,7,3]
theorem receipt123 : within s123 23 := by
  refine ⟨w123, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s123 w123 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s125 : State := readSite 0x2b28272a2b2a2926292a2b2728272826292625242524242523201c22211e1d1b1f1a1918070104020605070200030506010705030401030006020400
def w125 : List Move := [14,4,0,14,7,14,10,3,6,4,14,13,11,4,7,3,14,13,1,6,15,11,15]
theorem receipt125 : within s125 23 := by
  refine ⟨w125, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s125 w125 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s127 : State := readSite 0x2a28282b2b2a2626292a2b2728272729292625242425242523201c22211e1d1b1f1a1918030107050401030001040207000602040702060506000305
def w127 : List Move := [3,15,6,12,15,9,12,11,15,11,1,2,3,14,7,11,4,8,3,0,3,6,4]
theorem receipt127 : within s127 23 := by
  refine ⟨w127, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s127 w127 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s129 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918030107050300040102040006000305060702060507010402
def w129 : List Move := [11,12,3,14,8,15,12,15,8,3,1,5,7,11,14,11,9,13,6,12,6,3,4]
theorem receipt129 : within s129 23 := by
  refine ⟨w129, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s129 w129 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s130 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918040103000600030505030107010402070605070204000602
def w130 : List Move := [6,11,4,10,1,7,4,7,4,5,9,4,3,12,6,12,9,15,11,15,5,7,4]
theorem receipt130 : within s130 23 := by
  refine ⟨w130, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s130 w130 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s132 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918070206050301070501040207020400060300040106000305
def w132 : List Move := [13,0,9,2,1,15,10,1,3,1,12,2,5,6,2,1,0,10,0,13,14,7]
theorem receipt132 : within s132 23 := by
  refine ⟨w132, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s132 w132 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s133 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918040006020401030005030107010402070605070206000305
def w133 : List Move := [3,4,7,9,14,7,4,14,11,2,9,4,3,1,0,3,13,12,11,7,14,11,15]
theorem receipt133 : within s133 23 := by
  refine ⟨w133, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s133 w133 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s137 : State := readSite 0x27282a2b272a2529262a2b2828272b252624242529242926231f2021221d1e1c1a1b1918060507020400060200030506010705030300040107010402
def w137 : List Move := [1,8,5,8,12,5,2,5,0,11,14,10,9,8,2,4,0,6,13,8,5,3,2]
theorem receipt137 : within s137 23 := by
  refine ⟨w137, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s137 w137 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s139 : State := readSite 0x2a2b2b28272a252526282b2a272827262425242926292429231f2021221d1e1c1a1b1918040207010602040002060507010300040600030503010705
def w139 : List Move := [3,15,9,4,7,6,15,12,7,5,6,8,4,6,12,3,5,12,0,6,12,7,3]
theorem receipt139 : within s139 23 := by
  refine ⟨w139, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s139 w139 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s140 : State := readSite 0x2a2b272827272426292a282b282a2b242625242526252929231f2021221d1e1c1a1b1918040006020300040102070104000305060702060503010705
def w140 : List Move := [14,5,4,7,1,3,6,4,11,7,3,10,13,12,6,11,6,12,2,3,15,4,6]
theorem receipt140 : within s140 23 := by
  refine ⟨w140, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s140 w140 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s144 : State := readSite 0x272b27282a2a2529292a2828272b2b2426262425262925241d202322211f1e1c1a1b1918060204000705030101040207000401030702060503050600
def w144 : List Move := [11,4,3,5,3,9,15,3,15,6,7,2,5,11,7,4,7,4,0,15,11,14,11]
theorem receipt144 : within s144 23 := by
  refine ⟨w144, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s144 w144 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s145 : State := readSite 0x272b27282a2a2529292a2828272b2b2426262425262925241d202322211f1e1c1a1b1918070206050401030000030506000602040705030104020701
def w145 : List Move := [11,6,7,1,7,13,11,7,11,4,3,0,1,15,3,6,3,6,2,11,15,12,15]
theorem receipt145 : within s145 23 := by
  refine ⟨w145, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s145 w145 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s146 : State := readSite 0x2a2a282b2b2b262624272727282a282929292524252624251d202322211f1e1c1a1b1918040103000705030102070104000602040600030507020605
def w146 : List Move := [15,13,12,3,14,7,10,15,3,4,15,2,12,15,12,3,12,5,15,4,1,6,15]
theorem receipt146 : within s146 23 := by
  refine ⟨w146, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s146 w146 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s148 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050701040205030107000602040305060004010300
def w148 : List Move := [9,15,0,13,10,12,1,10,9,15,5,8,2,5,8,5,15,13,11,12,9,13,8]
theorem receipt148 : within s148 23 := by
  refine ⟨w148, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s148 w148 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s149 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050605070200040103010705030402070106020400
def w149 : List Move := [4,10,14,3,15,3,6,13,1,3,1,14,4,7,14,2,14,4,14,0,7,14,3]
theorem receipt149 : within s149 23 := by
  refine ⟨w149, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s149 w149 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s150 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020705030105060003010300040605070206020400
def w150 : List Move := [4,2,0,9,10,9,4,10,7,9,3,5,10,8,10,5,11,14,13,2,1,0,2]
theorem receipt150 : within s150 23 := by
  refine ⟨w150, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s150 w150 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s151 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020600030501030004010402070605070207050301
def w151 : List Move := [13,7,9,8,11,1,10,1,0,10,9,12,2,0,13,15,9,13,2,5,15,8,11]
theorem receipt151 : within s151 23 := by
  refine ⟨w151, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s151 w151 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s152 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010702060505060003000602040705030103000401
def w152 : List Move := [13,2,7,1,12,1,2,9,2,7,9,13,7,13,8,5,10,14,13,8,4,13,0]
theorem receipt152 : within s152 23 := by
  refine ⟨w152, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s152 w152 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s153 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020705030105060003010300040400060204020701
def w153 : List Move := [2,0,14,9,13,8,9,10,11,7,5,0,12,1,10,13,8,5,15,0,1,3,5]
theorem receipt153 : within s153 23 := by
  refine ⟨w153, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s153 w153 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s154 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050705030100060204000401030702060507010402
def w154 : List Move := [12,10,5,11,14,11,4,1,11,14,13,11,12,14,12,10,6,4,15,12,0,14,4]
theorem receipt154 : within s154 23 := by
  refine ⟨w154, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s154 w154 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s155 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050402070105030107000602040300040106050702
def w155 : List Move := [7,9,5,0,9,11,2,1,8,4,8,6,10,9,15,8,1,10,0,13,8,11]
theorem receipt155 : within s155 23 := by
  refine ⟨w155, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s155 w155 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s156 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000301070500060204010402070702060506000305
def w156 : List Move := [8,1,11,12,5,8,2,1,4,1,13,9,0,14,9,10,1,10,15,9,3,1,13]
theorem receipt156 : within s156 23 := by
  refine ⟨w156, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s156 w156 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s157 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020301070500030506020400060300040107020605
def w157 : List Move := [7,0,5,6,1,13,2,8,1,10,7,0,9,2,13,7,13,2,13,15,12,5]
theorem receipt157 : within s157 23 := by
  refine ⟨w157, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s157 w157 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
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
def s162 : State := readSite 0x2a2b282b2a2726262427282b272a282926252425252924291d202322211f1e1c1a1b1918030107050701040201030004000602040305060006050702
def w162 : List Move := [5,0,2,0,5,14,9,4,9,5,10,0,12,9,12,9,5,8,9,7,13,10,9]
theorem receipt162 : within s162 23 := by
  refine ⟨w162, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s162 w162 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s165 : State := readSite 0x2b2b272a2a2829252528282a272b272625262926242429241d232021221f1e1c1a1b1918060003050701040200040103020605070301070506020400
def w165 : List Move := [10,7,8,9,2,6,13,1,0,13,8,3,10,1,4,2,13,0,4,10,0,2,8]
theorem receipt165 : within s165 23 := by
  refine ⟨w165, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s165 w165 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s166 : State := readSite 0x2b2b272a2a2829252528282a272b272625262926242429241d232021221f1e1c1a1b1918070104020702060500060204000305060300040107050301
def w166 : List Move := [10,7,5,8,13,2,6,10,5,3,1,5,4,1,0,2,9,4,10,8,2,0,5]
theorem receipt166 : within s166 23 := by
  refine ⟨w166, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s166 w166 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s171 : State := readSite 0x282b2b272a2a2425292a282827272b2526262425262929241d232021221f1e1c1a1b1918040207010401030005030107000305060702060504000602
def w171 : List Move := [12,0,3,12,3,14,12,9,11,15,11,4,10,14,4,7,2,3,4,11,13,15,4]
theorem receipt171 : within s171 23 := by
  refine ⟨w171, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s171 w171 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s172 : State := readSite 0x282b2b272a2a2425292a282827272b2526262425262929241d232021221f1e1c1a1b1918070503010402070100060204010300040702060506000305
def w172 : List Move := [13,1,2,15,10,5,11,1,8,13,4,1,15,9,0,10,13,10,1,10,15,13]
theorem receipt172 : within s172 23 := by
  refine ⟨w172, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s172 w172 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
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
def s183 : State := readSite 0x2a2828272a2b2926252b2a27282b27242629252429262425211d1c2223201f1e1a1b1918030107050401030005070206050600030402070106020400
def w183 : List Move := [2,9,2,13,8,2,12,10,15,5,2,7,2,0,12,10,0,3,9,2,9,2,1]
theorem receipt183 : within s183 23 := by
  refine ⟨w183, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s183 w183 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s187 : State := readSite 0x2a2a2827282b2926262b2b27282a27292629252424252425201d1c2322211f1e1a1b1918040006020301070505060003050702060300040104020701
def w187 : List Move := [14,12,8,10,12,7,6,12,3,2,4,7,6,12,8,9,6,3,4,6,10,14,11]
theorem receipt187 : within s187 23 := by
  refine ⟨w187, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s187 w187 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s189 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918040103000605070205030107010402070602040003050600
def w189 : List Move := [12,9,0,1,5,11,9,8,2,13,0,3,8,2,13,12,8,9,6,10,1,5,0]
theorem receipt189 : within s189 23 := by
  refine ⟨w189, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s189 w189 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s192 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918030107050402070102060507000401030600030504000602
def w192 : List Move := [6,15,3,9,12,0,12,11,4,6,15,6,0,12,1,3,4,11,6,0,4,3,12]
theorem receipt192 : within s192 23 := by
  refine ⟨w192, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s192 w192 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s193 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918040103000402070102060507010705030602040006000305
def w193 : List Move := [8,5,2,13,14,10,13,0,11,5,8,12,1,15,2,13,8,13,1,7,10,8,5]
theorem receipt193 : within s193 23 := by
  refine ⟨w193, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s193 w193 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s194 : State := readSite 0x2827272b2b2a252924272b282a2a28252426292526292624221d1c2120231f1e1a1b1918030107050701040201030004020400060305060007020605
def w194 : List Move := [7,4,7,3,9,15,4,8,12,15,6,0,6,3,12,7,5,15,11,13,14,12,7]
theorem receipt194 : within s194 23 := by
  refine ⟨w194, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s194 w194 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s195 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918030107050701040200060204020605070600030504010300
def w195 : List Move := [13,8,7,14,3,7,4,15,14,2,12,7,4,0,15,5,6,1,7,3,7,14,4]
theorem receipt195 : within s195 23 := by
  refine ⟨w195, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s195 w195 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s196 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040103000605070202070104020400060301070503050600
def w196 : List Move := [13,8,4,15,4,14,3,14,15,12,2,0,5,4,7,12,15,1,11,12,11,15,12]
theorem receipt196 : within s196 23 := by
  refine ⟨w196, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s196 w196 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s197 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918070503010400060205060003010300040702060507010402
def w197 : List Move := [13,0,9,8,14,3,1,13,10,8,1,15,11,12,14,8,13,1,8,10,9,0,10]
theorem receipt197 : within s197 23 := by
  refine ⟨w197, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s197 w197 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s198 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040207010305060001030004020400060301070506050702
def w198 : List Move := [9,13,11,7,8,9,2,13,2,14,15,12,1,2,9,11,13,1,10,1,13,0,5]
theorem receipt198 : within s198 23 := by
  refine ⟨w198, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s198 w198 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s199 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040207010600030501030004020400060301070507020605
def w199 : List Move := [9,0,1,13,6,1,11,7,6,12,8,7,10,13,9,12,7,4,11,4,7,4,15]
theorem receipt199 : within s199 23 := by
  refine ⟨w199, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s199 w199 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s200 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918070206050300040102070104000602040600030503010705
def w200 : List Move := [5,8,9,5,0,7,11,2,0,5,6,8,9,0,9,3,4,0,7,10,1,5,8]
theorem receipt200 : within s200 23 := by
  refine ⟨w200, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s200 w200 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s202 : State := readSite 0x2a28272a2b2725242927282b2a2b28262524252629292624221d1c2120231f1e1a1b1918060204000701040200030506000401030605070207050301
def w202 : List Move := [10,9,2,13,6,15,13,1,0,13,3,0,2,7,8,4,6,13,8,10,5,10,5]
theorem receipt202 : within s202 23 := by
  refine ⟨w202, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s202 w202 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s203 : State := readSite 0x2a28272a2b2725242927282b2a2b28262524252629292624221d1c2120231f1e1a1b1918060003050300040101070503020605070402070104000602
def w203 : List Move := [11,7,3,6,12,3,6,0,3,1,5,7,3,6,13,10,6,3,15,5,11,7]
theorem receipt203 : within s203 23 := by
  refine ⟨w203, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s203 w203 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s208 : State := readSite 0x2b2b2728282b2626292a2a27272a28262929242425242525221d1c2120231f1e1a1b1918040006020705030105060003050702060300040107010402
def w208 : List Move := [11,15,10,12,11,15,0,11,15,4,8,12,6,4,6,4,8,15,5,6,15,3,7]
theorem receipt208 : within s208 23 := by
  refine ⟨w208, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s208 w208 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s213 : State := readSite 0x2727282a2a2a292524282b282b2b27252624252926292426221d1c2120231f1e1a1b1918040006020300040102060507010705030701040203050600
def w213 : List Move := [13,1,8,2,14,0,4,2,1,5,14,1,13,10,1,12,0,2,3,1,4,2,8]
theorem receipt213 : within s213 23 := by
  refine ⟨w213, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s213 w213 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s214 : State := readSite 0x272b272a2b28242529282a2a2b2728262524262925242926221d1c2120231f1e1a1b1918070104020702060505060003050301070300040106020400
def w214 : List Move := [2,8,14,9,13,9,2,0,9,11,15,10,8,14,13,0,1,4,5,1,8,10,0]
theorem receipt214 : within s214 23 := by
  refine ⟨w214, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s214 w214 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s220 : State := readSite 0x272b272a2b28242529282a2a2b2728262524262925242926221d1c2120231f1e1a1b1918070104020401030000060204050702060305060003010705
def w220 : List Move := [4,3,12,15,10,15,12,8,3,14,4,3,5,7,9,3,15,9,7,12,14,15,11]
theorem receipt220 : within s220 23 := by
  refine ⟨w220, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s220 w220 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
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
def s224 : State := readSite 0x2a2a28272a272924252b282b282b27242625252629262429221d1c2120231f1e1a1b1918070503010400060201030004010402070702060503050600
def w224 : List Move := [13,15,0,1,0,9,2,5,12,9,8,4,8,10,5,15,1,10,6,0,13,2,9]
theorem receipt224 : within s224 23 := by
  refine ⟨w224, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s224 w224 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s230 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918070206050701040200040103050301070305060006020400
def w230 : List Move := [10,13,9,10,3,9,5,0,4,5,1,13,15,10,6,5,9,3,8,9,10,9,2]
theorem receipt230 : within s230 23 := by
  refine ⟨w230, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s230 w230 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s233 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918070503010305060000040103050702060402070106020400
def w233 : List Move := [5,10,14,8,9,2,11,0,1,2,3,0,10,14,2,7,13,8,5,8,2,13,10]
theorem receipt233 : within s233 23 := by
  refine ⟨w233, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s233 w233 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s235 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918030506000301070505070206010300040701040204000602
def w235 : List Move := [5,7,8,13,9,0,13,6,8,2,13,10,14,13,7,9,12,2,13,2,5,10,13]
theorem receipt235 : within s235 23 := by
  refine ⟨w235, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s235 w235 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s242 : State := readSite 0x2b272b2a282a292425272b282a2728252426292526292624221f1c21201d231e1a1b1918060204000701040200030506050702060705030103000401
def w242 : List Move := [8,2,6,10,8,1,5,7,1,10,9,3,10,5,0,5,9,5,6,10,12,0,9]
theorem receipt242 : within s242 23 := by
  refine ⟨w242, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s242 w242 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s243 : State := readSite 0x2b272b2a282a292425272b282a2728252426292526292624221f1c21201d231e1a1b1918030107050605070200060204050600030402070103000401
def w243 : List Move := [12,8,2,8,11,13,0,1,2,8,1,3,13,8,12,8,6,5,1,8,9,10,8]
theorem receipt243 : within s243 23 := by
  refine ⟨w243, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s243 w243 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s247 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040103000402070102040006020605070705030103050600
def w247 : List Move := [0,13,8,11,1,13,15,13,10,13,6,2,15,9,5,9,2,15,2,5,9,2,1]
theorem receipt247 : within s247 23 := by
  refine ⟨w247, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s247 w247 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s248 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918030004010400060202070104050702060600030507050301
def w248 : List Move := [5,9,8,1,6,10,4,1,0,13,12,10,13,1,10,6,8,2,15,9,0,10,5]
theorem receipt248 : within s248 23 := by
  refine ⟨w248, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s248 w248 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s249 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040006020305060002060507010705030401030004020701
def w249 : List Move := [9,3,10,13,10,5,9,7,8,5,2,15,2,1,8,3,13,1,12,10,0,9,5]
theorem receipt249 : within s249 23 := by
  refine ⟨w249, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s249 w249 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s250 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060204000600030502060507050301070401030007010402
def w250 : List Move := [3,15,11,7,12,9,3,7,12,8,7,2,12,9,7,12,6,4,7,9,6,4,15]
theorem receipt250 : within s250 23 := by
  refine ⟨w250, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s250 w250 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s251 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918070206050705030100030506020701040401030004000602
def w251 : List Move := [4,15,2,3,12,6,11,4,14,9,6,5,1,12,6,3,1,3,12,7,3,7,12]
theorem receipt251 : within s251 23 := by
  refine ⟨w251, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s251 w251 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s253 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918030506000701040205070206050301070300040104000602
def w253 : List Move := [15,11,12,3,6,7,9,15,14,12,3,8,2,12,9,15,9,4,6,11,15,3,6]
theorem receipt253 : within s253 23 := by
  refine ⟨w253, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s253 w253 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s254 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060507020300040105030107020701040600030504000602
def w254 : List Move := [4,14,4,9,7,11,6,4,11,8,6,8,15,3,4,6,13,15,12,1,4,11,7]
theorem receipt254 : within s254 23 := by
  refine ⟨w254, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s254 w254 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s255 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040103000705030105060003020701040400060206050702
def w255 : List Move := [12,9,14,3,12,7,6,8,11,7,11,2,12,11,9,15,6,9,4,7,6,7]
theorem receipt255 : within s255 23 := by
  refine ⟨w255, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s255 w255 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s256 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060003050701040201030004050301070400060206050702
def w256 : List Move := [12,9,12,15,6,7,14,3,8,3,15,2,11,12,9,15,6,9,12,6,15,12]
theorem receipt256 : within s256 23 := by
  refine ⟨w256, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s256 w256 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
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
def s261 : State := readSite 0x282b2a272827242925272b2b2a282a262524252629292624221f1c21201d231e1a1b1918060204000402070102060507050600030401030007050301
def w261 : List Move := [1,13,0,2,9,7,5,10,9,2,6,0,4,10,1,6,4,7,14,3,12,7,14]
theorem receipt261 : within s261 23 := by
  refine ⟨w261, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s261 w261 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s262 : State := readSite 0x282b2a272827242925272b2b2a282a262524252629292624221f1c21201d231e1a1b1918070206050300040100030506010705030402070104000602
def w262 : List Move := [2,5,10,6,9,15,2,0,5,1,3,7,4,9,6,9,10,0,5,8,9,8,10]
theorem receipt262 : within s262 23 := by
  refine ⟨w262, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s262 w262 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s264 : State := readSite 0x2b2b272a28282925242b272a28272a242526262529262924221f1c21201d231e1a1b1918060507020600030505030107010300040402070106020400
def w264 : List Move := [2,12,3,4,15,8,15,4,15,14,13,15,9,14,15,12,7,3,9,3,14,15,3]
theorem receipt264 : within s264 23 := by
  refine ⟨w264, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s264 w264 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s267 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040103000605070205030107050600030701040206020400
def w267 : List Move := [9,0,9,14,0,10,0,3,0,2,3,5,9,10,15,4,2,4,5,10,5,10,13]
theorem receipt267 : within s267 23 := by
  refine ⟨w267, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s267 w267 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s268 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060507020701040200040103050301070600030506020400
def w268 : List Move := [10,9,12,9,8,1,15,9,5,9,15,13,9,11,1,2,14,10,5,10,9,12,5]
theorem receipt268 : within s268 23 := by
  refine ⟨w268, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s268 w268 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s269 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060507020300040101040207050600030301070506020400
def w269 : List Move := [10,5,1,7,14,10,9,10,5,6,5,6,0,13,0,5,9,15,5,2,11,5,2]
theorem receipt269 : within s269 23 := by
  refine ⟨w269, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s269 w269 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s270 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040006020701040202060507050600030401030007050301
def w270 : List Move := [3,0,10,13,2,5,6,13,0,13,4,10,15,2,12,1,5,15,2,0,1,10,13]
theorem receipt270 : within s270 23 := by
  refine ⟨w270, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s270 w270 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s271 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060003050400060200040103020605070701040207050301
def w271 : List Move := [10,0,5,15,10,0,2,9,4,1,4,8,2,13,14,3,9,10,1,5,3,5,10]
theorem receipt271 : within s271 23 := by
  refine ⟨w271, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s271 w271 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s272 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918070104020400060201030004000305060605070207050301
def w272 : List Move := [3,13,9,10,6,10,0,5,10,14,10,12,9,13,2,13,10,11,9,7,2,8,9]
theorem receipt272 : within s272 23 := by
  refine ⟨w272, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s272 w272 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s273 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040006020701040200040103000305060705030107020605
def w273 : List Move := [9,13,2,9,4,10,15,9,13,8,4,13,0,1,13,7,10,14,9,13,15,9,2]
theorem receipt273 : within s273 23 := by
  refine ⟨w273, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s273 w273 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s275 : State := readSite 0x282b272a2b2b2629262a2827272a28262929242425242525221f1c21201d231e1a1b1918040006020300040101040207050600030605070207050301
def w275 : List Move := [11,6,13,15,11,15,3,14,2,3,15,3,5,12,15,14,4,8,6,2,12,3,7]
theorem receipt275 : within s275 23 := by
  refine ⟨w275, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s275 w275 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s276 : State := readSite 0x282b272a2b2b2629262a2827272a28262929242425242525221f1c21201d231e1a1b1918060204000605070201070503010402070305060003000401
def w276 : List Move := [14,3,14,3,13,6,11,7,6,2,15,5,14,12,15,4,8,6,2,4,7,4,3]
theorem receipt276 : within s276 23 := by
  refine ⟨w276, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s276 w276 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s281 : State := readSite 0x282a2b27272a2529242b282a2b2728262425292526262429221f1c21201d231e1a1b1918060003050705030102070104020400060605070204010300
def w281 : List Move := [12,3,15,1,14,15,11,7,11,4,0,10,9,15,14,12,14,3,9,11,15,6,12]
theorem receipt281 : within s281 23 := by
  refine ⟨w281, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s281 w281 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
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
def s295 : State := readSite 0x2a2b28272b2a2924262b272828272a2425262529292625241d23201c22211b1a1f1e1918030506000705030101030004020400060402070107020605
def w295 : List Move := [2,7,4,14,11,6,0,11,12,15,8,3,14,12,6,15,2,4,15,4,11,13,6]
theorem receipt295 : within s295 23 := by
  refine ⟨w295, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s295 w295 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s297 : State := readSite 0x2a2b28272b2a2924262b272828272a2425262529292625241d23201c22211b1a1f1e1918030506000602040002070104010300040605070203010705
def w297 : List Move := [2,7,11,6,7,4,14,0,12,11,8,12,2,15,12,15,4,7,13,14,4,14,4]
theorem receipt297 : within s297 23 := by
  refine ⟨w297, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s297 w297 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s298 : State := readSite 0x2a2b28272b2a2929252b2728272a282425262529262426241b23201c1d21221a1f1e1918070503010400060202060507010402070600030503000401
def w298 : List Move := [7,3,9,6,7,12,14,8,4,6,0,4,9,4,7,4,5,7,3,12,11,15,11]
theorem receipt298 : within s298 23 := by
  refine ⟨w298, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s298 w298 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s299 : State := readSite 0x2a2b28272b2a2929252b2728272a282425262529262426241b23201c1d21221a1f1e1918040207010605070205060003050301070401030004000602
def w299 : List Move := [3,6,15,14,4,1,7,5,14,12,15,13,14,15,1,12,15,6,8,4,11,12,11]
theorem receipt299 : within s299 23 := by
  refine ⟨w299, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s299 w299 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s301 : State := readSite 0x2a2b28272b2a2929252b2728272a282426262925242526241b23201c1d21221a1f1e1918040006020701040201070503000305060702060504010300
def w301 : List Move := [15,4,15,14,0,14,12,3,1,4,5,6,12,3,6,12,8,4,1,15,3,15,3]
theorem receipt301 : within s301 23 := by
  refine ⟨w301, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s301 w301 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s304 : State := readSite 0x2a2b28272b2a2929252b2728272a282426262925242526241b23201c1d21221a1f1e1918030004010402070105030107050702060600030504000602
def w304 : List Move := [2,7,11,15,11,4,15,0,11,15,12,8,12,7,2,15,13,11,7,3,6,15,12]
theorem receipt304 : within s304 23 := by
  refine ⟨w304, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s304 w304 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s327 : State := readSite 0x27282a282b2b26252928272a272a2b2629242526242429251b1d1f1e231a221c21201918030004010301070505060003020400060702060504020701
def w327 : List Move := [7,12,1,4,3,15,1,3,15,3,12,2,8,14,11,14,7,14,4,9,6,11,12]
theorem receipt327 : within s327 23 := by
  refine ⟨w327, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s327 w327 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s332 : State := readSite 0x27282b282b2b26252627272a282a2a2929242426242529251b1d1f1e231a221c21201918030506000401030002060507010705030400060204020701
def w332 : List Move := [11,4,3,10,6,4,10,12,6,3,4,0,15,3,4,14,5,11,4,9,3,4,11]
theorem receipt332 : within s332 23 := by
  refine ⟨w332, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s332 w332 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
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
def s341 : State := readSite 0x2b282a272a2b2529292b27282a27282626252425242429261a1d231f1c1e211b22201918040006020701040205070206010705030305060004010300
def w341 : List Move := [6,0,3,15,3,6,11,6,7,12,0,5,7,2,15,14,0,15,6,4,11,15]
theorem receipt341 : within s341 23 := by
  refine ⟨w341, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s341 w341 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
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
def s349 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918060003050400060202070104020605070705030104010300
def w349 : List Move := [12,15,12,14,3,8,6,4,14,10,6,13,3,8,12,7,9,12,3,14,3,7,12]
theorem receipt349 : within s349 23 := by
  refine ⟨w349, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s349 w349 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s351 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010701040201030004050702060602040003050600
def w351 : List Move := [1,3,12,3,6,12,0,11,7,6,4,3,1,13,12,14,9,12,15,11,4,6,12]
theorem receipt351 : within s351 23 := by
  refine ⟨w351, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s351 w351 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s352 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010402070101030004020605070602040003050600
def w352 : List Move := [3,14,15,14,11,4,11,15,2,15,9,5,14,11,4,9,0,4,6,7,6,4,3]
theorem receipt352 : within s352 23 := by
  refine ⟨w352, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s352 w352 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s353 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010401030002040006020605070402070103050600
def w353 : List Move := [1,6,12,11,14,12,6,0,12,7,12,1,6,13,15,14,7,12,9,6,11,15,12]
theorem receipt353 : within s353 23 := by
  refine ⟨w353, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s353 w353 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s354 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918060003050400060202070104000401030605070207050301
def w354 : List Move := [13,15,11,6,5,15,3,14,4,15,3,10,1,7,4,15,12,0,3,15,11,6,4]
theorem receipt354 : within s354 23 := by
  refine ⟨w354, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s354 w354 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s355 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070206050600030502070104020400060705030103000401
def w355 : List Move := [13,7,11,6,5,4,11,7,6,8,11,15,4,3,5,7,0,3,6,15,4]
theorem receipt355 : within s355 23 := by
  refine ⟨w355, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s355 w355 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s358 : State := readSite 0x2a272b2b282a26252627282b2a2827292625242929252424221b1e1f1d231a1c20211918040006020702060500040103000305060701040207050301
def w358 : List Move := [13,8,13,9,10,6,2,7,13,10,12,1,13,9,8,5,8,6,0,1,2,7,2]
theorem receipt358 : within s358 23 := by
  refine ⟨w358, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s358 w358 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s360 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030506000702060501070503010402070401030006020400
def w360 : List Move := [1,10,13,10,0,11,1,0,4,1,2,6,0,10,1,13,7,9,2,7,13,0,2]
theorem receipt360 : within s360 23 := by
  refine ⟨w360, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s360 w360 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s361 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030004010702060501040207020400060705030103050600
def w361 : List Move := [1,0,5,10,1,2,12,15,9,8,13,15,10,8,12,9,2,12,2,9,2,8,10]
theorem receipt361 : within s361 23 := by
  refine ⟨w361, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s361 w361 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s363 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918040103000600030501040207020400060702060507050301
def w363 : List Move := [13,0,13,9,12,15,1,5,1,5,15,0,13,10,12,2,9,12,8,2,9,5]
theorem receipt363 : within s363 23 := by
  refine ⟨w363, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s363 w363 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s365 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030004010602040002060507050301070305060007010402
def w365 : List Move := [1,8,2,5,2,0,5,3,13,8,4,8,3,0,10,8,1,8,12,2,12,2,0]
theorem receipt365 : within s365 23 := by
  refine ⟨w365, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s365 w365 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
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
def s378 : State := readSite 0x2b2a2728272a26292427282b2a2b282524292926252425261920231c1e221d1f211b1a18060204000402070102060507010705030600030504010300
def w378 : List Move := [8,1,15,5,8,12,9,5,1,13,1,0,12,9,13,10,15,5,1,6,2,1,13]
theorem receipt378 : within s378 23 := by
  refine ⟨w378, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s378 w378 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s381 : State := readSite 0x2a272b28272a24292527282b2a2b282625292924262425261920231f1e1c1d22211b1a18060003050401030002040006050702060705030104020701
def w381 : List Move := [8,12,6,13,6,12,15,3,4,6,11,9,11,15,6,4,0,4,1,14,11,12,11]
theorem receipt381 : within s381 23 := by
  refine ⟨w381, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s381 w381 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s384 : State := readSite 0x2b2b2a272b27252629272a2a282828262425292624252924201d1c211f23191e221b1a18070206050400060201030004050301070701040203050600
def w384 : List Move := [0,10,1,5,8,13,10,15,4,11,6,0,9,5,8,3,10,9,4,2,0,2]
theorem receipt384 : within s384 23 := by
  refine ⟨w384, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s384 w384 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s386 : State := readSite 0x2a282b28272b2625252a2728272b2a292929262426242425201d1c211f23191e221b1a18060003050602040005070206050301070402070104010300
def w386 : List Move := [6,4,15,5,4,11,9,4,15,1,11,7,6,5,14,3,7,2,8,4,7,6,4]
theorem receipt386 : within s386 23 := by
  refine ⟨w386, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s386 w386 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s388 : State := readSite 0x272a282b282a262525282b272a272b292929262426242425201d1c211f23191e221b1a18030506000401030001070503050702060402070106020400
def w388 : List Move := [4,15,11,1,14,8,14,12,14,5,3,15,10,6,4,11,14,3,7,10,15,13,6]
theorem receipt388 : within s388 23 := by
  refine ⟨w388, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s388 w388 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s390 : State := readSite 0x2b2b2a272b27252529272a2a2828282624252926262429241f1d1c211923201e221b1a18070503010702060502070104000305060401030004000602
def w390 : List Move := [13,10,13,6,1,13,15,0,2,0,4,9,2,14,9,13,2,7,13,1,10,1,15]
theorem receipt390 : within s390 23 := by
  refine ⟨w390, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s390 w390 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s391 : State := readSite 0x272a282b282a262424282b272b2a272929292524252626251f1d1c211923201e221b1a18040207010702060500060204050301070600030504010300
def w391 : List Move := [7,9,14,10,11,6,7,3,6,0,3,12,13,3,10,6,9,11,4,3,15,6,7]
theorem receipt391 : within s391 23 := by
  refine ⟨w391, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s391 w391 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s394 : State := readSite 0x2a282b28272b2624242a27282a272b2929292524252626251f1d1c211923201e221b1a18060507020400060200030506020701040301070504010300
def w394 : List Move := [5,10,0,10,13,12,0,9,3,14,2,8,1,8,4,2,5,9,14,8,11,0,2]
theorem receipt394 : within s394 23 := by
  refine ⟨w394, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s394 w394 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s395 : State := readSite 0x2a2a2b2a27282926262827272b2b282424292526292525241923201c1e211d1f221b1a18040207010702060505060003010705030300040106020400
def w395 : List Move := [15,2,6,12,9,6,12,15,12,14,5,12,7,14,13,15,11,15,13,0,3,6]
theorem receipt395 : within s395 23 := by
  refine ⟨w395, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s395 w395 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s396 : State := readSite 0x2a2a2b2a27282926262827272b2b282424292526292525241923201c1e211d1f221b1a18060204000701040205030107050702060401030003050600
def w396 : List Move := [3,4,3,15,12,9,15,11,2,11,1,11,15,3,6,0,4,11,1,12,6,11,0]
theorem receipt396 : within s396 23 := by
  refine ⟨w396, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s396 w396 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s397 : State := readSite 0x28272b2a2b2a2429252b282a2827272926262524252926241923201c1e211d1f221b1a18060003050402070100040103000602040605070207050301
def w397 : List Move := [3,12,15,11,13,3,12,7,6,2,5,1,6,12,14,7,4,7,0,12,6,7,3]
theorem receipt397 : within s397 23 := by
  refine ⟨w397, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s397 w397 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s399 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18040103000305060005070206050301070701040206020400
def w399 : List Move := [3,15,5,4,11,12,11,10,6,4,2,7,6,13,7,3,7,1,14,7,14,13,15]
theorem receipt399 : within s399 23 := by
  refine ⟨w399, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s399 w399 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s400 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18060003050301070501030004020701040702060506020400
def w400 : List Move := [7,6,3,15,14,10,12,8,14,11,9,4,6,11,2,13,11,14,12,6,0,14,3]
theorem receipt400 : within s400 23 := by
  refine ⟨w400, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s400 w400 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s401 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18040103000705030100060204010402070702060503050600
def w401 : List Move := [10,12,3,7,11,15,3,8,11,9,3,4,11,7,11,15,2,13,12,11,0,3,14]
theorem receipt401 : within s401 23 := by
  refine ⟨w401, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s401 w401 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s402 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18030506000602040005030107020701040605070203000401
def w402 : List Move := [5,0,1,10,12,7,1,0,5,12,9,7,1,2,7,13,3,10,13,10,1,8,2]
theorem receipt402 : within s402 23 := by
  refine ⟨w402, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s402 w402 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s406 : State := readSite 0x2a2a2a2b27272926292827282b2b282424292426262525251923201c1e211d1f221b1a18030506000402070105030107020605070400060203000401
def w406 : List Move := [9,10,4,11,13,1,5,2,0,4,10,15,1,13,1,12,13,3,8,1,5,9,5]
theorem receipt406 : within s406 23 := by
  refine ⟨w406, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s406 w406 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s407 : State := readSite 0x282b2728282a2524242a2b2b272a272625262929252924261923201c1e211d1f221b1a18060204000301070501040207050702060600030504010300
def w407 : List Move := [10,7,5,1,3,9,13,8,9,4,14,13,2,7,13,2,8,13,2,5,1,10,4]
theorem receipt407 : within s407 23 := by
  refine ⟨w407, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s407 w407 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s408 : State := readSite 0x272b282a2b2a2629292b282a2827272425262525242926241923201f1e1c1d21221b1a18060003050605070205030107000602040402070103000401
def w408 : List Move := [10,1,8,2,9,3,13,8,9,10,12,11,14,13,0,5,15,13,2,9,2,8,10]
theorem receipt408 : within s408 23 := by
  refine ⟨w408, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s408 w408 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s409 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18070206050400060202070104010705030305060004010300
def w409 : List Move := [4,11,7,4,7,1,4,13,7,3,1,15,12,15,8,14,11,14,15,9,5,14,15]
theorem receipt409 : within s409 23 := by
  refine ⟨w409, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s409 w409 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s413 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18060204000701040201030004020605070600030507050301
def w413 : List Move := [9,5,1,2,12,5,15,13,2,3,9,0,14,15,5,0,12,10,1,10,13,1,0]
theorem receipt413 : within s413 23 := by
  refine ⟨w413, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s413 w413 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s414 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18030506000701040205030107020605070602040003000401
def w414 : List Move := [2,8,6,8,10,13,8,4,9,8,11,13,8,10,1,13,4,1,15,14,2,13,1]
theorem receipt414 : within s414 23 := by
  refine ⟨w414, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s414 w414 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s415 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18030506000605070202040006010705030401030004020701
def w415 : List Move := [1,10,0,10,11,13,9,11,2,5,15,6,5,8,9,13,9,3,13,6,0,2,8]
theorem receipt415 : within s415 23 := by
  refine ⟨w415, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s415 w415 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s420 : State := readSite 0x2a2a2728272a29262428272b2b2b282424292926252525261922211c1e201d1f231b1a18040207010602040005030107050600030401030007020605
def w420 : List Move := [11,9,12,14,2,14,7,4,7,4,2,12,7,9,8,15,14,7,9,12,14,11,7]
theorem receipt420 : within s420 23 := by
  refine ⟨w420, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s420 w420 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s421 : State := readSite 0x2a2a272b2a2b2426262b2727282828292929242524252526211c19221b231d1f201e1a18060003050702060501040207010300040301070504000602
def w421 : List Move := [14,2,14,0,12,7,12,11,15,11,15,13,11,4,3,15,9,3,15,4,14,0,11]
theorem receipt421 : within s421 23 := by
  refine ⟨w421, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s421 w421 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s422 : State := readSite 0x2a2a272b2a2b2426262b2727282828292929242524252526211c19221b231d1f201e1a18040103000301070500030506010402070400060207020605
def w422 : List Move := [13,8,6,0,2,5,8,10,0,7,13,7,8,9,8,5,7,12,13,1,8,10,8]
theorem receipt422 : within s422 23 := by
  refine ⟨w422, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s422 w422 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s424 : State := readSite 0x2a2a272b2a2b2425252b27272828282929292625262424261b1c19221d23211f201e1a18030107050702060501040207000305060401030004000602
def w424 : List Move := [3,4,6,8,11,7,11,14,12,0,3,0,4,6,15,8,4,15,6,15,14,11,5]
theorem receipt424 : within s424 23 := by
  refine ⟨w424, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s424 w424 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s425 : State := readSite 0x2a2a272b2a2b2425252b27272828282929292625262424261b1c19221d23211f201e1a18030107050400060200030506010402070300040106050702
def w425 : List Move := [3,12,14,7,4,0,12,3,15,0,4,0,4,11,0,11,14,15,11,7,14,12,2]
theorem receipt425 : within s425 23 := by
  refine ⟨w425, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s425 w425 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s426 : State := readSite 0x272a28272b28292629272a2b2b2a282626252925252424241d22201b1f191c23211e1a18070104020702060501030004010705030602040003050600
def w426 : List Move := [14,4,7,12,10,3,6,3,1,14,8,5,15,3,15,6,12,11,7,0,12,1,3]
theorem receipt426 : within s426 23 := by
  refine ⟨w426, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s426 w426 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s427 : State := readSite 0x272a28272b28292629272a2b2b2a282626252925252424241d22201b1f191c23211e1a18070503010602040000040103020701040605070203050600
def w427 : List Move := [14,11,7,10,1,4,11,15,12,3,8,12,7,5,6,0,14,12,14,15,1,3,14]
theorem receipt427 : within s427 23 := by
  refine ⟨w427, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s427 w427 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s428 : State := readSite 0x2b2b2b2827272525242a272a28282a2429292624262926251d22201b1f191c23211e1a18040006020701040202060507050600030401030007050301
def w428 : List Move := [4,15,14,0,1,7,11,15,12,10,15,6,4,7,6,0,15,12,14,13,14,2,11]
theorem receipt428 : within s428 23 := by
  refine ⟨w428, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s428 w428 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s429 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18060003050605070202040006020701040705030104010300
def w429 : List Move := [6,5,10,9,5,2,12,8,2,8,7,10,0,1,10,13,11,0,14,0,4,0,1]
theorem receipt429 : within s429 23 := by
  refine ⟨w429, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s429 w429 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s430 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18040006020402070105030107000305060702060504010300
def w430 : List Move := [2,12,10,5,11,5,0,1,8,4,10,9,13,11,5,9,8,13,15,12,5,10,8]
theorem receipt430 : within s430 23 := by
  refine ⟨w430, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s430 w430 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s432 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18070503010602040000040103020701040605070203050600
def w432 : List Move := [11,2,9,8,13,0,10,9,3,0,6,0,13,2,4,10,15,13,8,13,2,5,3]
theorem receipt432 : within s432 23 := by
  refine ⟨w432, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s432 w432 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s433 : State := readSite 0x2b2b2b2827272624252a272a28282a2925242426292625291d22201b1f191c23211e1a18060507020602040002070104010300040705030106000305
def w433 : List Move := [5,14,9,0,15,2,9,0,10,0,4,10,0,5,11,0,15,14,10,8,2,1,13]
theorem receipt433 : within s433 23 := by
  refine ⟨w433, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s433 w433 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s440 : State := readSite 0x2828282a27272925252b272b2a2a2b2629262424292425261c21201d1b22191e231f1a18040006020605070200040103010705030305060004020701
def w440 : List Move := [9,5,15,9,13,9,11,13,0,13,6,1,10,13,0,1,10,12,9,6,2,7]
theorem receipt440 : within s440 23 := by
  refine ⟨w440, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s440 w440 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
#print axioms receipt1

def targets : List State := [s1,s3,s17,s18,s19,s20,s28,s36,s37,s38,s39,s47,s48,s50,s51,s53,s55,s56,s57,s58,s59,s60,s61,s62,s64,s65,s66,s67,s70,s74,s76,s77,s78,s80,s81,s82,s83,s87,s91,s92,s93,s95,s99,s100,s105,s106,s107,s108,s109,s112,s120,s121,s123,s125,s127,s129,s130,s132,s133,s137,s139,s140,s144,s145,s146,s148,s149,s150,s151,s152,s153,s154,s155,s156,s157,s158,s161,s162,s165,s166,s171,s172,s173,s175,s176,s177,s178,s179,s183,s187,s189,s192,s193,s194,s195,s196,s197,s198,s199,s200,s202,s203,s208,s213,s214,s220,s221,s222,s224,s230,s233,s235,s242,s243,s247,s248,s249,s250,s251,s253,s254,s255,s256,s257,s258,s259,s260,s261,s262,s264,s267,s268,s269,s270,s271,s272,s273,s275,s276,s281,s289,s290,s295,s297,s298,s299,s301,s304,s327,s332,s335,s336,s341,s345,s346,s349,s351,s352,s353,s354,s355,s358,s360,s361,s363,s365,s370,s372,s374,s377,s378,s381,s384,s386,s388,s390,s391,s394,s395,s396,s397,s399,s400,s401,s402,s406,s407,s408,s409,s413,s414,s415,s420,s421,s422,s424,s425,s426,s427,s428,s429,s430,s432,s433,s440]
theorem allCovered : ∀ s ∈ targets, within s 23 := by
  unfold targets
  exact List.forall_mem_cons.mpr ⟨receipt1, List.forall_mem_cons.mpr ⟨receipt3, List.forall_mem_cons.mpr ⟨receipt17, List.forall_mem_cons.mpr ⟨receipt18, List.forall_mem_cons.mpr ⟨receipt19, List.forall_mem_cons.mpr ⟨receipt20, List.forall_mem_cons.mpr ⟨receipt28, List.forall_mem_cons.mpr ⟨receipt36, List.forall_mem_cons.mpr ⟨receipt37, List.forall_mem_cons.mpr ⟨receipt38, List.forall_mem_cons.mpr ⟨receipt39, List.forall_mem_cons.mpr ⟨receipt47, List.forall_mem_cons.mpr ⟨receipt48, List.forall_mem_cons.mpr ⟨receipt50, List.forall_mem_cons.mpr ⟨receipt51, List.forall_mem_cons.mpr ⟨receipt53, List.forall_mem_cons.mpr ⟨receipt55, List.forall_mem_cons.mpr ⟨receipt56, List.forall_mem_cons.mpr ⟨receipt57, List.forall_mem_cons.mpr ⟨receipt58, List.forall_mem_cons.mpr ⟨receipt59, List.forall_mem_cons.mpr ⟨receipt60, List.forall_mem_cons.mpr ⟨receipt61, List.forall_mem_cons.mpr ⟨receipt62, List.forall_mem_cons.mpr ⟨receipt64, List.forall_mem_cons.mpr ⟨receipt65, List.forall_mem_cons.mpr ⟨receipt66, List.forall_mem_cons.mpr ⟨receipt67, List.forall_mem_cons.mpr ⟨receipt70, List.forall_mem_cons.mpr ⟨receipt74, List.forall_mem_cons.mpr ⟨receipt76, List.forall_mem_cons.mpr ⟨receipt77, List.forall_mem_cons.mpr ⟨receipt78, List.forall_mem_cons.mpr ⟨receipt80, List.forall_mem_cons.mpr ⟨receipt81, List.forall_mem_cons.mpr ⟨receipt82, List.forall_mem_cons.mpr ⟨receipt83, List.forall_mem_cons.mpr ⟨receipt87, List.forall_mem_cons.mpr ⟨receipt91, List.forall_mem_cons.mpr ⟨receipt92, List.forall_mem_cons.mpr ⟨receipt93, List.forall_mem_cons.mpr ⟨receipt95, List.forall_mem_cons.mpr ⟨receipt99, List.forall_mem_cons.mpr ⟨receipt100, List.forall_mem_cons.mpr ⟨receipt105, List.forall_mem_cons.mpr ⟨receipt106, List.forall_mem_cons.mpr ⟨receipt107, List.forall_mem_cons.mpr ⟨receipt108, List.forall_mem_cons.mpr ⟨receipt109, List.forall_mem_cons.mpr ⟨receipt112, List.forall_mem_cons.mpr ⟨receipt120, List.forall_mem_cons.mpr ⟨receipt121, List.forall_mem_cons.mpr ⟨receipt123, List.forall_mem_cons.mpr ⟨receipt125, List.forall_mem_cons.mpr ⟨receipt127, List.forall_mem_cons.mpr ⟨receipt129, List.forall_mem_cons.mpr ⟨receipt130, List.forall_mem_cons.mpr ⟨receipt132, List.forall_mem_cons.mpr ⟨receipt133, List.forall_mem_cons.mpr ⟨receipt137, List.forall_mem_cons.mpr ⟨receipt139, List.forall_mem_cons.mpr ⟨receipt140, List.forall_mem_cons.mpr ⟨receipt144, List.forall_mem_cons.mpr ⟨receipt145, List.forall_mem_cons.mpr ⟨receipt146, List.forall_mem_cons.mpr ⟨receipt148, List.forall_mem_cons.mpr ⟨receipt149, List.forall_mem_cons.mpr ⟨receipt150, List.forall_mem_cons.mpr ⟨receipt151, List.forall_mem_cons.mpr ⟨receipt152, List.forall_mem_cons.mpr ⟨receipt153, List.forall_mem_cons.mpr ⟨receipt154, List.forall_mem_cons.mpr ⟨receipt155, List.forall_mem_cons.mpr ⟨receipt156, List.forall_mem_cons.mpr ⟨receipt157, List.forall_mem_cons.mpr ⟨receipt158, List.forall_mem_cons.mpr ⟨receipt161, List.forall_mem_cons.mpr ⟨receipt162, List.forall_mem_cons.mpr ⟨receipt165, List.forall_mem_cons.mpr ⟨receipt166, List.forall_mem_cons.mpr ⟨receipt171, List.forall_mem_cons.mpr ⟨receipt172, List.forall_mem_cons.mpr ⟨receipt173, List.forall_mem_cons.mpr ⟨receipt175, List.forall_mem_cons.mpr ⟨receipt176, List.forall_mem_cons.mpr ⟨receipt177, List.forall_mem_cons.mpr ⟨receipt178, List.forall_mem_cons.mpr ⟨receipt179, List.forall_mem_cons.mpr ⟨receipt183, List.forall_mem_cons.mpr ⟨receipt187, List.forall_mem_cons.mpr ⟨receipt189, List.forall_mem_cons.mpr ⟨receipt192, List.forall_mem_cons.mpr ⟨receipt193, List.forall_mem_cons.mpr ⟨receipt194, List.forall_mem_cons.mpr ⟨receipt195, List.forall_mem_cons.mpr ⟨receipt196, List.forall_mem_cons.mpr ⟨receipt197, List.forall_mem_cons.mpr ⟨receipt198, List.forall_mem_cons.mpr ⟨receipt199, List.forall_mem_cons.mpr ⟨receipt200, List.forall_mem_cons.mpr ⟨receipt202, List.forall_mem_cons.mpr ⟨receipt203, List.forall_mem_cons.mpr ⟨receipt208, List.forall_mem_cons.mpr ⟨receipt213, List.forall_mem_cons.mpr ⟨receipt214, List.forall_mem_cons.mpr ⟨receipt220, List.forall_mem_cons.mpr ⟨receipt221, List.forall_mem_cons.mpr ⟨receipt222, List.forall_mem_cons.mpr ⟨receipt224, List.forall_mem_cons.mpr ⟨receipt230, List.forall_mem_cons.mpr ⟨receipt233, List.forall_mem_cons.mpr ⟨receipt235, List.forall_mem_cons.mpr ⟨receipt242, List.forall_mem_cons.mpr ⟨receipt243, List.forall_mem_cons.mpr ⟨receipt247, List.forall_mem_cons.mpr ⟨receipt248, List.forall_mem_cons.mpr ⟨receipt249, List.forall_mem_cons.mpr ⟨receipt250, List.forall_mem_cons.mpr ⟨receipt251, List.forall_mem_cons.mpr ⟨receipt253, List.forall_mem_cons.mpr ⟨receipt254, List.forall_mem_cons.mpr ⟨receipt255, List.forall_mem_cons.mpr ⟨receipt256, List.forall_mem_cons.mpr ⟨receipt257, List.forall_mem_cons.mpr ⟨receipt258, List.forall_mem_cons.mpr ⟨receipt259, List.forall_mem_cons.mpr ⟨receipt260, List.forall_mem_cons.mpr ⟨receipt261, List.forall_mem_cons.mpr ⟨receipt262, List.forall_mem_cons.mpr ⟨receipt264, List.forall_mem_cons.mpr ⟨receipt267, List.forall_mem_cons.mpr ⟨receipt268, List.forall_mem_cons.mpr ⟨receipt269, List.forall_mem_cons.mpr ⟨receipt270, List.forall_mem_cons.mpr ⟨receipt271, List.forall_mem_cons.mpr ⟨receipt272, List.forall_mem_cons.mpr ⟨receipt273, List.forall_mem_cons.mpr ⟨receipt275, List.forall_mem_cons.mpr ⟨receipt276, List.forall_mem_cons.mpr ⟨receipt281, List.forall_mem_cons.mpr ⟨receipt289, List.forall_mem_cons.mpr ⟨receipt290, List.forall_mem_cons.mpr ⟨receipt295, List.forall_mem_cons.mpr ⟨receipt297, List.forall_mem_cons.mpr ⟨receipt298, List.forall_mem_cons.mpr ⟨receipt299, List.forall_mem_cons.mpr ⟨receipt301, List.forall_mem_cons.mpr ⟨receipt304, List.forall_mem_cons.mpr ⟨receipt327, List.forall_mem_cons.mpr ⟨receipt332, List.forall_mem_cons.mpr ⟨receipt335, List.forall_mem_cons.mpr ⟨receipt336, List.forall_mem_cons.mpr ⟨receipt341, List.forall_mem_cons.mpr ⟨receipt345, List.forall_mem_cons.mpr ⟨receipt346, List.forall_mem_cons.mpr ⟨receipt349, List.forall_mem_cons.mpr ⟨receipt351, List.forall_mem_cons.mpr ⟨receipt352, List.forall_mem_cons.mpr ⟨receipt353, List.forall_mem_cons.mpr ⟨receipt354, List.forall_mem_cons.mpr ⟨receipt355, List.forall_mem_cons.mpr ⟨receipt358, List.forall_mem_cons.mpr ⟨receipt360, List.forall_mem_cons.mpr ⟨receipt361, List.forall_mem_cons.mpr ⟨receipt363, List.forall_mem_cons.mpr ⟨receipt365, List.forall_mem_cons.mpr ⟨receipt370, List.forall_mem_cons.mpr ⟨receipt372, List.forall_mem_cons.mpr ⟨receipt374, List.forall_mem_cons.mpr ⟨receipt377, List.forall_mem_cons.mpr ⟨receipt378, List.forall_mem_cons.mpr ⟨receipt381, List.forall_mem_cons.mpr ⟨receipt384, List.forall_mem_cons.mpr ⟨receipt386, List.forall_mem_cons.mpr ⟨receipt388, List.forall_mem_cons.mpr ⟨receipt390, List.forall_mem_cons.mpr ⟨receipt391, List.forall_mem_cons.mpr ⟨receipt394, List.forall_mem_cons.mpr ⟨receipt395, List.forall_mem_cons.mpr ⟨receipt396, List.forall_mem_cons.mpr ⟨receipt397, List.forall_mem_cons.mpr ⟨receipt399, List.forall_mem_cons.mpr ⟨receipt400, List.forall_mem_cons.mpr ⟨receipt401, List.forall_mem_cons.mpr ⟨receipt402, List.forall_mem_cons.mpr ⟨receipt406, List.forall_mem_cons.mpr ⟨receipt407, List.forall_mem_cons.mpr ⟨receipt408, List.forall_mem_cons.mpr ⟨receipt409, List.forall_mem_cons.mpr ⟨receipt413, List.forall_mem_cons.mpr ⟨receipt414, List.forall_mem_cons.mpr ⟨receipt415, List.forall_mem_cons.mpr ⟨receipt420, List.forall_mem_cons.mpr ⟨receipt421, List.forall_mem_cons.mpr ⟨receipt422, List.forall_mem_cons.mpr ⟨receipt424, List.forall_mem_cons.mpr ⟨receipt425, List.forall_mem_cons.mpr ⟨receipt426, List.forall_mem_cons.mpr ⟨receipt427, List.forall_mem_cons.mpr ⟨receipt428, List.forall_mem_cons.mpr ⟨receipt429, List.forall_mem_cons.mpr ⟨receipt430, List.forall_mem_cons.mpr ⟨receipt432, List.forall_mem_cons.mpr ⟨receipt433, List.forall_mem_cons.mpr ⟨receipt440, (by simp)⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩
#print axioms allCovered
end Fto.Construct23.Indexed205.Part0
