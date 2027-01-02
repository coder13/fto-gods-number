import ShortRunGenerator
import NamedSlicePortfolio

/-! An exact target-owned full-slice criterion for charged alternating runs.
    Empty runs are permitted. The schedule is universal at budget k, while
    restricted schedules remain useful for cheaper sufficient tests. -/
namespace Fto.Construct23.UniversalMultiRun
open Fto Fto.Construct23.MultiRunRecognition Fto.Construct23.MultiRunMeet
open Fto.Construct23.ShortRunGenerator Fto.Construct23.Guard221Symmetry
open Fto.Construct23.NamedSlicePortfolio Fto.Fibre Fto.Lower.LegalCoordinates

def rounds : Nat → List Bool
  | 0 => []
  | n+1 => false :: true :: rounds n

private theorem side_cases (m : Move) : onSide false m ∨ onSide true m := by
  have h : ∀ m : Move, m ∈ alphabet false ∨ m ∈ alphabet true := by
    decide +kernel
  exact (h m).imp ((mem_alphabet false m).1) ((mem_alphabet true m).1)

private theorem words_empty (bs : List Bool) (s : State) : words bs s s 0 := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    exact ⟨[], 0, 0, by simp, by decide, by decide, ih⟩

/-- Each move fits into one A/B pair, with the unused board empty.
    The budget charges the actual move, including at every seam. -/
private theorem words_rounds (n : Nat) (s : State) (w : List Move)
    (hw : w.length ≤ n) : words (rounds n) s (run s w) w.length := by
  induction n generalizing s w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    rfl
  | succ n ih =>
    cases w with
    | nil => exact words_empty _ s
    | cons m w =>
      have hw' : w.length ≤ n := by simp only [List.length_cons] at hw; omega
      have h := ih (step s m) w hw'
      change words (false :: true :: rounds n) s (run (step s m) w) (w.length+1)
      rcases side_cases m with ha | hb
      · refine ⟨[m], 1, w.length, ?_, by simp, by omega, ?_⟩
        · simpa using ha
        · exact ⟨[], 0, w.length, by simp, by decide, by omega, h⟩
      · refine ⟨[], 0, w.length+1, by simp, by decide, by omega, ?_⟩
        exact ⟨[m], 1, w.length, by simpa using hb, by simp, by omega, h⟩

/-- Completeness as well as soundness for arbitrary physical destinations.
    The recognizer compares full states at all joins. -/
theorem exact_reach {s t : State} (hs : legal s) (k : Nat) :
    keys (rounds k) s t k ↔ ∃ w : List Move, w.length ≤ k ∧ run s w = t := by
  constructor
  · intro h
    exact words_path _ ((keys_iff _ hs k).1 h)
  · rintro ⟨w,hw,he⟩
    have h := words_rounds k s w hw
    rw [he] at h
    exact keys_mono _ ((keys_iff _ hs w.length).2 h) hw

theorem exact_bound {s : State} (hs : legal s) (k : Nat) :
    (∃ r : Fin 12, keys (rounds k) s (Orbit.frame r) k) ↔ within s k := by
  constructor
  · rintro ⟨r,h⟩
    obtain ⟨w,hw,he⟩ := (exact_reach hs k).1 h
    exact ⟨w,hw,r,he⟩
  · rintro ⟨w,hw,r,he⟩
    exact ⟨r,(exact_reach hs k).2 ⟨w,hw,he⟩⟩

/-- Every canonical legal join gets its own schedule, frame, and prices.
    This equivalence does not supply those schedules. -/
theorem exact_slice (p : Slice) (t : Position) (ht : sliceMatch p t.val) (k : Nat) :
    (∀ (q : Fin 369600) (e : Fin 239500800) (i : Fin 11520),
      ∃ r : Fin 12, keys (rounds k)
        (join (bodyAt (fiber p t q) e) (corner i)) (Orbit.frame r) k) ↔
      (∀ s, legal s → sliceMatch p s → within s k) := by
  constructor
  · intro h s hs hp
    obtain ⟨q,e,i,he⟩ := canonical_cover p t ht s hs hp
    have hl := (canonical_join p t ht q e i).1
    have hb := (exact_bound hl k).1 (h q e i)
    rwa [he] at hb
  · intro h q e i
    obtain ⟨hl,hp⟩ := canonical_join p t ht q e i
    exact (exact_bound hl k).2 (h _ hl hp)

#print axioms exact_reach
#print axioms exact_slice
end Fto.Construct23.UniversalMultiRun
