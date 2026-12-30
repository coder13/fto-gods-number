import Fto.JoinProof

namespace Fto.Join
open Projection

/-- A sufficient entrance on just one physical checkerboard. -/
def hasRoute {a : Atlas} (r : Slots.Map a) (p : Projection.Class) :=
  ∃ q j, p = r.atSlot q ∧ a.marked q j ∧
    (a.depth q ≤ 9 ∨ (a.depth q = 10 ∧ Direct.ten j))

/-- The two remaining projection comparisons each concern one checkerboard.
The first may choose a symmetry to place the A projection in a short list.
The second only needs the edge lookup and the B centres. -/
structure Missing {a : Atlas} (r : Slots.Map a) : Prop where
  first : ∀ s, legal s → ¬ hasRoute r (canon (false,s)) →
    ∃ g : Symmetry.Index, ∃ u, left u ∧ Same false u (Symmetry.act g s)
  second : ∀ t, (∃ v, legal v ∧ Orbit.From (· = v) t) →
    ¬ hasRoute r (canon (true,t)) → right t

theorem exceptions {a : Atlas} {r : Slots.Map a} (h : Missing r) :
    ∀ s, legal s → ¬ Slots.entrance r Direct.ten s → Fibre.matchesBase s := by
  refine OneSide.filter r Direct.ten left right ?_ ?_ (sound verified)
  · intro s hs hn
    exact h.first s hs (fun e => hn ⟨false,e⟩)
  · intro t ht hn
    exact h.second t ht (fun e => hn ⟨true,e⟩)

theorem reduce32 {a : Atlas} (r : Slots.Map a) (hd : a.descent)
    (h : Missing r) (base : ∀ j, Slots.covers (r.target j) 23)
    (finish : ∀ j, Direct.ten j → Slots.covers (r.target j) 22) : upper 32 :=
  Fibre.ten r hd (exceptions h) base finish
end Fto.Join
