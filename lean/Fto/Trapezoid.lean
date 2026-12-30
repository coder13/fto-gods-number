import Fto.ClippedRanks
import Fto.CornerKey

/- The radius-zero entrance condition in sections 2 and 5 of
https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0 .
Only the implication from our labels to the published domain is needed.
No assertion about distances inside that domain is made here. -/
namespace Fto.Physical.Trapezoid
open Projection Algebra ProductGraph SingleSide Coverage

set_option maxHeartbeats 18000000
set_option maxRecDepth 8192

/-- Use the native centre colour for the A sticker of each edge.
The four triples are specified by the physical edge cycles. -/
def colour (x : Nat) :=
  if x = 25 ∨ x = 27 ∨ x = 35 then 36
  else if x = 28 ∨ x = 31 ∨ x = 33 then 37
  else if x = 24 ∨ x = 26 ∨ x = 32 then 38
  else if x = 29 ∨ x = 30 ∨ x = 34 then 41
  else x

theorem solvedColours : ∀ f i j,
    colour (piece false f i).val = solved (ringSite 1 f j) := by decide +kernel

def view (s : State) : State := fun j =>
  if edge j ∨ centre false j then colour (s j) else 0

def hexagon (f : Face) : List Site :=
  [ringSite 0 f 0, ringSite 0 f 1, ringSite 0 f 2,
   ringSite 1 f 0, ringSite 1 f 1, ringSite 1 f 2]

theorem partition : ∀ j : Site,
    ((List.finRange 4).flatMap hexagon).count j =
      if edge j ∨ centre false j then 1 else 0 := by
  decide +kernel

theorem monochrome : ∀ f, ∀ j ∈ hexagon f,
    view solved j = solved (ringSite 1 f 0) := by
  decide +kernel

def half (m : Move) (f : Face) (moving : Bool) :=
  (hexagon f).filter fun j => (src m j != j) == moving

def solid (s : State) : List Site → Bool
  | [i,j,k] => s i == s j && s i == s k
  | _ => false

def classA (m : Move) := (List.finRange 8).any fun u => m == move u

/-- A B turn cuts exactly three A hexagons into two triples each. -/
theorem geometry : ∀ m, classA m = false →
    (((List.finRange 4).filter fun f => !(half m f true).isEmpty).length = 3 ∧
    ∀ f, (half m f true).isEmpty = true ∨
      ((half m f true).length = 3 ∧ (half m f false).length = 3)) := by
  decide +kernel

def allowed (s : State) (m : Move) : Bool :=
  classA m || (List.finRange 4).all fun f =>
    (half m f true).isEmpty ||
    (solid (view s) (half m f true) && solid (view s) (half m f false))

def accepts (s : State) : Word → Bool
  | [] => true
  | m :: w => allowed s m && accepts (step s m) w

/-- The full A-centre colouring and exact edge identities must match a
configuration reached by a sequence of trapezoid-preserving moves. -/
def T0 (s : State) := ∃ w : Word, accepts solved w = true ∧
  sameCentre false (run solved w) s ∧ sameEdges (run solved w) s

private theorem congruent {s t : State} (h : view s = view t) (w : Word) :
    accepts s w = accepts t w := by
  induction w generalizing s t with
  | nil => rfl
  | cons m w ih =>
    have eq : view (step s m) = view (step t m) := by
      funext j
      by_cases hj : edge j ∨ centre false j
      · have hp := hj.imp (stable false m j).1 (stable false m j).2
        simpa only [view,ite_eq_left hj,ite_eq_left hp,step] using congrFun h (src m j)
      · simp [view,hj]
    simp only [accepts,allowed,h,ih eq]

private theorem unchanged (e : Edge) :
    view (run solved (setup false (offset e))) = view solved := by
  funext j
  unfold view
  split
  · rename_i h
    rcases h with he|hc
    · obtain ⟨f,i,rfl⟩ := Projection.complete false j he
      rw [setupEdge,(cycles false f i).2.1,solvedColours f _ 0,solvedColours f i 0]
    · rw [setupCentre false _ _ hc]
  · rfl

private theorem append (s : State) (v w : Word) :
    accepts s (v ++ w) = (accepts s v && accepts (run s v) w) := by
  induction v generalizing s with
  | nil => simp [accepts,run]
  | cons m v ih =>
    simp only [List.cons_append,accepts,ih,Bool.and_assoc]
    rfl

theorem seeds : ∀ j : Label, accepts solved (exampleWord j.val) = true := by
  decide +kernel

theorem domain {j e t} (ht : matchesTemplate j e t) : T0 t := by
  refine ⟨setup false (offset e) ++ exampleWord j.val,?_,?_,ht.2⟩
  · have a : ∀ d : Edge, accepts solved (setup false (offset d)) = true := by decide +kernel
    rw [append,a,congruent (unchanged e),seeds]
    rfl
  · intro q hq
    exact ((variation false (exampleWord j.val) e).1 q hq).symm.trans (ht.1 q hq)

/-- External premise. A solution may leave the trapezoid set. -/
def PhaseTwo : Prop := ∀ s, framed s → T0 s → within s 23

theorem base (phase : PhaseTwo) (j : Label) (b : Side) (x : State)
    (hx : legal x) (hit : canon (b,x) = target j) : within x 23 := by
  obtain ⟨t,e,ho,ht⟩ := toTemplate hx hit
  exact RawOrbit.undo hx ho (phase t (toFrame ⟨x,hx,ho⟩) (domain ht))

/-- Interface for the native rank and fibre census. The rank assignment,
    its descent check, the published phase-two result, and all ordinary
    depth-ten fibres remain explicit inputs. The exceptional join and the
    move budget are proved inside Lean. -/
theorem census32 (d : Slot → Fin 11) (next : Downhill d) (phase : PhaseTwo)
    (ten : ∀ q, (ProductGraph.budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 :=
  skipZero32 d next (fun j _ => base phase j) ten

theorem finish {p : BitDownhill.Table} (l : BitDownhill.large p)
    {w : C → Move → BitDownhill.Network}
    (v : ∀ c m, BitDownhill.Verified c m (w c m))
    (ok : ∀ c, BitDownhill.scan p w c = true) (phase : PhaseTwo)
    (deep : ∀ q, 10 ≤ BitDownhill.rank p q → q ∉ rareSlots →
      Fibre32 ((concrete (BitDownhill.clipped p)).rep q)) : upper 32 :=
  BitDownhill.finish l v ok (fun j _ => base phase j) deep

end Fto.Physical.Trapezoid
