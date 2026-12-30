import Fto.BitPhysical

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection SingleSide

structure Primitive (a : State → State) (w : Network) : Prop where
  valid : BitRoute.valid w = true
  padding : BitRoute.route w (2^Width - 1) = 2^Width - 1
  labels : ∀ i j : E,
    (∀ x : Nat, (BitRoute.route w x).testBit i.val = x.testBit j.val) →
    Match (EdgeCodec.state j) (a (EdgeCodec.state i))

private theorem route_append (u v : Network) (x : Nat) :
    BitRoute.route (u ++ v) x = BitRoute.route v (BitRoute.route u x) := by
  simp only [BitRoute.route, List.foldl_append]

/-- Following a bit back to its source visits the suffix first. -/
theorem Primitive.prepend {k : Gen} {a : State → State} {u v : Network}
    (hu : Primitive (act k) u) (hv : Primitive a v) :
    Primitive (fun s => act k (a s)) (u ++ v) where
  valid := by
    rw [show BitRoute.valid (u ++ v) = (BitRoute.valid u && BitRoute.valid v)
      from List.all_append, hu.valid, hv.valid]
    rfl
  padding := by rw [route_append, hu.padding, hv.padding]
  labels := by
    intro i j h
    obtain ⟨l, hl, e⟩ := BitRoute.source_lt hv.valid hv.padding i.isLt
    refine (hu.labels ⟨l, hl⟩ j ?_).trans ((hv.labels i ⟨l, hl⟩ e).frame k)
    intro x
    simpa only [route_append, e] using h x

def combined (moves : Move → Network) (frames : Gen → Network) (c : C) (m : Move) :=
  (CentreGraph.word (CentreGraph.sym (CentreGraph.code c m))).flatMap frames ++ moves m

theorem combined_verified {moves : Move → Network} {frames : Gen → Network}
    (hm : ∀ m : Move, Primitive (fun s => step s m) (moves m))
    (hf : ∀ k : Gen, Primitive (act k) (frames k)) :
    ∀ c m, Verified c m (combined moves frames c m) := by
  intro c m
  have chain (w : List Gen) : Primitive (fun s => transform w (step s m))
      (w.flatMap frames ++ moves m) := by
    induction w with
    | nil => exact hm m
    | cons k w ih =>
      rw [List.flatMap_cons, List.append_assoc]
      exact (hf k).prepend ih
  have p := chain (CentreGraph.word (CentreGraph.sym (CentreGraph.code c m)))
  refine ⟨p.valid, p.padding, ?_⟩
  intro q hq j h
  rw [edgeAfter, hq]
  exact p.labels (col q) j h

end Fto.Physical.ProductGraph.BitDownhill
