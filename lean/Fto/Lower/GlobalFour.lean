import Fto.Lower.GlobalNeighbor20

/-! Every position whose noncorner pieces can be solved in four moves
is within 23. Use the penultimate body and leave the last turn out. -/
namespace Fto.Lower.GlobalFour
open Fto.Examples.Neighbor
set_option maxHeartbeats 500000000
set_option maxRecDepth 8192

-- Produced by lower/h200/global_four.py and checked below.
def routes : Array (List Orbit.Generator) := #[
  [2, 2],
  [2],
  [3],
  [2, 2, 5],
  [2, 5],
  [],
  [5],
  [3, 5],
  [2, 4],
  [4, 2],
  [3, 4],
  [2, 4, 5],
  [2, 5, 4],
  [4],
  [4, 5],
  [5, 4],
  [0, 0, 1, 0],
  [1, 3, 2],
  [1, 2],
  [0, 0, 5, 0],
  [1, 5, 2],
  [1, 2, 3],
  [1, 2, 3, 5],
  [1, 2, 5],
  [0, 1, 4, 0],
  [1, 3, 4, 2],
  [1, 4, 2],
  [0, 4, 5, 0],
  [1, 4, 5, 2],
  [1, 2, 1, 4],
  [0, 2, 4, 5, 0],
  [1, 4, 2, 5],
  [0, 0, 3, 0],
  [0, 1, 0, 0],
  [1, 2, 2],
  [1, 5, 2, 1],
  [1, 2, 5, 2],
  [1, 2, 1],
  [1, 2, 1, 5],
  [1, 2, 2, 5],
  [0, 3, 4, 0],
  [0, 0, 1, 0, 4],
  [1, 2, 4],
  [0, 0, 5, 0, 4],
  [1, 5, 2, 4],
  [1, 2, 3, 4],
  [1, 2, 5, 4],
  [1, 2, 4, 5],
  [2, 1],
  [2, 1, 3],
  [1],
  [2, 1, 5],
  [2, 1, 3, 5],
  [1, 3],
  [1, 3, 5],
  [1, 5],
  [4, 2, 1],
  [2, 1, 4],
  [1, 4],
  [2, 1, 5, 4],
  [2, 1, 4, 5],
  [1, 3, 4],
  [1, 5, 4],
  [1, 4, 5],
  [0, 2],
  [0],
  [3, 0],
  [2, 2, 5, 0],
  [3, 5, 0],
  [0, 2, 2],
  [2, 5, 0],
  [5, 0],
  [4, 0, 2],
  [4, 0],
  [3, 4, 0],
  [2, 4, 5, 0],
  [5, 4, 0],
  [2, 4, 0],
  [2, 5, 4, 0],
  [4, 5, 0],
  [0, 2, 1, 2],
  [0, 1, 3],
  [1, 0],
  [0, 2, 5],
  [0, 5],
  [0, 1, 2],
  [0, 2, 2, 5],
  [3, 0, 5],
  [2, 1, 4, 0],
  [1, 3, 4, 0],
  [1, 4, 0],
  [4, 0, 2, 5],
  [4, 0, 5],
  [4, 0, 1, 2],
  [2, 4, 0, 5],
  [0, 5, 0, 4],
  [0, 3],
  [0, 2, 3],
  [1, 0, 2],
  [0, 1, 5],
  [0, 2, 1, 5],
  [1, 0, 1],
  [0, 5, 2],
  [2, 5, 0, 3],
  [4, 0, 3],
  [4, 0, 2, 3],
  [1, 4, 0, 2],
  [4, 0, 1, 5],
  [0, 5, 0, 4, 2],
  [0, 1, 0, 4],
  [4, 0, 5, 2],
  [1, 2, 4, 0, 5],
  [0, 1],
  [0, 2, 1],
  [0, 1, 2, 3],
  [0, 3, 5],
  [0, 2, 3, 5],
  [0, 3, 2],
  [5, 0, 1],
  [0, 5, 2, 2],
  [4, 0, 1],
  [4, 0, 2, 1],
  [1, 2, 4, 0],
  [0, 0, 5, 4],
  [1, 2, 4, 5, 0],
  [0, 3, 0, 4],
  [4, 5, 0, 1],
  [0, 0, 2, 5, 4],
  [0, 0],
  [0, 0, 2, 2],
  [3, 0, 0],
  [0, 2, 3, 0, 5],
  [5, 0, 0],
  [0, 0, 2],
  [0, 3, 0, 5],
  [2, 5, 0, 0],
  [0, 4],
  [0, 2, 4],
  [3, 0, 4],
  [0, 2, 1, 4, 5],
  [0, 1, 4, 5],
  [0, 4, 2],
  [5, 0, 4],
  [2, 5, 0, 4],
  [0, 0, 1, 2],
  [0, 0, 3],
  [0, 0, 2, 3],
  [0, 0, 5, 2],
  [0, 1, 0, 2, 5],
  [0, 1, 0],
  [0, 2, 3, 5, 0],
  [0, 5, 0, 1],
  [0, 1, 4, 2],
  [0, 3, 4],
  [0, 4, 2, 3],
  [0, 1, 5, 4],
  [0, 2, 1, 5, 4],
  [1, 0, 1, 4],
  [0, 1, 2, 4, 5],
  [0, 5, 2, 4],
  [0, 0, 1, 3],
  [0, 1, 0, 2],
  [1, 0, 0],
  [0, 2, 5, 0],
  [0, 0, 3, 5],
  [0, 0, 1, 2, 2],
  [0, 5, 0],
  [0, 0, 2, 3, 5],
  [0, 1, 3, 4],
  [0, 1, 4, 2, 1],
  [1, 0, 4],
  [0, 2, 5, 4],
  [0, 5, 4],
  [0, 1, 2, 4],
  [3, 0, 5, 4],
  [0, 2, 2, 5, 4],
  [0, 2, 3, 0],
  [0, 0, 1],
  [0, 0, 2, 1],
  [0, 0, 5],
  [0, 0, 2, 2, 5],
  [0, 3, 0],
  [0, 0, 2, 5],
  [0, 5, 0, 2],
  [0, 2, 1, 4],
  [0, 1, 4],
  [0, 4, 2, 1],
  [0, 4, 5],
  [0, 2, 4, 5],
  [0, 3, 2, 4],
  [0, 4, 2, 5],
  [3, 0, 4, 5]
]

