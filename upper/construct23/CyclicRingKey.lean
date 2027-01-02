import BOrbitForest

/-! A finer B-invariant than the sum of a ring's three stickers.
    The minimum of the three cyclic encodings is unchanged by B turns. -/
namespace Fto.Construct23.CyclicRingKey
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitForest
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def code (a b c : Nat) : Nat :=
  min (65536*a + 256*b + c)
    (min (65536*b + 256*c + a) (65536*c + 256*a + b))

private theorem code_rotate (g : Fin 3 → Nat) (d : Fin 3) :
    code (g (0+d)) (g (1+d)) (g (2+d)) = code (g 0) (g 1) (g 2) := by
  have hd : d = 0 ∨ d = 1 ∨ d = 2 := by
    have := d.isLt
    rcases d with ⟨d,hd⟩
    omega
  rcases hd with rfl | rfl | rfl <;> simp [code] <;> omega

def key (s : State) : List Nat :=
  (List.finRange 4).map fun f => code
    (s (WeakSliceCore.bRing f 0)) (s (WeakSliceCore.bRing f 1))
    (s (WeakSliceCore.bRing f 2))

theorem invariant {s t : State} (h : Reaches s t) : key s = key t := by
  obtain ⟨w,hw,rfl⟩ := h
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  unfold key
  apply List.map_congr_left
  intro f hf
  rw [WeakSliceCore.rings, WeakSliceCore.rings, WeakSliceCore.rings]
  exact (code_rotate (fun i => s (WeakSliceCore.bRing f i)) (offset (eWord u) f)).symm

#print axioms invariant
end Fto.Construct23.CyclicRingKey
