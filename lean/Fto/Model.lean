import Fto.Data
import Std

namespace Fto
abbrev Move := Fin 16
abbrev Site := Fin 60
abbrev State := Site → Nat

def readSite (row : Nat) (i : Site) := (row >>> (8*i.val)) % 256
def src (m : Move) (i : Site) : Site := Fin.ofNat 60 (readSite (moveRow m.val) i)
def inverse (m : Move) : Move := Fin.ofNat 16 (m.val + 8)
def step (s : State) (m : Move) : State := fun i => s (src m i)
def run (s : State) (w : List Move) := w.foldl step s
def solved : State := readSite initial
def goal (s : State) := ∃ r : Fin 12, s = fun i =>
  solved (Fin.ofNat 60 (readSite (frameRow r.val) i))
def legal (s : State) := ∃ w, run solved w = s
def within (s : State) (n : Nat) := ∃ w : List Move, w.length ≤ n ∧ goal (run s w)
def upper (n : Nat) := ∀ s, legal s → within s n

set_option maxHeartbeats 8000000
theorem source_in_range : ∀ m : Move, ∀ i : Site, readSite (moveRow m.val) i < 60 := by decide +kernel
theorem frame_in_range : ∀ r : Fin 12, ∀ i : Site, readSite (frameRow r.val) i < 60 := by decide +kernel
theorem undo_src : ∀ m i, src m (src (inverse m) i) = i := by decide +kernel
theorem triple_src : ∀ m i, src m (src m (src m i)) = i := by decide +kernel
theorem undo_step (s : State) (m : Move) : step (step s m) (inverse m) = s := by
  funext i; exact congrArg s (undo_src m i)
theorem triple_step (s : State) (m : Move) : step (step (step s m) m) m = s := by
  funext i; exact congrArg s (triple_src m i)
theorem run_append (s : State) (u v : List Move) : run s (u ++ v) = run (run s u) v :=
  List.foldl_append
theorem legal_run {s : State} (hs : legal s) (w : List Move) : legal (run s w) := by
  obtain ⟨u,rfl⟩ := hs
  exact ⟨u ++ w, run_append _ _ _⟩
theorem weaken {s : State} {m n : Nat} (h : within s n) (le : n ≤ m) : within s m := by
  obtain ⟨w,hw,hg⟩ := h
  exact ⟨w,Nat.le_trans hw le,hg⟩
theorem prepend {s : State} {n m : Nat} {u : List Move}
    (h : within (run s u) n) (len : u.length + n ≤ m) : within s m := by
  obtain ⟨v,hv,hg⟩ := h
  exact ⟨u++v, by rw [List.length_append]; omega, by rw [run_append]; exact hg⟩
end Fto