def travel (s : State) (w : List Orbit.Generator) :=
  w.foldl (fun t k => Orbit.act k t) s

private theorem reached (s : State) (w : List Orbit.Generator)
    (h : Orbit.From (fun x => x = base) s) :
    Orbit.From (fun x => x = base) (travel s w) := by
  induction w generalizing s with
  | nil => exact h
  | cons k ks ih => exact ih (Orbit.act k s) (.change k h)

private theorem orientation : ∀ (r : Fin 12) (m : Move) (i : Site), 24 ≤ i.val →
    step (Orbit.frame r) m i = travel base (routes[16*r.val+m.val]?.getD []) i :=
  by decide +kernel

private theorem moved {s t : State} (h : Fibre.sameBase s t) (m : Move) :
    Fibre.sameBase (step s m) (step t m) := by
  have block : ∀ (a : Move) (i : Site), 24 ≤ i.val → 24 ≤ (src a i).val :=
    by decide +kernel
  exact fun i hi => h _ (block m i hi)

theorem four {s : State} (hs : legal s) (p : List Move) (hp : p.length ≤ 4)
    (r : Fin 12) (h : Fibre.sameBase (run s p) (Orbit.frame r)) : within s 23 := by
  suffices ∃ (u : List Move) (m : Move), u.length ≤ 3 ∧
      Fibre.sameBase (run s u) (step (Orbit.frame r) m) by
    obtain ⟨u,m,hu,hm⟩ := this
    exact radiusThree hs ⟨u,_,hu,reached base (routes[16*r.val+m.val]?.getD []) (.start rfl),
      fun i hi => (hm i hi).trans (orientation r m i hi)⟩
  cases e : p.reverse with
  | nil =>
    have ep := congrArg List.reverse e
    simp at ep
    subst p
    exact ⟨[0],0,by decide,moved h 0⟩
  | cons m ms =>
    have ep := congrArg List.reverse e
    simp at ep
    rw [ep,run_append] at h
    change Fibre.sameBase (step (run s ms.reverse) m) _ at h
    have back := moved h (inverse m)
    rw [undo_step] at back
    rw [ep] at hp
    simp only [List.length_append,List.length_reverse,List.length_cons,List.length_nil] at hp
    exact ⟨ms.reverse,inverse m,by rw [List.length_reverse]; omega,back⟩

#print axioms four
end Fto.Lower.GlobalFour
