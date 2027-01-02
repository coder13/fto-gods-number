import Fto.Model
import SynchronizedFibres

/-! Exact interruption counts for checkerboard paths with free B words.
    The free words are existential, so their physical costs are unbounded. -/
namespace Fto.Construct23.InterruptedPaths
open Fto SynchronizedFibres

def exactN {A S : Type} (r : A → S → S → Prop) (n : Nat) (s t : S) :=
  ∃ w : List A, w.length = n ∧ Path r w s t

theorem pad_one {A S : Type} {r : A → S → S → Prop}
    (split : ∀ a s t, r a s t → ∃ b c u, r b s u ∧ r c u t)
    {n : Nat} (hn : 0 < n) {s t : S} (h : exactN r n s t) : exactN r (n+1) s t := by
  obtain ⟨w, hw, hp⟩ := h
  cases w with
  | nil => simp at hw; omega
  | cons a w =>
    cases hp with
    | cons ha ht =>
      obtain ⟨b,c,u,hb,hc⟩ := split a _ _ ha
      exact ⟨b :: c :: w, by simp only [List.length_cons] at *; omega,
        Path.cons hb (Path.cons hc ht)⟩

theorem pad_positive {A S : Type} {r : A → S → S → Prop}
    (split : ∀ a s t, r a s t → ∃ b c u, r b s u ∧ r c u t)
    {n k : Nat} (hn : 0 < n) (hk : n ≤ k) {s t : S} (h : exactN r n s t) :
    exactN r k s t := by
  have aux : ∀ d, exactN r (n+d) s t := by
    intro d
    induction d with
    | zero => simpa using h
    | succ d ih => exact pad_one (n:=n+d) split (by omega) ih
  have he : n + (k-n) = k := by omega
  simpa only [he] using aux (k-n)

/- This version uses separate predicates for the free checkerboard and
   the interruptions. -/
def via (free paid : Move → Prop) (a : Move) (s t : State) : Prop :=
  paid a ∧ ∃ u v : List Move, (∀ m ∈ u, free m) ∧
    (∀ m ∈ v, free m) ∧ run (step (run s u) a) v = t

theorem two_inverse (s : State) (m : Move) :
    step (step s (inverse m)) (inverse m) = step s m := by
  have h : ∀ m : Move, ∀ i : Site,
      src (inverse m) (src (inverse m) i) = src m i := by decide +kernel
  funext i
  exact congrArg s (h m i)

theorem via_split (free paid : Move → Prop)
    (closed : ∀ m, paid m → paid (inverse m)) :
    ∀ a s t, via free paid a s t →
      ∃ b c u, via free paid b s u ∧ via free paid c u t := by
  intro a s t h
  obtain ⟨ha, u, v, hu, hv, he⟩ := h
  let z := step (run s u) (inverse a)
  refine ⟨inverse a, inverse a, z, ?_, ?_⟩
  · exact ⟨closed a ha, u, [], hu, by simp, rfl⟩
  · refine ⟨closed a ha, [], v, by simp, hv, ?_⟩
    change run (step (step (run s u) (inverse a)) (inverse a)) v = t
    rw [two_inverse]
    exact he

theorem via_return (free paid : Move → Prop) (a : Move)
    (ha : paid a) (hi : paid (inverse a)) (s : State) :
    exactN (via free paid) 2 s s := by
  have h₁ : via free paid a s (step s a) :=
    ⟨ha, [], [], by simp, by simp, rfl⟩
  have h₂ : via free paid (inverse a) (step s a) s :=
    ⟨hi, [], [], by simp, by simp, undo_step s a⟩
  exact ⟨[a, inverse a], rfl, Path.cons h₁ (Path.cons h₂ (Path.nil _))⟩

theorem via_pad (free paid : Move → Prop)
    (closed : ∀ m, paid m → paid (inverse m))
    {n k : Nat} (hk : n ≤ k) (hk2 : 2 ≤ k) {s t : State}
    (h : exactN (via free paid) n s t) (a : Move) (ha : paid a) :
    exactN (via free paid) k s t := by
  by_cases hn : n = 0
  · subst n
    obtain ⟨w, hw, hp⟩ := h
    have : w = [] := List.eq_nil_of_length_eq_zero hw
    subst w
    cases hp
    exact pad_positive (via_split free paid closed) (by decide : 0 < 2) hk2
      (via_return free paid a ha (closed a ha) s)
  · exact pad_positive (via_split free paid closed) (by omega) hk h

def freeEnd (free : Move → Prop) (s t : State) :=
  ∃ u : List Move, (∀ m ∈ u, free m) ∧ run s u = t

-- A free suffix is needed for the zero-interruption case as well.
theorem at_most_exact (free paid : Move → Prop)
    (closed : ∀ m, paid m → paid (inverse m)) (a : Move) (ha : paid a)
    {n k : Nat} (hn : n ≤ k) (hk : 2 ≤ k) {s t : State}
    (h : ∃ v, exactN (via free paid) n s v ∧ freeEnd free v t) :
    ∃ v, exactN (via free paid) k s v ∧ freeEnd free v t := by
  obtain ⟨v, hp, hf⟩ := h
  exact ⟨v, via_pad free paid closed hn hk hp a ha, hf⟩

#print axioms two_inverse
#print axioms via_split
#print axioms via_pad
#print axioms at_most_exact
end Fto.Construct23.InterruptedPaths
