import MiniCover0
import MiniCover1
import MiniCover2
import MiniCover3
import MiniCover4

namespace Fto.Construct23.MiniCover
open Fto Fto.Construct23.MiniLibrary Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000000

theorem all_slices (j : Fin 55) : slice (pairAt j) := by
  have cases55 : ∀ j : Fin 55, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 ∨ j = 6 ∨ j = 7 ∨ j = 8 ∨ j = 9 ∨ j = 10 ∨ j = 11 ∨ j = 12 ∨ j = 13 ∨ j = 14 ∨ j = 15 ∨ j = 16 ∨ j = 17 ∨ j = 18 ∨ j = 19 ∨ j = 20 ∨ j = 21 ∨ j = 22 ∨ j = 23 ∨ j = 24 ∨ j = 25 ∨ j = 26 ∨ j = 27 ∨ j = 28 ∨ j = 29 ∨ j = 30 ∨ j = 31 ∨ j = 32 ∨ j = 33 ∨ j = 34 ∨ j = 35 ∨ j = 36 ∨ j = 37 ∨ j = 38 ∨ j = 39 ∨ j = 40 ∨ j = 41 ∨ j = 42 ∨ j = 43 ∨ j = 44 ∨ j = 45 ∨ j = 46 ∨ j = 47 ∨ j = 48 ∨ j = 49 ∨ j = 50 ∨ j = 51 ∨ j = 52 ∨ j = 53 ∨ j = 54 := by decide +kernel
  rcases cases55 j with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact chunk0
  · exact chunk1
  · exact chunk2
  · exact chunk3
  · exact chunk4
  · exact chunk5
  · exact chunk6
  · exact chunk7
  · exact chunk8
  · exact chunk9
  · exact chunk10
  · exact chunk11
  · exact chunk12
  · exact chunk13
  · exact chunk14
  · exact chunk15
  · exact chunk16
  · exact chunk17
  · exact chunk18
  · exact chunk19
  · exact chunk20
  · exact chunk21
  · exact chunk22
  · exact chunk23
  · exact chunk24
  · exact chunk25
  · exact chunk26
  · exact chunk27
  · exact chunk28
  · exact chunk29
  · exact chunk30
  · exact chunk31
  · exact chunk32
  · exact chunk33
  · exact chunk34
  · exact chunk35
  · exact chunk36
  · exact chunk37
  · exact chunk38
  · exact chunk39
  · exact chunk40
  · exact chunk41
  · exact chunk42
  · exact chunk43
  · exact chunk44
  · exact chunk45
  · exact chunk46
  · exact chunk47
  · exact chunk48
  · exact chunk49
  · exact chunk50
  · exact chunk51
  · exact chunk52
  · exact chunk53
  · exact chunk54

theorem cover (p : List (List Site)) (hp : p ∈ parts 4 sites) :
    ∃ i : Fin 129, hit p i = true := by
  change p ∈ (pairs sites.tail).flatMap (fun (b,c) =>
    (parts 3 ((sites.tail.erase b).erase c)).map (fun t => [36,b,c]::t)) at hp
  obtain ⟨q,hq,h⟩ := List.mem_flatMap.mp hp
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp h
  obtain ⟨j,hj,he⟩ := List.getElem_of_mem hq
  have hj' : j < 55 := by
    have size : (pairs sites.tail).length = 55 := by decide +kernel
    rwa [size] at hj
  have hs := all_slices ⟨j,hj'⟩
  have eq : pairAt ⟨j,hj'⟩ = q := by
    simpa only [pairAt, List.getElem!_eq_getElem?_getD, List.getElem?_eq_getElem hj,
      Option.getD_some] using he
  rw [eq] at hs
  exact hs t ht

def Pattern (x : State) : Prop := ∃ p ∈ parts 4 sites,
  ∀ t ∈ p, ∀ a ∈ t, ∀ b ∈ t, x a = x b

theorem same_sound (x : State) (p : List (List Site))
    (hx : ∀ t ∈ p, ∀ a ∈ t, ∀ b ∈ t, x a = x b)
    {a b : Site} (h : same p a b = true) : x a = x b := by
  obtain ⟨t,ht,h⟩ := List.any_eq_true.mp h
  rw [Bool.and_eq_true] at h
  exact hx t ht a (List.contains_iff_mem.mp h.1) b (List.contains_iff_mem.mp h.2)

theorem select (x : State) (hx : Pattern x) : ∃ i : Fin 129,
    x (rule i).a = x (rule i).a' ∧ x (rule i).c = x (rule i).c' := by
  obtain ⟨p,hp,he⟩ := hx
  obtain ⟨i,hi⟩ := cover p hp
  change (same p (rule i).a (rule i).a' && same p (rule i).c (rule i).c') = true at hi
  rw [Bool.and_eq_true] at hi
  exact ⟨i,same_sound x p he hi.1,same_sound x p he hi.2⟩

theorem covered (r : Fin 12) (head : List Move) (hh : head.length ≤ 9)
    (hx : Pattern (run (frame r) head)) : ∃ i : Fin 129,
    ∀ w : List Move, (∀ m ∈ w, onB m) →
      within (run (run (run (frame r) head) (rule i).u) w) 23 := by
  obtain ⟨i,ha,hc⟩ := select _ hx
  exact ⟨i,fun w hw => MiniLibrary.covered i r head hh ha hc w hw⟩

#print axioms covered
end Fto.Construct23.MiniCover
