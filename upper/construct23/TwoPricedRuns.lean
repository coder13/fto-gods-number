import CostedPrefixBall

/-! Two independently priced B runs separated by a physical word. -/
namespace Fto.Construct23.TwoPricedRuns
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.ArrivalUnion
set_option maxRecDepth 100000
set_option maxHeartbeats 0
noncomputable section

abbrev Key := Shell.Index × Edge

private theorem shortKey_run {s : State} (hs : legal s) {d : Nat} {z : Key}
    (hz : shortKey d z) :
    ∃ w : List Move, (∀ m ∈ w, onB m) ∧ w.length ≤ d ∧ run s w = atKey s z := by
  apply (radius_keys hs d).mpr
  exact ⟨z,hz,rfl⟩

/-- The route has a fixed initial and middle word, and two B runs.
    All four portions are charged. -/
def route (s t : State) (p q : List Move) (k : Nat) : Prop :=
  ∃ u v : List Move, (∀ m ∈ u, onB m) ∧ (∀ m ∈ v, onB m) ∧
    p.length + u.length + q.length + v.length ≤ k ∧
    run (run (run (run s p) u) q) v = t

def join (s : State) (p q : List Move) (z z' : Key) : State :=
  atKey (run (atKey (run s p) z) q) z'

/-- Exact recognition by two priced keys, including repeated colors and
    cancellations between the runs. No uniqueness of the first key is
    assumed across different routes. -/
theorem route_iff {s : State} (hs : legal s) (t : State) (p q : List Move) (k : Nat) :
    route s t p q k ↔ ∃ (z z' : Key) (d e : Nat),
      shortKey d z ∧ shortKey e z' ∧ p.length + d + q.length + e ≤ k ∧
      join s p q z z' = t := by
  constructor
  · rintro ⟨u,v,hu,hv,hcost,he⟩
    have hp : legal (run s p) := legal_run hs p
    obtain ⟨z,hz,heq⟩ := (radius_keys hp u.length).mp ⟨u,hu,Nat.le_refl _,rfl⟩
    have hq : legal (run (run (run s p) u) q) := legal_run (legal_run hp u) q
    obtain ⟨z',hz',heq'⟩ := (radius_keys hq v.length).mp ⟨v,hv,Nat.le_refl _,rfl⟩
    refine ⟨z,z',u.length,v.length,hz,hz',hcost,?_⟩
    unfold join
    rw [heq,heq',he]
  · rintro ⟨z,z',d,e,hz,hz',hc,he⟩
    have hp : legal (run s p) := legal_run hs p
    obtain ⟨u,hu,hd,heq⟩ := shortKey_run hp hz
    have hq : legal (run (atKey (run s p) z) q) := legal_run
      (heq ▸ legal_run hp u) q
    obtain ⟨v,hv,hv',heq'⟩ := shortKey_run hq hz'
    refine ⟨u,v,hu,hv,by omega,?_⟩
    rw [heq,heq']
    exact he

/-- Reverse the actual charged route and append the anchor solution. -/
theorem route_bound {s t : State} (p q : List Move) {k n : Nat}
    (h : route s t p q k) (hs : within s n) : within t (k + n) := by
  obtain ⟨u,v,_,_,hc,he⟩ := h
  let w := ((p ++ u) ++ q) ++ v
  have eq : run s w = t := by simpa only [w,run_append] using he
  obtain ⟨a,ha,hg⟩ := hs
  refine ⟨ArrivalUnion.back w ++ a, ?_, ?_⟩
  · rw [List.length_append,back_length]
    simp only [w,List.length_append]
    omega
  · rw [← eq,run_append,ArrivalUnion.undo]
    exact hg

#print axioms route_iff
#print axioms route_bound
end
end Fto.Construct23.TwoPricedRuns
