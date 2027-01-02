import Shared92139Criteria
import Stage3Bridge0
import Stage3Bridge1
namespace Fto.Construct23.Shared92151Bridge
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion
open Fto.Construct23.Shared92020Glue Fto.Construct23.Shared92020Masks Fto.Construct23.SharedFinalBridge
set_option maxHeartbeats 30000000
def added0 : List Nat := []
def remaining0 : List Nat := []
theorem partition0 : (SharedFinalBridge.remaining0.filter (fun k => !(added0.contains k))) = remaining0 := by decide +kernel
theorem subset0 : ∀ k ∈ added0, k ∈ SharedFinalBridge.remaining0 := by decide +kernel
theorem delta0 (i : Fin 11520) (h : i.val ∈ added0) : within (join body0 (corner i)) 23 := by
  simp [added0] at h
theorem criterion0 (bs : List (RangeBatch body0 23)) (shape : rangeShape bs = plan0) :
    (∀ i : Fin 11520, i.val ∈ remaining0 → legal (join body0 (corner i)) → within (join body0 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body0 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion0 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining0, k ∈ added0 ∨ k ∈ remaining0 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta0 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion0 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining0 := by
        have e := partition0
        have m : i.val ∈ SharedFinalBridge.remaining0.filter (fun k => !(added0.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added1 : List Nat := [8454]
def remaining1 : List Nat := [9725]
theorem partition1 : (SharedFinalBridge.remaining1.filter (fun k => !(added1.contains k))) = remaining1 := by decide +kernel
theorem subset1 : ∀ k ∈ added1, k ∈ SharedFinalBridge.remaining1 := by decide +kernel
theorem delta1 (i : Fin 11520) (h : i.val ∈ added1) : within (join body1 (corner i)) 23 := by
  have choices : i.val = 8454:= by
    simpa only [added1, List.mem_cons, List.not_mem_nil, or_false] using h
  have hEq := choices
  have e : i = ⟨8454, by decide⟩ := Fin.ext hEq
  subst i
  exact Part0.linked19974
theorem criterion1 (bs : List (RangeBatch body1 23)) (shape : rangeShape bs = plan1) :
    (∀ i : Fin 11520, i.val ∈ remaining1 → legal (join body1 (corner i)) → within (join body1 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body1 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion1 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining1, k ∈ added1 ∨ k ∈ remaining1 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta1 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion1 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining1 := by
        have e := partition1
        have m : i.val ∈ SharedFinalBridge.remaining1.filter (fun k => !(added1.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added2 : List Nat := [2211,7777]
def remaining2 : List Nat := []
theorem partition2 : (SharedFinalBridge.remaining2.filter (fun k => !(added2.contains k))) = remaining2 := by decide +kernel
theorem subset2 : ∀ k ∈ added2, k ∈ SharedFinalBridge.remaining2 := by decide +kernel
theorem delta2 (i : Fin 11520) (h : i.val ∈ added2) : within (join body2 (corner i)) 23 := by
  have choices : i.val = 2211 ∨ i.val = 7777:= by
    simpa only [added2, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h
  · have e : i = ⟨2211, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked25251
  · have e : i = ⟨7777, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked30817
theorem criterion2 (bs : List (RangeBatch body2 23)) (shape : rangeShape bs = plan2) :
    (∀ i : Fin 11520, i.val ∈ remaining2 → legal (join body2 (corner i)) → within (join body2 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body2 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion2 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining2, k ∈ added2 ∨ k ∈ remaining2 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta2 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion2 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining2 := by
        have e := partition2
        have m : i.val ∈ SharedFinalBridge.remaining2.filter (fun k => !(added2.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added3 : List Nat := []
def remaining3 : List Nat := [10615]
theorem partition3 : (SharedFinalBridge.remaining3.filter (fun k => !(added3.contains k))) = remaining3 := by decide +kernel
theorem subset3 : ∀ k ∈ added3, k ∈ SharedFinalBridge.remaining3 := by decide +kernel
theorem delta3 (i : Fin 11520) (h : i.val ∈ added3) : within (join body3 (corner i)) 23 := by
  simp [added3] at h
theorem criterion3 (bs : List (RangeBatch body3 23)) (shape : rangeShape bs = plan3) :
    (∀ i : Fin 11520, i.val ∈ remaining3 → legal (join body3 (corner i)) → within (join body3 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body3 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion3 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining3, k ∈ added3 ∨ k ∈ remaining3 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta3 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion3 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining3 := by
        have e := partition3
        have m : i.val ∈ SharedFinalBridge.remaining3.filter (fun k => !(added3.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added4 : List Nat := []
def remaining4 : List Nat := []
theorem partition4 : (SharedFinalBridge.remaining4.filter (fun k => !(added4.contains k))) = remaining4 := by decide +kernel
theorem subset4 : ∀ k ∈ added4, k ∈ SharedFinalBridge.remaining4 := by decide +kernel
theorem delta4 (i : Fin 11520) (h : i.val ∈ added4) : within (join body4 (corner i)) 23 := by
  simp [added4] at h
theorem criterion4 (bs : List (RangeBatch body4 23)) (shape : rangeShape bs = plan4) :
    (∀ i : Fin 11520, i.val ∈ remaining4 → legal (join body4 (corner i)) → within (join body4 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body4 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion4 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining4, k ∈ added4 ∨ k ∈ remaining4 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta4 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion4 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining4 := by
        have e := partition4
        have m : i.val ∈ SharedFinalBridge.remaining4.filter (fun k => !(added4.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added5 : List Nat := [6024,6989,8348,8881,9857]
def remaining5 : List Nat := [8553]
theorem partition5 : (SharedFinalBridge.remaining5.filter (fun k => !(added5.contains k))) = remaining5 := by decide +kernel
theorem subset5 : ∀ k ∈ added5, k ∈ SharedFinalBridge.remaining5 := by decide +kernel
theorem delta5 (i : Fin 11520) (h : i.val ∈ added5) : within (join body5 (corner i)) 23 := by
  have choices : i.val = 6024 ∨ i.val = 6989 ∨ i.val = 8348 ∨ i.val = 8881 ∨ i.val = 9857:= by
    simpa only [added5, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h | h
  · have e : i = ⟨6024, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked63624
  · have e : i = ⟨6989, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked64589
  · have e : i = ⟨8348, by decide⟩ := Fin.ext h
    subst i
    exact Part0.linked65948
  · have e : i = ⟨8881, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked66481
  · have e : i = ⟨9857, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked67457
theorem criterion5 (bs : List (RangeBatch body5 23)) (shape : rangeShape bs = plan5) :
    (∀ i : Fin 11520, i.val ∈ remaining5 → legal (join body5 (corner i)) → within (join body5 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body5 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion5 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining5, k ∈ added5 ∨ k ∈ remaining5 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta5 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion5 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining5 := by
        have e := partition5
        have m : i.val ∈ SharedFinalBridge.remaining5.filter (fun k => !(added5.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added6 : List Nat := [4927,5013,5131,5155]
def remaining6 : List Nat := [1232,9401]
theorem partition6 : (SharedFinalBridge.remaining6.filter (fun k => !(added6.contains k))) = remaining6 := by decide +kernel
theorem subset6 : ∀ k ∈ added6, k ∈ SharedFinalBridge.remaining6 := by decide +kernel
theorem delta6 (i : Fin 11520) (h : i.val ∈ added6) : within (join body6 (corner i)) 23 := by
  have choices : i.val = 4927 ∨ i.val = 5013 ∨ i.val = 5131 ∨ i.val = 5155:= by
    simpa only [added6, List.mem_cons, List.not_mem_nil, or_false] using h
  rcases choices with h | h | h | h
  · have e : i = ⟨4927, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked74047
  · have e : i = ⟨5013, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked74133
  · have e : i = ⟨5131, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked74251
  · have e : i = ⟨5155, by decide⟩ := Fin.ext h
    subst i
    exact Part1.linked74275
theorem criterion6 (bs : List (RangeBatch body6 23)) (shape : rangeShape bs = plan6) :
    (∀ i : Fin 11520, i.val ∈ remaining6 → legal (join body6 (corner i)) → within (join body6 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body6 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion6 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining6, k ∈ added6 ∨ k ∈ remaining6 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta6 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion6 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining6 := by
        have e := partition6
        have m : i.val ∈ SharedFinalBridge.remaining6.filter (fun k => !(added6.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
def added7 : List Nat := []
def remaining7 : List Nat := [3242,8270,8515,9008]
theorem partition7 : (SharedFinalBridge.remaining7.filter (fun k => !(added7.contains k))) = remaining7 := by decide +kernel
theorem subset7 : ∀ k ∈ added7, k ∈ SharedFinalBridge.remaining7 := by decide +kernel
theorem delta7 (i : Fin 11520) (h : i.val ∈ added7) : within (join body7 (corner i)) 23 := by
  simp [added7] at h
theorem criterion7 (bs : List (RangeBatch body7 23)) (shape : rangeShape bs = plan7) :
    (∀ i : Fin 11520, i.val ∈ remaining7 → legal (join body7 (corner i)) → within (join body7 (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body7 → within s 23 := by
  constructor
  · intro rest
    apply (SharedFinalBridge.criterion7 bs shape).1
    intro i hi hl
    have split : ∀ k ∈ SharedFinalBridge.remaining7, k ∈ added7 ∨ k ∈ remaining7 := by decide +kernel
    rcases split i.val hi with ha|hr
    · exact delta7 i ha
    · exact rest i hr hl
  · intro all i hi hl
    exact (SharedFinalBridge.criterion7 bs shape).2 all i (by
      have : i.val ∈ SharedFinalBridge.remaining7 := by
        have e := partition7
        have m : i.val ∈ SharedFinalBridge.remaining7.filter (fun k => !(added7.contains k)) := e.symm ▸ hi
        exact (List.mem_filter.mp m).1
      exact this) hl
#print axioms criterion4
end Fto.Construct23.Shared92151Bridge
