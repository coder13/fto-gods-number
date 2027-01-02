import BOrbitForest

/-! Exact variable-radius B tails for a supplied finite prefix panel.
    The logical filter is a specification. It does not run a large census. -/
namespace Fto.Construct23.CostedPrefixBall
set_option maxRecDepth 100000
set_option maxHeartbeats 0
open Fto Fto.Algebra Fto.Construct23.BOrbitForest
open Fto.Construct23.FullBPhysical Fto.Construct23.CheckerSideSwap
noncomputable section
open scoped Classical

abbrev Key := Shell.Index × Edge

def allKeys : List Key := (List.finRange 933120).map index

theorem allKeys_nodup : allKeys.Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp (fun h e => h (index_injective e))

theorem allKeys_mem (z : Key) : z ∈ allKeys := by
  obtain ⟨i,hi⟩ := index_surj z
  exact List.mem_map.mpr ⟨i,List.mem_finRange _,hi⟩

/-- Only keys with a certified B word and sufficient remaining budget
    are kept. The prefix is charged even if the B word is empty. -/
def keys (k : Nat) (p : List Move) : List Key :=
  allKeys.filter fun z => decide (p.length ≤ k ∧ shortKey (k-p.length) z)

theorem keys_mem (k : Nat) (p : List Move) (z : Key) :
    z ∈ keys k p ↔ p.length ≤ k ∧ shortKey (k-p.length) z := by
  simp only [keys, List.mem_filter, decide_eq_true_eq]
  exact ⟨fun h => h.2, fun h => ⟨allKeys_mem _,h⟩⟩

theorem keys_nodup (k : Nat) (p : List Move) : (keys k p).Nodup :=
  allKeys_nodup.filter _

attribute [local irreducible] allKeys keys

def panel (ps : List (List Move)) (k : Nat) : List (List Move × List Key) :=
  ps.map fun p => (p, keys k p)

def endpoints (ps : List (List Move)) (k : Nat) : List State :=
  pricedForest (panel ps k)

/-- The exact physical route class: a listed prefix followed by B moves,
    with total turn cost at most k. -/
def routes (ps : List (List Move)) (k : Nat) (t : State) : Prop :=
  ∃ p ∈ ps, ∃ w : List Move, (∀ m ∈ w, onB m) ∧
    p.length + w.length ≤ k ∧ run (run solved p) w = t

theorem endpoints_iff (ps : List (List Move)) (k : Nat) (t : State) :
    t ∈ endpoints ps k ↔ routes ps k t := by
  constructor
  · intro h
    obtain ⟨p,hp,ht⟩ := List.mem_flatMap.mp h
    obtain ⟨z,hz,he⟩ := List.mem_map.mp ht
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp hp
    obtain ⟨hlen,hshort⟩ := (keys_mem k u z).mp hz
    have hr := (radius_keys (show legal (run solved u) from ⟨u,rfl⟩)
      (k-u.length)).mpr ⟨z,hshort,he⟩
    obtain ⟨w,hw,hd,he⟩ := hr
    exact ⟨u,hu,w,hw,by omega,he⟩
  · rintro ⟨p,hp,w,hw,hd,he⟩
    have hr : radius (run solved p) t (k-p.length) :=
      ⟨w,hw,by omega,he⟩
    obtain ⟨z,hz,he⟩ := (radius_keys (show legal (run solved p) from ⟨p,rfl⟩)
      (k-p.length)).mp hr
    apply List.mem_flatMap.mpr
    refine ⟨(p,keys k p),List.mem_map.mpr ⟨p,hp,rfl⟩,?_⟩
    exact List.mem_map.mpr ⟨z,(keys_mem k p z).mpr ⟨by omega,hz⟩,he⟩

/-- Distinctness requires a B-invariant separator for the prefixes.
    Without it endpoints_iff remains valid, but the sum can overcount. -/
theorem endpoints_spec {κ : Type} (key : State → κ)
    (inv : ∀ {s t}, Reaches s t → key s = key t)
    (ps : List (List Move)) (k : Nat)
    (sep : (ps.map (fun p => key (run solved p))).Nodup) :
    (endpoints ps k).Nodup ∧
      (endpoints ps k).length = (ps.map (fun p => (keys k p).length)).sum ∧
      ∀ t ∈ endpoints ps k, legal t ∧ within t k := by
  have hsep : ((panel ps k).map (fun p => key (run solved p.1))).Nodup := by
    simpa only [panel, List.map_map, Function.comp_def] using sep
  have hk : ∀ p ∈ panel ps k, p.2.Nodup := by
    intro p hp
    obtain ⟨u,_,rfl⟩ := List.mem_map.mp hp
    exact keys_nodup k u
  have hc : ∀ p ∈ panel ps k, ∀ z ∈ p.2,
      ∃ d, shortKey d z ∧ d + p.1.length ≤ k := by
    intro p hp z hz
    obtain ⟨u,_,rfl⟩ := List.mem_map.mp hp
    obtain ⟨hl,hs⟩ := (keys_mem k u z).mp hz
    exact ⟨k-u.length,hs,by change k - u.length + u.length ≤ k; omega⟩
  obtain ⟨hn,hl,hs⟩ := priced_forest_spec key k inv (panel ps k) hsep hk hc
  refine ⟨hn,?_,hs⟩
  simpa only [endpoints, panel, List.map_map, Function.comp_def] using hl

#print axioms endpoints_iff
#print axioms endpoints_spec
end
end Fto.Construct23.CostedPrefixBall
