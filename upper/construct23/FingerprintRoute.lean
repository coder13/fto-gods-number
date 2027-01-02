import FingerprintInterleaved
import SymmetryLegalTransfer

/-! A parameterized, charged family of interleaved physical certificates. -/
namespace Fto.Construct23.FingerprintRoute
open Fto Fto.Algebra Fto.Construct23.ElevenBlocks
open Fto.Construct23.FingerprintFinite Fto.Construct23.CheckerSideSwap
open Fto.Construct23.SymmetryLegalTransfer

/-- A route can vary its anchor, both checkerboard actions, middle, and
    priced shell entries. The stored cost includes every turn. -/
structure Route (n : Nat) where
  frameIdx : Fin 12
  bFirst : Bool
  head : List Move
  mid : List Move
  left : List Shift
  right : List Shift
  c : Shell.Index
  c' : Shell.Index
  e : Edge
  e' : Edge
  d : Nat
  d' : Nat
  hd : d < 12
  hd' : d' < 12
  hit : (Shell.reach c).testBit (Shell.addr d e) = true
  hit' : (Shell.reach c').testBit (Shell.addr d' e') = true
  leftKey : key (cWord left) = key (Shell.perm c)
  leftEdge : eWord left = e
  rightKey : key (cWord right) = key (Shell.perm c')
  rightEdge : eWord right = e'
  cost : head.length + d + mid.length + d' ≤ n

def Route.endpoint {n : Nat} (t : Route n) : State :=
  if t.bFirst then
    run (frame t.frameIdx) (t.head ++ t.left.map bmove ++ t.mid ++ t.right.map move)
  else
    run (frame t.frameIdx) (t.head ++ t.left.map move ++ t.mid ++ t.right.map bmove)

theorem Route.solved {n : Nat} (t : Route n) : within t.endpoint n := by
  unfold Route.endpoint
  cases t.bFirst
  · exact FingerprintInterleaved.priced_A_middle_B t.frameIdx t.head t.mid
      t.left t.right t.c t.c' t.e t.e' t.d t.d' n t.hd t.hd'
      t.hit t.hit' t.leftKey t.leftEdge t.rightKey t.rightEdge t.cost
  · exact FingerprintInterleaved.priced_B_middle_A t.frameIdx t.head t.mid
      t.left t.right t.c t.c' t.e t.e' t.d t.d' n t.hd t.hd'
      t.hit t.hit' t.leftKey t.leftEdge t.rightKey t.rightEdge t.cost

/-- The access word is charged after transporting the route back to the
    original legal state. -/
theorem after_access {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) {n : Nat} (t : Route n)
    (matchState : Symmetry.act a (run s w) = t.endpoint) :
    within s (w.length + n) := by
  have h := t.solved
  rw [← matchState] at h
  exact prepend ((paired_transfer (legal_run hs w) a n).2 h) (by omega)

/-- Full coverage requires a route for every legal state. This criterion
    permits a different charged route and symmetry for each state. -/
theorem upper_of_routes
    (supply : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a : Symmetry.Index, ∃ t : Route 21,
        Symmetry.act a (run s w) = t.endpoint) : upper 23 := by
  intro s hs
  obtain ⟨w,hw,a,t,ht⟩ := supply s hs
  exact weaken (after_access hs w a t ht) (by omega)

#print axioms Route.solved
#print axioms after_access
#print axioms upper_of_routes
end Fto.Construct23.FingerprintRoute
