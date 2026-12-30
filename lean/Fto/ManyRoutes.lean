import Fto.Survivors
import Fto.Orbit
import Fto.Mass

namespace Fto.ManyRoutes

/-- The GPU transfer can be discarded for these positions. -/
def rescued := Orbit.From Sliced.Survivors.representative

theorem direct {s} (h : rescued s) : within s 32 :=
  Orbit.expand Sliced.Survivors.certificates _ h

/-- A short route count can be discharged either directly or by giving
    one actual entrance into a verified finish. A pre-existing direct
    proof may be used for positions with no such entrance. -/
def accounted (s : State) :=
  rescued s ∨ within s 26 ∨ ∃ w : List Move, w.length ≤ 10 ∧ within (run s w) 22

theorem sound {s} (h : accounted s) : within s 32 := by
  rcases h with h|h|⟨w,hw,h⟩
  · exact direct h
  · exact weaken h (by decide)
  · exact prepend h (by omega)

/-- If all of the short rows pass the transfer test or the direct check,
    no deficit term is needed. The congestion bound is still a hypothesis. -/
theorem incidence {β : Type} [DecidableEq β] (rows : List State)
    (ends : State → List β) (hard : List β) (cap budget : Nat)
    (unresolved : ∀ s ∈ rows, ¬ within s 32)
    (thin : ∀ s ∈ rows, (ends s).length < 33 → accounted s)
    (targets : ∀ s ∈ rows, ∀ j ∈ ends s, j ∈ hard)
    (tail : hard.length ≤ 2 * 307422631139)
    (bound : Mass.excess (rows.flatMap ends) hard cap ≤ budget) :
    33 * rows.length ≤ cap * (2 * 307422631139) + budget := by
  have deficit : Mass.shortage 33 rows ends ≤ 0 := by
    suffices ∀ rs : List State, (∀ x ∈ rs, x ∈ rows) → Mass.shortage 33 rs ends = 0 by
      exact Nat.le_of_eq (this rows (fun _ => id))
    intro rs sub
    induction rs with
    | nil => rfl
    | cons x rs ih =>
      have hx := sub x (by simp)
      have hw : 33 ≤ (ends x).length :=
        Nat.le_of_not_lt (fun h => unresolved x hx (sound (thin x hx h)))
      specialize ih (fun s hs => sub s (by simp [hs]))
      change 33 - (ends x).length + Mass.shortage 33 rs ends = 0
      omega
  have result := Mass.generalIncidence rows ends hard 33 cap budget 0 targets deficit tail bound
  rw [Nat.add_zero] at result
  exact result

end Fto.ManyRoutes
