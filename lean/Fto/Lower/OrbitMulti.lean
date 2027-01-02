import Fto.Lower.OrbitBatch

/-! Reuse one packed routing proof across bodies. A plan has no
dependency on a body or on any supplied solution word. Each instance
must prove that the chosen actions fix its own body and that every
lane solves from that body. -/
namespace Fto.Lower.OrbitMulti
open Sliced Fibre OrbitBatch

structure Plan where
  size : Nat
  reps : Rows
  actions : List Action
  small : Small size reps
  coverage : ∃ network, Routed size reps actions network

def Plan.batch (p : Plan) (b : State) (frames : Nat) (words : List Nat) : Batch :=
  ⟨p.size, starts b p.size p.reps, frames, words⟩

theorem Plan.complete (p : Plan) (b : State) (frames : Nat) (words : List Nat)
    (bound : ∀ i, b i < 60) (stable : Stable b p.actions)
    (length : words.length ≤ 23)
    (replay : good (p.batch b frames words) = true)
    {s : State} (hs : legal s) (hb : sameBase s b) : within s 23 := by
  obtain ⟨w,routed⟩ := p.coverage
  apply family bound stable p.small routed _ hs hb
  intro i
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at replay
  exact weaken (replayBound (p.batch b frames words) replay.2 i) length

/-- Each covered body can also be used through the native symmetries,
even if the chosen action list was a proper subset of its stabilizer. -/
theorem expand {b : State}
    (h : ∀ {s}, legal s → sameBase s b → within s 23)
    {x : State} (image : Orbit.From (fun s => legal s ∧ sameBase s b) x) :
    within x 23 :=
  Orbit.expand (fun _ hs => h hs.1 hs.2) x image

end Fto.Lower.OrbitMulti
