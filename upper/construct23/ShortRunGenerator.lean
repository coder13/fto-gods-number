import MultiRunMeet

/-! Finite, charged generation for a specified run schedule. The generator
    enumerates words, not full states. Endpoint collisions remain possible. -/
namespace Fto.Construct23.ShortRunGenerator
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.AlternatingRecognition Fto.Construct23.MultiRunRecognition
open Fto.Construct23.MultiRunMeet

def alphabet (b : Bool) : List Move :=
  (List.finRange 8).map (if b then bmove else move)

theorem mem_alphabet (b : Bool) (m : Move) : m ∈ alphabet b ↔ onSide b m := by
  cases b with
  | false =>
    simp only [alphabet, Bool.false_eq_true, ↓reduceIte, List.mem_map,
      List.mem_finRange, true_and]
    rfl
  | true =>
    simp only [alphabet, ↓reduceIte, List.mem_map, List.mem_finRange, true_and]
    exact ⟨fun ⟨i,hi⟩ => hi ▸ bmove_onB i, fun h => bmove_surj m h⟩

def sideWords (b : Bool) : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: (alphabet b).flatMap (fun m => (sideWords b n).map (m :: ·))

theorem mem_sideWords (b : Bool) (n : Nat) (w : List Move) :
    w ∈ sideWords b n ↔ w.length ≤ n ∧ ∀ m ∈ w, onSide b m := by
  induction n generalizing w with
  | zero =>
    cases w with
    | nil => simp [sideWords]
    | cons m w => simp [sideWords]
  | succ n ih =>
    cases w with
    | nil => simp [sideWords]
    | cons m w =>
      constructor
      · intro h
        rcases List.mem_cons.mp h with h | h
        · contradiction
        · obtain ⟨j,hj,hjw⟩ := List.mem_flatMap.mp h
          obtain ⟨v,hv,he⟩ := List.mem_map.mp hjw
          have hjm : j = m := List.cons.inj he |>.1
          have hvw : v = w := List.cons.inj he |>.2
          subst j
          subst v
          obtain ⟨hl,hs⟩ := (ih w).1 hv
          refine ⟨?_,?_⟩
          · simp only [List.length_cons]; omega
          · intro x hx
            rcases List.mem_cons.mp hx with hx | hx
            · subst x; exact (mem_alphabet b m).1 hj
            · exact hs x hx
      · rintro ⟨hl,hs⟩
        apply List.mem_cons.mpr
        right
        apply List.mem_flatMap.mpr
        refine ⟨m,(mem_alphabet b m).2 (hs m (by simp)),?_⟩
        have hl' : w.length ≤ n := by simp only [List.length_cons] at hl; omega
        exact List.mem_map.mpr ⟨w,(ih w).2 ⟨hl',
          fun j hj => hs j (by simp [hj])⟩,rfl⟩

/-- All concatenations with the stated side order and total price at most k. -/
def generate : List Bool → Nat → List (List Move)
  | [], _ => [[]]
  | b :: bs, k => (sideWords b k).flatMap fun w =>
      (generate bs (k-w.length)).map (w ++ ·)

theorem generate_sound (bs : List Bool) (k : Nat) (w : List Move)
    (h : w ∈ generate bs k) {s : State} : words bs s (run s w) k := by
  induction bs generalizing k w s with
  | nil =>
    have hw : w = [] := by simpa [generate] using h
    subst w
    rfl
  | cons b bs ih =>
    obtain ⟨u,hu,huw⟩ := List.mem_flatMap.mp h
    obtain ⟨v,hv,he⟩ := List.mem_map.mp huw
    subst w
    obtain ⟨hl,hs⟩ := (mem_sideWords b k u).1 hu
    refine ⟨u,u.length,k-u.length,hs,Nat.le_refl _,by omega,?_⟩
    rw [run_append]
    exact ih _ _ hv

theorem generate_complete (bs : List Bool) {s t : State} {k : Nat}
    (h : words bs s t k) : ∃ w ∈ generate bs k, run s w = t := by
  induction bs generalizing s k with
  | nil => exact ⟨[],by simp [generate],h⟩
  | cons b bs ih =>
    obtain ⟨u,d,n,hs,hd,hk,ht⟩ := h
    -- The suffix is allowed the full residual budget.
    have hm : ∀ (ls : List Bool) (x y : State) (a c : Nat),
        words ls x y a → a ≤ c → words ls x y c := by
      intro ls
      induction ls with
      | nil => intro x y a c hh _; exact hh
      | cons f ls ih =>
        intro x y a c hh hac
        obtain ⟨v,e,n,hv,he,hn,ht⟩ := hh
        exact ⟨v,e,n,hv,he,by omega,ht⟩
    obtain ⟨v,hv,he⟩ := ih (hm bs _ _ _ _ ht (show n ≤ k-u.length by omega))
    refine ⟨u ++ v,?_,?_⟩
    · apply List.mem_flatMap.mpr
      exact ⟨u,(mem_sideWords b k u).2 ⟨by omega,hs⟩,
        List.mem_map.mpr ⟨v,hv,rfl⟩⟩
    · rw [run_append,he]

/-- Exact finite recognition, including actual turn charges. This is a
    bounded schedule result and does not assert coverage of a named slice. -/
theorem generate_iff (bs : List Bool) {s t : State} (hs : legal s) (k : Nat) :
    (∃ w ∈ generate bs k, run s w = t) ↔ keys bs s t k := by
  constructor
  · rintro ⟨w,hw,he⟩
    apply (keys_iff bs hs k).2
    rw [← he]
    exact generate_sound bs k w hw
  · intro h
    exact generate_complete bs ((keys_iff bs hs k).1 h)

#print axioms generate_iff
end Fto.Construct23.ShortRunGenerator
