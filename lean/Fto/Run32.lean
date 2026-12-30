import Fto.Trapezoid
import Fto.CensusPoints

namespace Fto.Physical.Run32
open Projection Algebra ProductGraph SingleSide Coverage

/-- A marked key admits a 22-turn finish at every shift. Partial database
entries are deliberately excluded from this premise. -/
def CompleteKeys (marked : RingId → Colours → Prop) : Prop :=
  ∀ k y, marked k y → ∀ a : Block, within (run (keyState k y) (turns a)) 22

/-- The test may select a different route and a different normalization
for each physical start, including each edge lift. For residual starts it
must identify a lane in the actual final replay catalogue. -/
def Accounted (marked : RingId → Colours → Prop) (s : State) : Prop :=
  Sliced.CensusPoints.representative s ∨
  ∃ (w : Word) (k : RingId) (y : Colours) (a : Block),
    w.length ≤ 10 ∧ marked k y ∧
    Orbit.From (· = run s w) (run (keyState k y) (turns a))

def Partition (d : Slot → Fin 11) (marked : RingId → Colours → Prop) : Prop :=
  ∀ q, (ProductGraph.budget d q).val = 10 → q ∉ rareSlots →
    let u := (concrete d).rep q
    ∀ e : Edge, ∀ t, oriented t → sameCentre false u t →
      sameEdges (OneSide.shift u e) t →
      Orbit.From (fun s => legal s ∧ Accounted marked s) t

/-- Native inputs are explicit. No premise about solutions on the individual
residual list is needed. The kernel checks all the words on those starts. -/
theorem upper32 {d : Slot → Fin 11} {marked : RingId → Colours → Prop}
    (desc : Downhill d) (phase : Trapezoid.PhaseTwo)
    (keys : CompleteKeys marked) (cover : Partition d marked) : upper 32 := by
  apply Trapezoid.census32 d desc phase
  intro q high ordinary e t ht hc he
  apply Orbit.expand _ t (cover q high ordinary e t ht hc he)
  rintro s ⟨hs, h | ⟨w,k,y,a,hw,hk,action⟩⟩
  · exact Sliced.CensusPoints.certificates s h
  · exact prepend (RawOrbit.undo (legal_run hs w) action (keys k y hk a)) (by omega)

end Fto.Physical.Run32
