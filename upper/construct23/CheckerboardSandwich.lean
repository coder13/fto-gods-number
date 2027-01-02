import CheckerSideSwap
import TritOwnership

/-! Cost a B–move–B route with the certified checkerboard shell.
    The middle move may be on either side. -/
namespace Fto.Construct23.CheckerboardSandwich
open Fto Fto.Algebra CheckerSideSwap

theorem bounded_run (s : State) (hs : bounded s) (w : List Move) :
    bounded (run s w) := by
  induction w generalizing s with
  | nil => exact hs
  | cons m w ih => exact ih (step s m) (fun i => hs (src m i))

def route (u : List Shift) (m : Move) (v : List Shift) : List Move :=
  u.map bmove ++ [m] ++ v.map bmove

theorem route_length (u v : List Shift) (m : Move) :
    (route u m v).length = u.length + 1 + v.length := by
  simp [route, List.length_append, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]

-- The two replacements are independently priced. Neither replacement
-- changes the full endpoint, including the inactive checkerboard.
theorem join {u v u' v' : List Shift} (m : Move)
    (hu : ∀ s, bounded s → run s (u'.map bmove) = run s (u.map bmove))
    (hv : ∀ s, bounded s → run s (v'.map bmove) = run s (v.map bmove))
    (s : State) (hs : bounded s) :
    run s (route u' m v') = run s (route u m v) := by
  have h := bounded_run (run s (u.map bmove))
    (bounded_run s hs (u.map bmove)) [m]
  unfold route
  simp only [run_append, hu s hs]
  exact hv _ h

theorem eleven (u v : List Shift) (m : Move) :
    ∃ u' v' : List Shift, (route u' m v').length ≤ 23 ∧
      ∀ s, bounded s → run s (route u' m v') = run s (route u m v) := by
  obtain ⟨u', hu, eu⟩ := CheckerSideSwap.eleven u
  obtain ⟨v', hv, ev⟩ := CheckerSideSwap.eleven v
  refine ⟨u', v', ?_, join m eu ev⟩
  rw [route_length]
  omega

theorem ten (u : List Shift) (h₁ : cWord u ≠ id) (h₂ : cWord u ≠ Algebra.flip) :
    ∃ v : List Shift, v.length ≤ 10 ∧
      ∀ s, bounded s → run s (v.map bmove) = run s (u.map bmove) := by
  obtain ⟨v,hv,hc,he⟩ := HA.short u h₁ h₂
  exact ⟨v,hv,fun s hs => same_run hc he s hs⟩

theorem twentyOne (u v : List Shift) (m : Move)
    (hu₁ : cWord u ≠ id) (hu₂ : cWord u ≠ Algebra.flip)
    (hv₁ : cWord v ≠ id) (hv₂ : cWord v ≠ Algebra.flip) :
    ∃ u' v' : List Shift, (route u' m v').length ≤ 21 ∧
      ∀ s, bounded s → run s (route u' m v') = run s (route u m v) := by
  obtain ⟨u', hu, eu⟩ := ten u hu₁ hu₂
  obtain ⟨v', hv, ev⟩ := ten v hv₁ hv₂
  refine ⟨u', v', ?_, join m eu ev⟩
  rw [route_length]
  omega

theorem covered (s : State) (hs : bounded s) (n : Nat) (hn : within s n)
    (u v : List Shift) (m : Move) : within (run s (route u m v)) (n+23) := by
  obtain ⟨u',v',hl,he⟩ := eleven u v m
  rw [← he s hs]
  exact weaken (TritOwnership.within_run hn _) (Nat.add_le_add_left hl n)

#print axioms eleven
#print axioms twentyOne
#print axioms covered
end Fto.Construct23.CheckerboardSandwich
