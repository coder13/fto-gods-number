import Fto.Model

/-! Charged alignment certificates and the arithmetic of a restricted
    centre-first capacity bound. Concrete projection counts are external. -/
namespace Fto.Lower.FixedCenterAlignment

open Fto

def back (w : List Move) : List Move := w.reverse.map inverse

theorem run_back (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    simp only [back, List.reverse_cons, List.map_append, List.map_cons,
      List.map_nil]
    change run (run (step s m) w) ((w.reverse.map inverse) ++ [inverse m]) = s
    rw [run_append]
    change step (run (run (step s m) w) (back w)) (inverse m) = s
    rw [ih, undo_step]

theorem inverse_involutive : ∀ m : Move, inverse (inverse m) = m := by decide +kernel

theorem back_back (w : List Move) : back (back w) = w := by
  simp [back, List.map_reverse, List.map_map, Function.comp_def, inverse_involutive]

theorem run_front (s : State) (w : List Move) : run (run s (back w)) w = s := by
  have h := run_back s (back w)
  rwa [back_back] at h

/-- A full-state match transfers a solved-frame witness. Merely matching
    centre colours does not discharge the hypothesis. -/
theorem aligned (s f : State) (u v : List Move) (n : Nat)
    (matchFull : run s u = run f v) (frame : goal f)
    (cost : u.length + v.length ≤ n) : within s n := by
  refine ⟨u ++ back v, ?_, ?_⟩
  · simpa [back] using cost
  · rw [run_append, matchFull, run_back]
    exact frame

/-- Cauchy bounds for one or two unconstrained middle turns are applied
    per solved frame. These numerals are the audited native inventories. -/
def fibre : Nat := 2759049216000
def r11 : Nat := 717393
def r12 : Nat := 7850193
def norm6 : Nat := 7653609
def r13 : Nat := r12 + 12*16*norm6
def r14 : Nat := r12 + 12*(16+16^2)*norm6

theorem r13_value : r13 = 1477343121 := by decide
theorem r14_value : r14 = 24989229969 := by decide

def shortCap : Nat := 6*r14 + 25*r13 + 215*r12

theorem shortCap_value : shortCap = 188556749334 := by decide
theorem shortCap_less_than_tenth : 10*shortCap < fibre := by decide
theorem missing_lower : fibre - shortCap = 2570492466666 := by decide

/-- If the concrete inventory bounds each alignment's contribution, all
    paths in this restricted schedule leave a nonempty complement. -/
theorem restricted_veto (covered : Nat) (bound : covered ≤ shortCap) :
    covered < fibre := by
  have h : shortCap < fibre := by decide
  omega

#print axioms run_back
#print axioms aligned
#print axioms restricted_veto

end Fto.Lower.FixedCenterAlignment
