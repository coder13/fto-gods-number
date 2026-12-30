import Fto.Model
import Fto.Optimal

namespace Fto
abbrev Slot := Fin 4127692800
abbrev Label := Fin 27
abbrev Side := Bool

/-- A candidate reduction table. A one bit promises the existence of a path
    to the corresponding goal with exactly the recorded number of moves. -/
structure Atlas where
  project : State → Side → Slot
  label : Slot → Option Label
  depth : Slot → Nat
  bits : Slot → Nat
  adj : Slot → Slot → Prop

namespace Atlas
variable (a : Atlas)
def marked (q : Slot) (j : Label) := (a.bits q).testBit j.val = true

/-- Every quotient edge used can be realized on every representative, with
    permission to change which physical move realizes it. -/
def lifts := ∀ s b q, legal s → a.adj (a.project s b) q →
    ∃ m, a.project (step s m) b = q

def descent := ∀ q j, a.marked q j →
    (a.depth q = 0 ∧ a.label q = some j) ∨
    ∃ r, a.adj q r ∧ a.depth q = a.depth r + 1 ∧ a.marked r j

theorem route (hl : a.lifts) (hd : a.descent) (b : Side) (j : Label)
    (s : State) (hs : legal s) (hm : a.marked (a.project s b) j) :
    ∃ w : List Move, w.length = a.depth (a.project s b) ∧
      a.label (a.project (run s w) b) = some j := by
  generalize he : a.depth (a.project s b) = d
  induction d generalizing s with
  | zero =>
    rcases hd _ _ hm with h | ⟨_,_,h,_⟩
    · exact ⟨[],rfl,h.2⟩
    · omega
  | succ n ih =>
    rcases hd _ _ hm with ⟨h,_⟩ | ⟨r,hr,hd',hm'⟩
    · omega
    obtain ⟨m,hp⟩ := hl _ _ _ hs hr
    rw [← hp] at hd' hm'
    obtain ⟨w,hw,hw'⟩ := ih (step s m) (legal_run hs [m]) hm' (by omega)
    exact ⟨m::w,by simp [hw],hw'⟩

def chosen (j : Label) := Selection.selected.testBit j.val = true
def exceptional (s : State) := ∀ b, a.depth (a.project s b) = 11

/-- Computed two-sided filter. The short side may differ for different states. -/
def filterOK := ∀ s, legal s → a.exceptional s ∨
    ∃ b j, a.marked (a.project s b) j ∧
      (a.depth (a.project s b) ≤ 9 ∨ (a.depth (a.project s b) = 10 ∧ chosen j))

def finish (p : Label → Prop) (n : Nat) := ∀ s b j, legal s →
  a.label (a.project s b) = some j → p j → within s n

/-- Conditional reduction only. In particular, finish chosen 22 is OPEN. -/
theorem reduce32
    (hl : a.lifts) (hd : a.descent) (hc : a.filterOK)
    (exceptions : ∀ s, legal s → a.exceptional s → within s 32)
    (base : a.finish (fun _ => True) 23)
    (improvement : a.finish chosen 22) : upper 32 := by
  intro s hs
  rcases hc s hs with he | ⟨b,j,hm,h⟩
  · exact exceptions s hs he
  obtain ⟨w, hw, hp⟩ := a.route hl hd b j s hs hm
  rcases h with h | ⟨h,hj⟩
  · exact prepend (base _ _ _ (legal_run hs w) hp trivial) (by omega)
  · exact prepend (improvement _ _ _ (legal_run hs w) hp hj) (by omega)

end Atlas
end Fto
