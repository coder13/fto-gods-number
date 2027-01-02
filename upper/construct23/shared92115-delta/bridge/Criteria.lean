import Shared92020Glue
import Shared92020Masks
import FixedBodyCriterion
import BridgePart0
import BridgePart1
import BridgePart2
import BridgePart3
import BridgePart4
import BridgePart5
import BridgePart6
import BridgePart7
import BridgePart8
import BridgePart9
import BridgePart10
import BridgePart11
import BridgePart12
import BridgePart13
import BridgePart14
import BridgePart15
namespace Fto.Construct23.Shared92115Bridge
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion
open Fto.Construct23.Shared92020Glue Fto.Construct23.Shared92020Masks
set_option maxHeartbeats 30000000
set_option maxRecDepth 8192
def added0 : List Nat := []
def remaining0 : List Nat := []
theorem partitionDelta0 : (holes0.filter (fun k => !(added0.contains k))) = remaining0 := by decide +kernel
theorem addedSubset0 : ∀ k ∈ added0, k ∈ holes0 := by decide +kernel
theorem delta0 (i : Fin 11520) (h : i.val ∈ added0) :
    within (join body0 (corner i)) 23 := by
  simp [added0] at h
theorem criterion0 (bs : List (RangeBatch body0 23))
    (shape : rangeShape bs = plan0) :
    (∀ i : Fin 11520, i.val ∈ remaining0 → legal (join body0 (corner i)) →
       within (join body0 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body0 → within s 23 := by
  apply deltaCriterion body0 bs holes0 (added0) (remaining0)
  · intro i
    have hit : (mask0).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned0 i.val
    rw [← partition0 i]
    cases h : (mask0).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta0 i hi
def added1 : List Nat := [7829,10700]
def remaining1 : List Nat := [8454,9505,9725]
theorem partitionDelta1 : (holes1.filter (fun k => !(added1.contains k))) = remaining1 := by decide +kernel
theorem addedSubset1 : ∀ k ∈ added1, k ∈ holes1 := by decide +kernel
theorem delta1 (i : Fin 11520) (h : i.val ∈ added1) :
    within (join body1 (corner i)) 23 := by
  have choices : i.val = 7829 ∨ i.val = 10700:= by
    simpa only [added1, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h
  · have e : i = ⟨7829, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked19349
  · have e : i = ⟨10700, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked22220
theorem criterion1 (bs : List (RangeBatch body1 23))
    (shape : rangeShape bs = plan1) :
    (∀ i : Fin 11520, i.val ∈ remaining1 → legal (join body1 (corner i)) →
       within (join body1 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body1 → within s 23 := by
  apply deltaCriterion body1 bs holes1 (added1) (remaining1)
  · intro i
    have hit : (mask1).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned1 i.val
    rw [← partition1 i]
    cases h : (mask1).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta1 i hi
def added2 : List Nat := []
def remaining2 : List Nat := [2211,7777]
theorem partitionDelta2 : (holes2.filter (fun k => !(added2.contains k))) = remaining2 := by decide +kernel
theorem addedSubset2 : ∀ k ∈ added2, k ∈ holes2 := by decide +kernel
theorem delta2 (i : Fin 11520) (h : i.val ∈ added2) :
    within (join body2 (corner i)) 23 := by
  simp [added2] at h
theorem criterion2 (bs : List (RangeBatch body2 23))
    (shape : rangeShape bs = plan2) :
    (∀ i : Fin 11520, i.val ∈ remaining2 → legal (join body2 (corner i)) →
       within (join body2 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body2 → within s 23 := by
  apply deltaCriterion body2 bs holes2 (added2) (remaining2)
  · intro i
    have hit : (mask2).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned2 i.val
    rw [← partition2 i]
    cases h : (mask2).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta2 i hi
def added3 : List Nat := [2628,3881,3969,4138,4170,4176,4322,4810,6034,6048,6064,6336,6424,6646,6670,7333,7355,7933,8094,8832,8835,8866,8897,9084,9092,9531,10058,10954]
def remaining3 : List Nat := [4132,4220,4423,6345,8662,8782,9600,10615,10661,10870,11032]
theorem partitionDelta3 : (holes3.filter (fun k => !(added3.contains k))) = remaining3 := by decide +kernel
theorem addedSubset3 : ∀ k ∈ added3, k ∈ holes3 := by decide +kernel
theorem delta3 (i : Fin 11520) (h : i.val ∈ added3) :
    within (join body3 (corner i)) 23 := by
  have choices : i.val = 2628 ∨ i.val = 3881 ∨ i.val = 3969 ∨ i.val = 4138 ∨ i.val = 4170 ∨ i.val = 4176 ∨ i.val = 4322 ∨ i.val = 4810 ∨ i.val = 6034 ∨ i.val = 6048 ∨ i.val = 6064 ∨ i.val = 6336 ∨ i.val = 6424 ∨ i.val = 6646 ∨ i.val = 6670 ∨ i.val = 7333 ∨ i.val = 7355 ∨ i.val = 7933 ∨ i.val = 8094 ∨ i.val = 8832 ∨ i.val = 8835 ∨ i.val = 8866 ∨ i.val = 8897 ∨ i.val = 9084 ∨ i.val = 9092 ∨ i.val = 9531 ∨ i.val = 10058 ∨ i.val = 10954:= by
    simpa only [added3, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · have e : i = ⟨2628, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked37188
  · have e : i = ⟨3881, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38441
  · have e : i = ⟨3969, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38529
  · have e : i = ⟨4138, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38698
  · have e : i = ⟨4170, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked38730
  · have e : i = ⟨4176, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked38736
  · have e : i = ⟨4322, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked38882
  · have e : i = ⟨4810, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked39370
  · have e : i = ⟨6034, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked40594
  · have e : i = ⟨6048, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked40608
  · have e : i = ⟨6064, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked40624
  · have e : i = ⟨6336, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked40896
  · have e : i = ⟨6424, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked40984
  · have e : i = ⟨6646, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked41206
  · have e : i = ⟨6670, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked41230
  · have e : i = ⟨7333, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked41893
  · have e : i = ⟨7355, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked41915
  · have e : i = ⟨7933, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked42493
  · have e : i = ⟨8094, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked42654
  · have e : i = ⟨8832, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked43392
  · have e : i = ⟨8835, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked43395
  · have e : i = ⟨8866, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked43426
  · have e : i = ⟨8897, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked43457
  · have e : i = ⟨9084, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked43644
  · have e : i = ⟨9092, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked43652
  · have e : i = ⟨9531, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked44091
  · have e : i = ⟨10058, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked44618
  · have e : i = ⟨10954, by decide⟩ := Fin.ext h
    subst i
    exact Part4.linked45514
theorem criterion3 (bs : List (RangeBatch body3 23))
    (shape : rangeShape bs = plan3) :
    (∀ i : Fin 11520, i.val ∈ remaining3 → legal (join body3 (corner i)) →
       within (join body3 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body3 → within s 23 := by
  apply deltaCriterion body3 bs holes3 (added3) (remaining3)
  · intro i
    have hit : (mask3).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned3 i.val
    rw [← partition3 i]
    cases h : (mask3).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta3 i hi
def added4 : List Nat := [7381,7581]
def remaining4 : List Nat := [7664,9506,9559]
theorem partitionDelta4 : (holes4.filter (fun k => !(added4.contains k))) = remaining4 := by decide +kernel
theorem addedSubset4 : ∀ k ∈ added4, k ∈ holes4 := by decide +kernel
theorem delta4 (i : Fin 11520) (h : i.val ∈ added4) :
    within (join body4 (corner i)) 23 := by
  have choices : i.val = 7381 ∨ i.val = 7581:= by
    simpa only [added4, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h
  · have e : i = ⟨7381, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked53461
  · have e : i = ⟨7581, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked53661
theorem criterion4 (bs : List (RangeBatch body4 23))
    (shape : rangeShape bs = plan4) :
    (∀ i : Fin 11520, i.val ∈ remaining4 → legal (join body4 (corner i)) →
       within (join body4 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body4 → within s 23 := by
  apply deltaCriterion body4 bs holes4 (added4) (remaining4)
  · intro i
    have hit : (mask4).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned4 i.val
    rw [← partition4 i]
    cases h : (mask4).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta4 i hi
def added5 : List Nat := [63,97,326,871,2681,5091,5765,6797,6849,6880,7336,7588,8060,9819,10082,10117,10962,11208]
def remaining5 : List Nat := [228,5096,6024,6989,7939,8348,8553,8881,9649,9857,9891,11484]
theorem partitionDelta5 : (holes5.filter (fun k => !(added5.contains k))) = remaining5 := by decide +kernel
theorem addedSubset5 : ∀ k ∈ added5, k ∈ holes5 := by decide +kernel
theorem delta5 (i : Fin 11520) (h : i.val ∈ added5) :
    within (join body5 (corner i)) 23 := by
  have choices : i.val = 63 ∨ i.val = 97 ∨ i.val = 326 ∨ i.val = 871 ∨ i.val = 2681 ∨ i.val = 5091 ∨ i.val = 5765 ∨ i.val = 6797 ∨ i.val = 6849 ∨ i.val = 6880 ∨ i.val = 7336 ∨ i.val = 7588 ∨ i.val = 8060 ∨ i.val = 9819 ∨ i.val = 10082 ∨ i.val = 10117 ∨ i.val = 10962 ∨ i.val = 11208:= by
    simpa only [added5, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · have e : i = ⟨63, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked57663
  · have e : i = ⟨97, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked57697
  · have e : i = ⟨326, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked57926
  · have e : i = ⟨871, by decide⟩ := Fin.ext h
    subst i
    exact Part5.linked58471
  · have e : i = ⟨2681, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked60281
  · have e : i = ⟨5091, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked62691
  · have e : i = ⟨5765, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked63365
  · have e : i = ⟨6797, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked64397
  · have e : i = ⟨6849, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked64449
  · have e : i = ⟨6880, by decide⟩ := Fin.ext h
    subst i
    exact Part6.linked64480
  · have e : i = ⟨7336, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked64936
  · have e : i = ⟨7588, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked65188
  · have e : i = ⟨8060, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked65660
  · have e : i = ⟨9819, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked67419
  · have e : i = ⟨10082, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked67682
  · have e : i = ⟨10117, by decide⟩ := Fin.ext h
    subst i
    exact Part7.linked67717
  · have e : i = ⟨10962, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked68562
  · have e : i = ⟨11208, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked68808
theorem criterion5 (bs : List (RangeBatch body5 23))
    (shape : rangeShape bs = plan5) :
    (∀ i : Fin 11520, i.val ∈ remaining5 → legal (join body5 (corner i)) →
       within (join body5 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body5 → within s 23 := by
  apply deltaCriterion body5 bs holes5 (added5) (remaining5)
  · intro i
    have hit : (mask5).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned5 i.val
    rw [← partition5 i]
    cases h : (mask5).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta5 i hi
def added6 : List Nat := [265,1248,1351,2189,3091,3197,5094,5287,5435,5459,5503,6990,7113,7157,8017,8869,10927]
def remaining6 : List Nat := [52,1232,4927,5013,5131,5155,9401]
theorem partitionDelta6 : (holes6.filter (fun k => !(added6.contains k))) = remaining6 := by decide +kernel
theorem addedSubset6 : ∀ k ∈ added6, k ∈ holes6 := by decide +kernel
theorem delta6 (i : Fin 11520) (h : i.val ∈ added6) :
    within (join body6 (corner i)) 23 := by
  have choices : i.val = 265 ∨ i.val = 1248 ∨ i.val = 1351 ∨ i.val = 2189 ∨ i.val = 3091 ∨ i.val = 3197 ∨ i.val = 5094 ∨ i.val = 5287 ∨ i.val = 5435 ∨ i.val = 5459 ∨ i.val = 5503 ∨ i.val = 6990 ∨ i.val = 7113 ∨ i.val = 7157 ∨ i.val = 8017 ∨ i.val = 8869 ∨ i.val = 10927:= by
    simpa only [added6, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · have e : i = ⟨265, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked69385
  · have e : i = ⟨1248, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked70368
  · have e : i = ⟨1351, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked70471
  · have e : i = ⟨2189, by decide⟩ := Fin.ext h
    subst i
    exact Part8.linked71309
  · have e : i = ⟨3091, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked72211
  · have e : i = ⟨3197, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked72317
  · have e : i = ⟨5094, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked74214
  · have e : i = ⟨5287, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked74407
  · have e : i = ⟨5435, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked74555
  · have e : i = ⟨5459, by decide⟩ := Fin.ext h
    subst i
    exact Part9.linked74579
  · have e : i = ⟨5503, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked74623
  · have e : i = ⟨6990, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked76110
  · have e : i = ⟨7113, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked76233
  · have e : i = ⟨7157, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked76277
  · have e : i = ⟨8017, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked77137
  · have e : i = ⟨8869, by decide⟩ := Fin.ext h
    subst i
    exact Part10.linked77989
  · have e : i = ⟨10927, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked80047
theorem criterion6 (bs : List (RangeBatch body6 23))
    (shape : rangeShape bs = plan6) :
    (∀ i : Fin 11520, i.val ∈ remaining6 → legal (join body6 (corner i)) →
       within (join body6 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body6 → within s 23 := by
  apply deltaCriterion body6 bs holes6 (added6) (remaining6)
  · intro i
    have hit : (mask6).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned6 i.val
    rw [← partition6 i]
    cases h : (mask6).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta6 i hi
def added7 : List Nat := [220,472,593,882,1334,1436,1535,2300,2390,3290,4782,5270,6272,6328,7278,7677,7990,8272,8325,8942,8998,9174,9378,10352,10430,10496,10600,11020]
def remaining7 : List Nat := [1528,3242,8270,8515,9008,9594,10096]
theorem partitionDelta7 : (holes7.filter (fun k => !(added7.contains k))) = remaining7 := by decide +kernel
theorem addedSubset7 : ∀ k ∈ added7, k ∈ holes7 := by decide +kernel
theorem delta7 (i : Fin 11520) (h : i.val ∈ added7) :
    within (join body7 (corner i)) 23 := by
  have choices : i.val = 220 ∨ i.val = 472 ∨ i.val = 593 ∨ i.val = 882 ∨ i.val = 1334 ∨ i.val = 1436 ∨ i.val = 1535 ∨ i.val = 2300 ∨ i.val = 2390 ∨ i.val = 3290 ∨ i.val = 4782 ∨ i.val = 5270 ∨ i.val = 6272 ∨ i.val = 6328 ∨ i.val = 7278 ∨ i.val = 7677 ∨ i.val = 7990 ∨ i.val = 8272 ∨ i.val = 8325 ∨ i.val = 8942 ∨ i.val = 8998 ∨ i.val = 9174 ∨ i.val = 9378 ∨ i.val = 10352 ∨ i.val = 10430 ∨ i.val = 10496 ∨ i.val = 10600 ∨ i.val = 11020:= by
    simpa only [added7, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · have e : i = ⟨220, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked80860
  · have e : i = ⟨472, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked81112
  · have e : i = ⟨593, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked81233
  · have e : i = ⟨882, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked81522
  · have e : i = ⟨1334, by decide⟩ := Fin.ext h
    subst i
    exact Part11.linked81974
  · have e : i = ⟨1436, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked82076
  · have e : i = ⟨1535, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked82175
  · have e : i = ⟨2300, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked82940
  · have e : i = ⟨2390, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked83030
  · have e : i = ⟨3290, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked83930
  · have e : i = ⟨4782, by decide⟩ := Fin.ext h
    subst i
    exact Part12.linked85422
  · have e : i = ⟨5270, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked85910
  · have e : i = ⟨6272, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked86912
  · have e : i = ⟨6328, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked86968
  · have e : i = ⟨7278, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked87918
  · have e : i = ⟨7677, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked88317
  · have e : i = ⟨7990, by decide⟩ := Fin.ext h
    subst i
    exact Part13.linked88630
  · have e : i = ⟨8272, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked88912
  · have e : i = ⟨8325, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked88965
  · have e : i = ⟨8942, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked89582
  · have e : i = ⟨8998, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked89638
  · have e : i = ⟨9174, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked89814
  · have e : i = ⟨9378, by decide⟩ := Fin.ext h
    subst i
    exact Part14.linked90018
  · have e : i = ⟨10352, by decide⟩ := Fin.ext h
    subst i
    exact Part15.linked90992
  · have e : i = ⟨10430, by decide⟩ := Fin.ext h
    subst i
    exact Part15.linked91070
  · have e : i = ⟨10496, by decide⟩ := Fin.ext h
    subst i
    exact Part15.linked91136
  · have e : i = ⟨10600, by decide⟩ := Fin.ext h
    subst i
    exact Part15.linked91240
  · have e : i = ⟨11020, by decide⟩ := Fin.ext h
    subst i
    exact Part15.linked91660
theorem criterion7 (bs : List (RangeBatch body7 23))
    (shape : rangeShape bs = plan7) :
    (∀ i : Fin 11520, i.val ∈ remaining7 → legal (join body7 (corner i)) →
       within (join body7 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body7 → within s 23 := by
  apply deltaCriterion body7 bs holes7 (added7) (remaining7)
  · intro i
    have hit : (mask7).testBit i.val = true ↔ rangeHit bs i := by
      rw [rangeHit_shape, shape]
      exact planned7 i.val
    rw [← partition7 i]
    cases h : (mask7).testBit i.val <;> simp_all
  · decide +kernel
  · intro i hi _
    exact delta7 i hi
#print axioms criterion1
end Fto.Construct23.Shared92115Bridge
