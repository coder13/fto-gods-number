import Fto.Generators
import Fto.Replay
namespace Fto.Orbit
abbrev Generator := Fin 6
def pos (k : Generator) (i : Site) := Fin.ofNat 60 (readSite (siteMap k.val) i)
def col (k : Generator) (c : Nat) := ((colorMap k.val) >>> (8*c)) % 256
def mv (k : Generator) (m : Move) : Move :=
  Fin.ofNat 16 (readSite (moveMap k.val) (Fin.ofNat 60 m.val))
def rot (k : Generator) (r : Fin 12) : Fin 12 :=
  Fin.ofNat 12 (readSite (frameMap k.val) (Fin.ofNat 60 r.val))
def act (k : Generator) (s : State) : State := fun i => col k (s (pos k i))
def frame (r : Fin 12) : State :=
  fun i => solved (Fin.ofNat 60 (readSite (frameRow r.val) i))
set_option maxHeartbeats 24000000
theorem commute : ∀ k m i, src m (pos k i) = pos k (src (mv k m) i) := by decide +kernel
theorem correct : ∀ k r i, act k (frame r) i = frame (rot k r) i := by decide +kernel
theorem equiv (k : Generator) (s : State) (w : List Move) :
    act k (run s w) = run (act k s) (w.map (mv k)) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have hs : act k (step s m) = step (act k s) (mv k m) := by
      funext i
      exact congrArg (fun j => col k (s j)) (commute k m i)
    change act k (run (step s m) w) = run (step (act k s) (mv k m)) (w.map (mv k))
    rw [ih,hs]

theorem preserves (k : Generator) {s : State} {n : Nat} (h : within s n) :
    within (act k s) n := by
  obtain ⟨w,hw,r,hr⟩ := h
  refine ⟨w.map (mv k),by simpa using hw,rot k r,?_⟩
  rw [← equiv,hr]
  exact funext (correct k r)

inductive From (P : State → Prop) : State → Prop
  | start {s} : P s → From P s
  | change {s} (k : Generator) : From P s → From P (act k s)

theorem expand {P : State → Prop} {n : Nat} (h : ∀ s, P s → within s n)
    (s : State) (hs : From P s) : within s n := by
  induction hs with
  | start hp => exact h _ hp
  | change k _ ih => exact preserves k ih
end Fto.Orbit
