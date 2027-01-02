import Fto.HA
import Fto.Orbit

/-! Transport the existing A-checkerboard shell witnesses to side B.
    The ordering of B generators here is the image of Algebra.move. -/
namespace Fto.Construct23.CheckerSideSwap
open Fto Fto.Algebra

def bmove (m : Shift) : Move := Orbit.mv 5 (move m)

theorem bmove_faces : ∀ m : Shift,
    bmove m = ([3,4,7,6,11,12,15,14] : List Move).getD m.val 0 := by
  decide +kernel

def onB (m : Move) : Prop := m = 3 ∨ m = 4 ∨ m = 6 ∨ m = 7 ∨
  m = 11 ∨ m = 12 ∨ m = 14 ∨ m = 15

instance (m : Move) : Decidable (onB m) := by unfold onB; infer_instance

theorem bmove_onB : ∀ k : Shift, onB (bmove k) := by decide +kernel
theorem bmove_inj : Function.Injective bmove := by
  have h : ∀ i j : Shift, bmove i = bmove j → i = j := by decide +kernel
  exact h
theorem bmove_surj : ∀ m : Move, onB m → ∃ k : Shift, bmove k = m := by decide +kernel

theorem lift_word (w : List Move) (hw : ∀ m ∈ w, onB m) :
    ∃ v : List Shift, v.map bmove = w := by
  induction w with
  | nil => exact ⟨[], rfl⟩
  | cons m w ih =>
    obtain ⟨k, hk⟩ := bmove_surj m (hw m (by simp))
    obtain ⟨v, hv⟩ := ih (fun j hj => hw j (by simp [hj]))
    exact ⟨k :: v, by simp only [List.map_cons, hk, hv]⟩

def bounded (s : State) := ∀ i, s i < 60

theorem act_twice (s : State) (hs : bounded s) : Orbit.act 5 (Orbit.act 5 s) = s := by
  have hp : ∀ i : Site, Orbit.pos 5 (Orbit.pos 5 i) = i := by decide +kernel
  have hc : ∀ i : Site, Orbit.col 5 (Orbit.col 5 i.val) = i.val := by decide +kernel
  funext i
  change Orbit.col 5 (Orbit.col 5 (s (Orbit.pos 5 (Orbit.pos 5 i)))) = s i
  rw [hp]
  exact hc ⟨s i, hs i⟩

theorem transport (s : State) (hs : bounded s) (w : List Shift) :
    Orbit.act 5 (run (Orbit.act 5 s) (w.map move)) = run s (w.map bmove) := by
  rw [Orbit.equiv, act_twice s hs]
  simp only [List.map_map, Function.comp_def]
  rfl

theorem same_run {u v : List Shift} (hc : cWord u = cWord v)
    (he : eWord u = eWord v) (s : State) (hs : bounded s) :
    run s (u.map bmove) = run s (v.map bmove) := by
  rw [← transport s hs u, ← transport s hs v]
  exact congrArg (Orbit.act 5) (Algebra.sameRun hc he (Orbit.act 5 s))

theorem eleven (w : List Shift) :
    ∃ v : List Shift, v.length ≤ 11 ∧
      ∀ (s : State), bounded s → run s (v.map bmove) = run s (w.map bmove) := by
  obtain ⟨v, hv, hc, he⟩ := Shell.eleven HA.valid w
  exact ⟨v, hv, fun s hs => same_run hc he s hs⟩

theorem eleven_native (w : List Move) (hw : ∀ m ∈ w, onB m) :
    ∃ v : List Move, (∀ m ∈ v, onB m) ∧ v.length ≤ 11 ∧
      ∀ (s : State), bounded s → run s v = run s w := by
  obtain ⟨u, hu⟩ := lift_word w hw
  obtain ⟨v, hv, he⟩ := eleven u
  refine ⟨v.map bmove, ?_, by simpa only [List.length_map] using hv, ?_⟩
  · intro m hm
    obtain ⟨k, hk, rfl⟩ := List.mem_map.mp hm
    exact bmove_onB k
  · intro s hs
    rw [← hu]
    exact he s hs

-- Radius-priced transfer, useful for a producer that supplies a shell hit.
theorem priced (d : Nat) (hd : d < 12) (c : Shell.Index) (e : Edge)
    (hit : (Shell.reach c).testBit (Shell.addr d e) = true) :
    ∃ v : List Shift, v.length ≤ d ∧ cWord v = Shell.perm c ∧ eWord v = e :=
  Shell.witness HA.valid d hd c e hit

theorem priced_for (d : Nat) (hd : d < 12) (c : Shell.Index) (e : Edge)
    (w : List Shift) (hc : Shell.perm c = cWord w) (he : e = eWord w)
    (hit : (Shell.reach c).testBit (Shell.addr d e) = true) :
    ∃ v : List Shift, v.length ≤ d ∧
      ∀ (s : State), bounded s → run s (v.map bmove) = run s (w.map bmove) := by
  obtain ⟨v, hv, hvC, hvE⟩ := priced d hd c e hit
  exact ⟨v, hv, fun s hs => same_run (hvC.trans hc) (hvE.trans he) s hs⟩

#print axioms same_run
#print axioms eleven
#print axioms eleven_native
#print axioms priced
#print axioms priced_for
end Fto.Construct23.CheckerSideSwap
