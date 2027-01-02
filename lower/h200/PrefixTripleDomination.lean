import ProjectedPalette
import PrefixTripleWordRules

/-! Charged containment of whole B-suffix families from replayed bridges. -/
namespace Fto.Construct23.PrefixTripleDomination
open Fto Fto.Algebra Fto.Construct23.BOrbitForest
open Fto.Construct23.ProjectedPalette Fto.Construct23.CheckerSideSwap
open Fto.Construct23.PrefixTripleWordRules

/-- A charged physical bridge can be prepended to any B suffix. -/
theorem radius_comp {s t u : State} {a b : Nat}
    (h : radius s t a) (g : radius t u b) : radius s u (a+b) := by
  obtain ⟨v,hv,ha,he⟩ := h
  obtain ⟨w,hw,hb,hf⟩ := g
  refine ⟨v ++ w, ?_, ?_, ?_⟩
  · intro m hm
    rcases List.mem_append.mp hm with hm | hm
    · exact hv m hm
    · exact hw m hm
  · rw [List.length_append]
    omega
  · rw [run_append, he]
    exact hf

/-- Each archived labelled rewrite is an affordable B bridge from the
    very same source, for every coloring. -/
theorem rule_bridge (s : State) {u v : List Move} (h : (u,v) ∈ rules) :
    radius s (run s u) 2 := by
  have hmeta : ∀ p ∈ rules, (∀ m ∈ p.2, onB m) ∧ p.2.length ≤ 2 := by
    decide +kernel
  obtain ⟨hb,hn⟩ := hmeta (u,v) h
  exact ⟨v,hb,hn,(apply_rule s h).symm⟩

/-- The access charge is common to both families. Replacing each extra
    entry by an affordable bridge into the base family preserves every
    suffix endpoint and cannot increase its charged price. -/
theorem union_dominated {I J : Type} (base : I → State) (extra : J → State)
    (nb : I → Nat) (ne : J → Nat)
    (bridge : ∀ j, ∃ i d, radius (base i) (extra j) d ∧ nb i + d ≤ ne j)
    {t : State} {k : Nat}
    (hit : ∃ j d, radius (extra j) t d ∧ 5 + ne j + d ≤ k) :
    ∃ i d, radius (base i) t d ∧ 5 + nb i + d ≤ k := by
  obtain ⟨j,d,hd,hk⟩ := hit
  obtain ⟨i,e,he,hc⟩ := bridge j
  exact ⟨i,e+d,radius_comp he hd,by omega⟩

/-- A literal control from the all-prefix native bridge file. This checks
    the physical endpoint and cost in the kernel for one entry. -/
theorem control : radius (source 0) (run (source 0) [5,5,4,5]) 1 := by
  refine ⟨[4], ?_, by decide, ?_⟩
  · intro m hm
    have : m = 4 := List.mem_singleton.mp hm
    subst m
    decide +kernel
  · funext j
    have h : ∀ j : Site, run (source 0) [4] j = run (source 0) [5,5,4,5] j := by
      decide +kernel
    exact h j

#print axioms radius_comp
#print axioms rule_bridge
#print axioms union_dominated
#print axioms control
end Fto.Construct23.PrefixTripleDomination
