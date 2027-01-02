import Shared92115Criteria
import FinalBridge0
import FinalBridge1
import FinalBridge2
import FinalBridge3
namespace Fto.Construct23.SharedFinalBridge
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion
open Fto.Construct23.Shared92020Glue Fto.Construct23.Shared92020Masks Fto.Construct23.Shared92115Bridge
set_option maxHeartbeats 30000000
def added0 : List Nat := []
def remaining0 : List Nat := []
theorem partition0 : (Shared92115Bridge.remaining0.filter (fun k => !(added0.contains k))) = remaining0 := by decide +kernel
theorem subset0 : ∀ k ∈ added0, k ∈ Shared92115Bridge.remaining0 := by decide +kernel
theorem delta0 (i : Fin 11520) (h : i.val ∈ added0) : within (join body0 (corner i)) 23 := by
  simp [added0] at h
theorem criterion0 (bs : List (RangeBatch body0 23)) (shape : rangeShape bs = plan0) :
    (∀ i : Fin 11520, i.val ∈ remaining0 → legal (join body0 (corner i)) → within (join body0 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body0 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion0 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining0, k ∈ added0 ∨ k ∈ remaining0 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta0 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion0 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining0 := by
        have e := partition0
        have m : i.val ∈ Shared92115Bridge.remaining0.filter (fun k => !(added0.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added1 : List Nat := [9505]
def remaining1 : List Nat := [8454,9725]
theorem partition1 : (Shared92115Bridge.remaining1.filter (fun k => !(added1.contains k))) = remaining1 := by decide +kernel
theorem subset1 : ∀ k ∈ added1, k ∈ Shared92115Bridge.remaining1 := by decide +kernel
theorem delta1 (i : Fin 11520) (h : i.val ∈ added1) : within (join body1 (corner i)) 23 := by
  have choices : i.val = 9505:= by
    simpa only [added1, List.mem_cons, List.not_mem_nil, or_false] using h
  have hEq := choices
  have e : i = ⟨9505, by decide⟩ := Fin.ext hEq
  subst i
  exact Part0.linked21025
theorem criterion1 (bs : List (RangeBatch body1 23)) (shape : rangeShape bs = plan1) :
    (∀ i : Fin 11520, i.val ∈ remaining1 → legal (join body1 (corner i)) → within (join body1 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body1 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion1 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining1, k ∈ added1 ∨ k ∈ remaining1 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta1 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion1 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining1 := by
        have e := partition1
        have m : i.val ∈ Shared92115Bridge.remaining1.filter (fun k => !(added1.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added2 : List Nat := []
def remaining2 : List Nat := [2211,7777]
theorem partition2 : (Shared92115Bridge.remaining2.filter (fun k => !(added2.contains k))) = remaining2 := by decide +kernel
theorem subset2 : ∀ k ∈ added2, k ∈ Shared92115Bridge.remaining2 := by decide +kernel
theorem delta2 (i : Fin 11520) (h : i.val ∈ added2) : within (join body2 (corner i)) 23 := by
  simp [added2] at h
theorem criterion2 (bs : List (RangeBatch body2 23)) (shape : rangeShape bs = plan2) :
    (∀ i : Fin 11520, i.val ∈ remaining2 → legal (join body2 (corner i)) → within (join body2 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body2 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion2 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining2, k ∈ added2 ∨ k ∈ remaining2 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta2 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion2 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining2 := by
        have e := partition2
        have m : i.val ∈ Shared92115Bridge.remaining2.filter (fun k => !(added2.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added3 : List Nat := [4132,4220,4423,6345,8662,8782,9600,10661,10870,11032]
def remaining3 : List Nat := [10615]
theorem partition3 : (Shared92115Bridge.remaining3.filter (fun k => !(added3.contains k))) = remaining3 := by decide +kernel
theorem subset3 : ∀ k ∈ added3, k ∈ Shared92115Bridge.remaining3 := by decide +kernel
theorem delta3 (i : Fin 11520) (h : i.val ∈ added3) : within (join body3 (corner i)) 23 := by
  have choices : i.val = 4132 ∨ i.val = 4220 ∨ i.val = 4423 ∨ i.val = 6345 ∨ i.val = 8662 ∨ i.val = 8782 ∨ i.val = 9600 ∨ i.val = 10661 ∨ i.val = 10870 ∨ i.val = 11032:= by
    simpa only [added3, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h | h | h | h | h
  · have e : i = ⟨4132, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38692
  · have e : i = ⟨4220, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38780
  · have e : i = ⟨4423, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked38983
  · have e : i = ⟨6345, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked40905
  · have e : i = ⟨8662, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked43222
  · have e : i = ⟨8782, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked43342
  · have e : i = ⟨9600, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked44160
  · have e : i = ⟨10661, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked45221
  · have e : i = ⟨10870, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked45430
  · have e : i = ⟨11032, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked45592
theorem criterion3 (bs : List (RangeBatch body3 23)) (shape : rangeShape bs = plan3) :
    (∀ i : Fin 11520, i.val ∈ remaining3 → legal (join body3 (corner i)) → within (join body3 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body3 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion3 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining3, k ∈ added3 ∨ k ∈ remaining3 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta3 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion3 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining3 := by
        have e := partition3
        have m : i.val ∈ Shared92115Bridge.remaining3.filter (fun k => !(added3.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added4 : List Nat := [7664,9506,9559]
def remaining4 : List Nat := []
theorem partition4 : (Shared92115Bridge.remaining4.filter (fun k => !(added4.contains k))) = remaining4 := by decide +kernel
theorem subset4 : ∀ k ∈ added4, k ∈ Shared92115Bridge.remaining4 := by decide +kernel
theorem delta4 (i : Fin 11520) (h : i.val ∈ added4) : within (join body4 (corner i)) 23 := by
  have choices : i.val = 7664 ∨ i.val = 9506 ∨ i.val = 9559:= by
    simpa only [added4, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h
  · have e : i = ⟨7664, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked53744
  · have e : i = ⟨9506, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked55586
  · have e : i = ⟨9559, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked55639
theorem criterion4 (bs : List (RangeBatch body4 23)) (shape : rangeShape bs = plan4) :
    (∀ i : Fin 11520, i.val ∈ remaining4 → legal (join body4 (corner i)) → within (join body4 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body4 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion4 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining4, k ∈ added4 ∨ k ∈ remaining4 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta4 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion4 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining4 := by
        have e := partition4
        have m : i.val ∈ Shared92115Bridge.remaining4.filter (fun k => !(added4.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added5 : List Nat := [228,5096,7939,9649,9891,11484]
def remaining5 : List Nat := [6024,6989,8348,8553,8881,9857]
theorem partition5 : (Shared92115Bridge.remaining5.filter (fun k => !(added5.contains k))) = remaining5 := by decide +kernel
theorem subset5 : ∀ k ∈ added5, k ∈ Shared92115Bridge.remaining5 := by decide +kernel
theorem delta5 (i : Fin 11520) (h : i.val ∈ added5) : within (join body5 (corner i)) 23 := by
  have choices : i.val = 228 ∨ i.val = 5096 ∨ i.val = 7939 ∨ i.val = 9649 ∨ i.val = 9891 ∨ i.val = 11484:= by
    simpa only [added5, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h | h
  · have e : i = ⟨228, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked57828
  · have e : i = ⟨5096, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked62696
  · have e : i = ⟨7939, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked65539
  · have e : i = ⟨9649, by decide⟩ := Fin.ext h
    subst i
    exact Part2.linked67249
  · have e : i = ⟨9891, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked67491
  · have e : i = ⟨11484, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked69084
theorem criterion5 (bs : List (RangeBatch body5 23)) (shape : rangeShape bs = plan5) :
    (∀ i : Fin 11520, i.val ∈ remaining5 → legal (join body5 (corner i)) → within (join body5 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body5 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion5 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining5, k ∈ added5 ∨ k ∈ remaining5 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta5 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion5 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining5 := by
        have e := partition5
        have m : i.val ∈ Shared92115Bridge.remaining5.filter (fun k => !(added5.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added6 : List Nat := [52]
def remaining6 : List Nat := [1232,4927,5013,5131,5155,9401]
theorem partition6 : (Shared92115Bridge.remaining6.filter (fun k => !(added6.contains k))) = remaining6 := by decide +kernel
theorem subset6 : ∀ k ∈ added6, k ∈ Shared92115Bridge.remaining6 := by decide +kernel
theorem delta6 (i : Fin 11520) (h : i.val ∈ added6) : within (join body6 (corner i)) 23 := by
  have choices : i.val = 52:= by
    simpa only [added6, List.mem_cons, List.not_mem_nil, or_false] using h
  have hEq := choices
  have e : i = ⟨52, by decide⟩ := Fin.ext hEq
  subst i
  exact Part3.linked69172
theorem criterion6 (bs : List (RangeBatch body6 23)) (shape : rangeShape bs = plan6) :
    (∀ i : Fin 11520, i.val ∈ remaining6 → legal (join body6 (corner i)) → within (join body6 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body6 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion6 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining6, k ∈ added6 ∨ k ∈ remaining6 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta6 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion6 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining6 := by
        have e := partition6
        have m : i.val ∈ Shared92115Bridge.remaining6.filter (fun k => !(added6.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added7 : List Nat := [1528,9594,10096]
def remaining7 : List Nat := [3242,8270,8515,9008]
theorem partition7 : (Shared92115Bridge.remaining7.filter (fun k => !(added7.contains k))) = remaining7 := by decide +kernel
theorem subset7 : ∀ k ∈ added7, k ∈ Shared92115Bridge.remaining7 := by decide +kernel
theorem delta7 (i : Fin 11520) (h : i.val ∈ added7) : within (join body7 (corner i)) 23 := by
  have choices : i.val = 1528 ∨ i.val = 9594 ∨ i.val = 10096:= by
    simpa only [added7, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h
  · have e : i = ⟨1528, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked82168
  · have e : i = ⟨9594, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked90234
  · have e : i = ⟨10096, by decide⟩ := Fin.ext h
    subst i
    exact Part3.linked90736
theorem criterion7 (bs : List (RangeBatch body7 23)) (shape : rangeShape bs = plan7) :
    (∀ i : Fin 11520, i.val ∈ remaining7 → legal (join body7 (corner i)) → within (join body7 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body7 → within s 23 := by
  constructor
  · intro rest
    apply (Shared92115Bridge.criterion7 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ Shared92115Bridge.remaining7, k ∈ added7 ∨ k ∈ remaining7 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta7 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (Shared92115Bridge.criterion7 bs shape).2 all i (by
      have : i.val ∈ Shared92115Bridge.remaining7 := by
        have e := partition7
        have m : i.val ∈ Shared92115Bridge.remaining7.filter (fun k => !(added7.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
#print axioms criterion4
end Fto.Construct23.SharedFinalBridge
