import Fto.ColourKeys

namespace Fto.Physical.Family
open Projection Algebra Coverage

inductive Choice where
  | eleven
  | fifteen

def mask : Choice → Nat
  | .eleven => 526334
  | .fifteen => 133691392

def selected (c : Choice) (j : Label) := (mask c).testBit j.val

def required : Choice → RingId → Bool
  | .eleven, k => decide (1 ≤ k.val ∧ k.val ≤ 11)
  | .fifteen, k => decide (12 ≤ k.val)

theorem partitionLabels : ∀ j : Label,
    (selected .eleven j || selected .fifteen j) = decide (j ≠ 0) ∧
    (selected .eleven j && selected .fifteen j) = false := by decide +kernel

set_option maxRecDepth 12000 in
set_option maxHeartbeats 5000000 in
theorem correspondence (c : Choice) : ∀ j e, representative j e = e →
    required c (ringId j e) = selected c j := by
  cases c <;> decide +kernel

/-- The suffix ranges over arbitrary A words. Only the chosen ring range
    needs a 22-turn certificate. -/
def FinishesAt (p : RingId → Prop) (n : Nat) :=
  ∀ k, p k → ∀ b, balanced b → ∀ a : Block, within (run (keyState k b) (turns a)) n

def Short (c : Choice) := FinishesAt (fun k => required c k = true) 22
def Long (c : Choice) := FinishesAt (fun k => required c k = false) 23

def cost (c : Choice) (j : Label) := if selected c j then 22 else 23

theorem finishRep {c : Choice} (short : Short c) (long : Long c)
    {j e} (he : representative j e = e) {x t : State} (hx : legal x)
    (ho : Orbit.From (· = x) t) (ht : matchesTemplate j e t) : within x (cost c j) := by
  have small := (OneSide.normalizeFor (fun _ => False) hx (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (ringSym j e))
  have shift : shiftedRings (ringState (ringId j e)) (Symmetry.act (ringSym j e) t)
      (ringDiff j e) := by
    intro r g i
    obtain ⟨hp,hq⟩ := (normalized j e he).2 r g i
    rw [← hq]
    exact congrArg _ ((template_iff ..).mp ht _ hp).symm
  obtain ⟨b,hb,hc,hr,a,_,_,ha⟩ := strip (toFrame ⟨x,hx,moved⟩) shift
  apply RawOrbit.undo hx moved
  have key : baseKey (ringId j e) b := ⟨hb,hc,hr⟩
  rw [← ha, ← decodeKey key]
  have eq := correspondence c j e he
  unfold cost
  cases h : selected c j with
  | true => exact short _ (eq.trans h) _ (balancedB hb) a
  | false => exact long _ (eq.trans h) _ (balancedB hb) a

theorem finish {c : Choice} (short : Short c) (long : Long c)
    {x : State} {b : Side} {j : Label} (hx : legal x)
    (h : canon (b,x) = target j) : within x (cost c j) := by
  obtain ⟨t,e,ho,ht⟩ := toTemplate hx h
  by_cases hd : representative j e = e
  · exact finishRep short long hd hx ho ht
  have small := (OneSide.normalizeFor (fun _ => False) hx (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (toRepresentative j e))
  apply finishRep short long (verified j e).1 hx moved
  apply (template_iff ..).mpr
  intro i hi
  obtain ⟨hp,hq⟩ := (verified j e).2 hd i hi
  rw [← hq]
  exact congrArg _ ((template_iff ..).mp ht _ hp)

def Hit (s : State) (p : Label → Prop) (n : Nat) :=
  ∃ b : Side, ∃ j, p j ∧ ∃ w : List Move, w.length ≤ n ∧ canon (b,run s w) = target j

def Direct (c : Choice) := ∀ s, legal s → ¬ Hit s (fun _ => True) 9 →
  ¬ Hit s (fun j => selected c j = true) 10 → within s 32

theorem family32 (c : Choice) (direct : Direct c) (short : Short c) (long : Long c) :
    upper 32 := by
  intro s hs
  by_cases h : Hit s (fun _ => True) 9
  · obtain ⟨b,j,_,w,hw,ht⟩ := h
    exact prepend (finish short long (legal_run hs w) ht) (by unfold cost; split <;> omega)
  by_cases g : Hit s (fun j => selected c j = true) 10
  · obtain ⟨b,j,hj,w,hw,ht⟩ := g
    exact prepend (finish short long (legal_run hs w) ht) (by simp [cost,hj]; omega)
  exact direct s hs h g

end Fto.Physical.Family
