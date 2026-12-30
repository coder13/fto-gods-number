import Fto.RouteData

namespace Fto.Physical.RouteShift
open Algebra Projection Coverage Uniform Refinement DeepUniform KeyBatch

private theorem pullIff (P : Site → Prop) (step : ∀ m j, P j → P (src m j))
    (w : List Move) (j : Site) : P (pull w j) ↔ P j := by
  induction w with
  | nil => exact Iff.rfl
  | cons m w ih =>
    change P (src m (pull w j)) ↔ P j
    refine Iff.trans ⟨fun h => ?_, step m _⟩ ih
    have back := step m _ (step m _ h)
    rw [triple_src] at back
    exact back

theorem pullEdge (w : List Move) (j : Site) : edge (pull w j) ↔ edge j :=
  pullIff edge (fun m i => (stable false m i).1) w j

theorem pullCentre (w : List Move) (j : Site) :
    centre false (pull w j) ↔ centre false j :=
  pullIff (centre false) (fun m i => (stable false m i).2) w j

theorem shiftRun (u : State) (e : Lift) (w : List Move) :
    OneSide.shift (run u w) e = run (OneSide.shift u e) w := by
  funext j
  rw [readPull]
  simp only [OneSide.shift, readPull, pullEdge]

def Agrees (u v : State) := ∀ j, (edge j ∨ centre false j) → u j = v j

theorem Agrees.shift {u v : State} (h : Agrees u v) (e : Lift) :
    Agrees (OneSide.shift u e) (OneSide.shift v e) := by
  intro j hj
  simp only [OneSide.shift, h j hj]

def Target (v : State) (k : RingId) (e : Lift) (g : Symmetry.Index) (d : Edge) :=
  ∀ r f i, let j := Symmetry.pos g (ringSite r f i)
    (edge j ∨ centre false j) ∧
    Symmetry.col g (OneSide.shift v e j) = ringState k (ringSite r f (i + offset d f))

variable {v u : State} {q q0 : Route} {e : Lift} {g : Symmetry.Index} {d : Edge}

theorem rings (agree : Agrees (run u q.word) v) (h : Target v (q.shape e) e g d) :
    RouteAction.Rings u q e g d := by
  intro r f i
  obtain ⟨valid, correct⟩ := h r f i
  dsimp only [RouteAction.source]
  refine ⟨Or.imp (pullEdge _ _).mpr (pullCentre _ _).mpr valid, ?_⟩
  rw [← readPull q.word (OneSide.shift u e), ← shiftRun, agree.shift e _ valid]
  exact correct

theorem ringsOfEmpty (agree : Agrees (run u q.word) v) (empty : q0.word = [])
    (shape : q0.shape e = q.shape e) (h : RouteAction.Rings v q0 e g d) :
    RouteAction.Rings u q e g d := by
  apply rings agree
  simpa only [RouteAction.Rings, RouteAction.source, empty, shape, Target, pull,
    List.foldr_nil] using h

end Fto.Physical.RouteShift
