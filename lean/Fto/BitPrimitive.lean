import Fto.RouteCompose

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection

/-- Compare a proposed network directly against a single generator, before
any centre correction. This keeps the number of independent checks at 21. -/
def wrong (w : Network) (b : Labels) (f : Face) :=
  rejected (routed w EdgePlanes.all) b f &&& (2^Width - 1)

def turn (m : Move) : Labels := fun j x => EdgePlanes.all (src m j) x

def frame (k : Gen) := StepPlanes.frame EdgePlanes.all k

theorem primitive {w : Network} {b : Labels} {a : State → State}
    (v : BitRoute.valid w = true) (pad : BitRoute.route w (2^Width - 1) = 2^Width - 1)
    (hb : ∀ (i : E) (j : Site) (x : Nat),
      (b j x).testBit i.val = decide (a (EdgeCodec.state i) j = x))
    (good : ∀ f : Face, wrong w b f = 0) : Primitive a w := by
  refine ⟨v,pad,?_⟩
  intro i j he
  have ready (f : Face) : (rejected (routed w EdgePlanes.all) b f).testBit i.val = false := by
    have e := congrArg (fun n : Nat => n.testBit i.val) (good f)
    simpa [wrong,i.isLt] using e
  have ex := fun f => choices (ready f)
  let d : Shifts := fun f => Classical.choose (ex f)
  refine ⟨d,?_⟩
  intro l hl f r
  have e := Classical.choose_spec (ex f) l hl r
  rw [routed,he,EdgePlanes.read,hb] at e
  exact of_decide_eq_true (by simp [d,e])

def test (w : Network) (b : Labels) : Prop :=
  BitRoute.valid w = true ∧ BitRoute.route w (2^Width - 1) = 2^Width - 1 ∧
    ∀ f : Face, wrong w b f = 0

theorem ofFaces {w : Network} {b : Labels}
    (v : BitRoute.valid w = true) (pad : BitRoute.route w (2^Width - 1) = 2^Width - 1)
    (h0 : wrong w b 0 = 0) (h1 : wrong w b 1 = 0)
    (h2 : wrong w b 2 = 0) (h3 : wrong w b 3 = 0) : test w b := by
  refine ⟨v,pad,?_⟩
  intro f
  have h : f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3 :=
    (by decide +kernel : ∀ f : Face, f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3) f
  rcases h with rfl|rfl|rfl|rfl
  · exact h0
  · exact h1
  · exact h2
  · exact h3

theorem ofTurn {w : Network} {m : Move} (h : test w (turn m)) :
    Primitive (fun s => step s m) w :=
  primitive h.1 h.2.1 (fun i j x => EdgePlanes.read i (src m j) x) h.2.2

theorem ofFrame {w : Network} {k : Gen} (h : test w (frame k)) :
    Primitive (act k) w :=
  primitive h.1 h.2.1 (StepPlanes.frame_read _ EdgePlanes.read k) h.2.2

end Fto.Physical.ProductGraph.BitDownhill
