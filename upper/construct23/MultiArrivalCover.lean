import MultiheadBlocks

/-! A reusable priced union of arrivals in a single physical B orbit.
    A finite producer supplies projected coordinates and charged radii.
    The alignment is checked on the full physical state. -/
namespace Fto.Construct23.MultiArrivalCover
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def edgeAct : List Shift → Edge → Edge
  | [], e => e
  | m :: w, e => shift m (edgeAct w e)

theorem edgeAct_append (u v : List Shift) (e : Edge) :
    edgeAct (u ++ v) e = edgeAct u (edgeAct v e) := by
  induction u with
  | nil => rfl
  | cons m u ih => simp only [List.cons_append, edgeAct, ih]

theorem edgeAct_zero (w : List Shift) : edgeAct w 0 = eWord w := by
  induction w with
  | nil => rfl
  | cons m w ih => simp only [edgeAct, eWord, ih]

theorem eWord_append (u v : List Shift) :
    eWord (u ++ v) = edgeAct u (eWord v) := by
  rw [← edgeAct_zero, edgeAct_append, edgeAct_zero]

structure Arrival where
  frameId : Fin 12
  head : List Move
  bridge : List Shift
  radius : Nat

def aligned (a : State) (z : Arrival) : Prop :=
  run a (z.bridge.map bmove) = run (frame z.frameId) z.head

def affordable (z : Arrival) : Prop :=
  z.radius < 12 ∧ z.head.length + z.radius ≤ 23

/-- Coordinates in the root frame are covered when one arrival has a
    reachable residual action and both projected actions compose exactly. -/
def Fits (z : Arrival) (c : Shell.Index) (e : Edge) : Prop :=
  ∃ c' : Shell.Index, ∃ e' : Edge,
    (Shell.reach c').testBit (Shell.addr z.radius e') = true ∧
    (∀ i : Tip, cWord z.bridge (Shell.perm c' i) = Shell.perm c i) ∧
    edgeAct z.bridge e' = e

def Covers (zs : List Arrival) : Prop :=
  ∀ c : Shell.Index, ∀ e : Edge, ∃ z ∈ zs, Fits z c e

/-- Reuse the projected cover for different physical heads. The bridge and
    radius stay fixed. Alignment and head prices must be checked anew. -/
def rehead (f : Arrival → Fin 12 × List Move) (z : Arrival) : Arrival :=
  { z with frameId := (f z).1, head := (f z).2 }

theorem fits_rehead (f : Arrival → Fin 12 × List Move)
    (z : Arrival) (c : Shell.Index) (e : Edge) :
    Fits (rehead f z) c e ↔ Fits z c e := Iff.rfl

theorem covers_rehead (f : Arrival → Fin 12 × List Move) (zs : List Arrival)
    (h : Covers zs) : Covers (zs.map (rehead f)) := by
  intro c e
  obtain ⟨z,hz,hfit⟩ := h c e
  exact ⟨rehead f z,List.mem_map.mpr ⟨z,hz,rfl⟩,
    (fits_rehead f z c e).mpr hfit⟩

/-- A radius-eleven identity template is a compact positive control for the
    projection interface. It works for every physical head of length ≤12. -/
def identity11 (r : Fin 12) (h : List Move) : Arrival :=
  ⟨r,h,[],11⟩

theorem identity11_covers (r : Fin 12) (h : List Move) :
    Covers [identity11 r h] := by
  intro c e
  refine ⟨identity11 r h,by simp,c,e,?_,?_,rfl⟩
  · rw [Shell.reach, Nat.testBit_or, Bool.or_eq_true]
    exact Or.inr ((by decide +kernel : ∀ j : Edge,
      (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 j) = true) e)
  · exact fun _ => rfl

/-- Cost is charged to the selected head and residual, with the bridge
    used only to identify the action. It is not a free move in the solution. -/
theorem covered (a : State) (ha : bounded a) (zs : List Arrival)
    (align : ∀ z ∈ zs, aligned a z)
    (price : ∀ z ∈ zs, affordable z)
    (cover : Covers zs) (u : List Shift) :
    within (run a (u.map bmove)) 23 := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid u
  obtain ⟨z,hz,c',e',hit,hc',he'⟩ := cover c (eWord u)
  obtain ⟨hd,hcost⟩ := price z hz
  obtain ⟨v,hv,hcv,hev⟩ := Shell.witness HA.valid z.radius hd c' e' hit
  have hc'' : cWord (z.bridge ++ v) = cWord u := by
    rw [c_append, hcv, ← hc]
    funext i
    exact hc' i
  have he'' : eWord (z.bridge ++ v) = eWord u := by
    rw [eWord_append, hev, he']
  have eq := same_run hc'' he'' a ha
  apply forward (frame_goal z.frameId) (z.head ++ v.map bmove)
  · rw [List.length_append, List.length_map]
    omega
  · rw [run_append, ← align z hz, ← run_append, ← List.map_append, eq]

theorem covered_native (a : State) (ha : bounded a) (zs : List Arrival)
    (align : ∀ z ∈ zs, aligned a z)
    (price : ∀ z ∈ zs, affordable z)
    (cover : Covers zs) (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a w) 23 := by
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  exact covered a ha zs align price cover u

#print axioms covered_native
end Fto.Construct23.MultiArrivalCover
