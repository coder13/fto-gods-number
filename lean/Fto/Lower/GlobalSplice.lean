import Fto.Lower.Batch

/-! Positive coverage under prefix replacement. A family is indexed by
its body, and each residual predicate lives on its 11,520 corner rows.
An entry can be absent simply because the producer did not try it. -/
namespace Fto.Lower.GlobalSplice

/-- The producer may conservatively leave any number of rows unresolved. -/
def ExceptRows (b : State) (n : Nat) (missing : State → Prop) : Prop :=
  ∀ x, body x = b → ¬missing (corners x) → within x n

/-- Pull a table back through a prefix, paying its length only once. -/
theorem pull {b : State} {n d : Nat} {missing : State → Prop} (p : List Move)
    (table : ExceptRows (run b p) d missing) (cost : p.length + d ≤ n) :
    ExceptRows b n (fun c => missing (run c p)) := by
  intro x hx h
  apply prepend (u := p) _ cost
  apply table
  · rw [body_run, hx]
  · rwa [corners_run]

/-- A table entry for a shared body and a suffix identifies precisely
one starting corner key per prefix. -/
theorem lookup (x y : State) (p : List Move) :
    run x p = y ↔ run (body x) p = body y ∧
      corners x = run (corners y) (undo p) := by
  rw [← run_eq, ← body_run, ← corners_run]
  exact ⟨fun h => ⟨congrArg body h, congrArg corners h⟩, fun h => parts h.1 h.2⟩

/-- A sequence of symmetry changes can be applied to the archived
meeting state before looking up the unique incoming corner row. -/
theorem replace {x y z : State} {n : Nat} (p u v : List Move)
    (sol : goal (run y (u ++ v)))
    (transport : Orbit.From (fun s => s = run y u) z)
    (hb : run (body x) p = body z)
    (hc : corners x = run (corners z) (undo p))
    (cost : p.length + v.length ≤ n) : within x n := by
  rw [run_append] at sol
  have w : within z v.length := by
    apply Orbit.expand _ z transport
    intro s h
    change s = run y u at h
    rw [h]
    exact ⟨v,Nat.le_refl _,sol⟩
  apply prepend (u := p) _ cost
  rwa [(lookup x z p).mpr ⟨hb,hc⟩]

/-- After combining two tables only the intersection can still be open. -/
theorem merge {b n r t} (first : ExceptRows b n r) (second : ExceptRows b n t) :
    ExceptRows b n (fun c => r c ∧ t c) := by
  intro x h missing
  by_cases a : r (corners x)
  · exact second x h (fun b => missing ⟨a,b⟩)
  · exact first x h a

/-- For a whole family it suffices that every possible residual corner
has one short route to a table in which that corner has a solution. -/
theorem finish {b : State} {n : Nat} {r : State → Prop}
    (base : ExceptRows b n r)
    (fill : ∀ c, r c → ∃ (p : List Move) (d : Nat) (t : State → Prop),
      p.length + d ≤ n ∧ ExceptRows (run b p) d t ∧ ¬ t (run c p))
    (x : State) (hx : body x = b) : within x n := by
  by_cases a : r (corners x)
  · obtain ⟨p,d,t,cost,table,hit⟩ := fill _ a
    exact pull p table cost x hx hit
  · exact base x hx a

#print axioms replace
#print axioms merge
#print axioms finish
end Fto.Lower.GlobalSplice
