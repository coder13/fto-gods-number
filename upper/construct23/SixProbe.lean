import CornerFingerprint

/-! A six-probe alternative with unconditional soundness for B words.
    The extra probe avoids assuming the five-probe decoder round trip. -/
namespace Fto.Construct23.SixProbe
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap

def probe (j : Fin 6) : Tip :=
  ([6,9,4,1,11,2] : List Tip).getD j.val 0

def key (f : Tip → Tip) (j : Fin 6) : Nat :=
  (tipSite 0 (f (probe j))).val / 2

theorem half_injective : Function.Injective (fun i : Tip => (tipSite 0 i).val / 2) := by
  have h : ∀ i j : Tip, (tipSite 0 i).val / 2 = (tipSite 0 j).val / 2 → i = j := by
    decide +kernel
  exact h

theorem probe_cover : ∀ i : Tip, ∃ j : Fin 6, i = probe j ∨ i = flip (probe j) := by
  decide +kernel

theorem word_flip (w : List Shift) (i : Tip) :
    cWord w (flip i) = flip (cWord w i) := by
  induction w generalizing i with
  | nil => rfl
  | cons m w ih =>
    change corner (move m) (cWord w (flip i)) = flip (corner (move m) (cWord w i))
    rw [ih, flip_corner]

theorem word_surjective (w : List Shift) : Function.Surjective (cWord w) := by
  exact fun i => ⟨cWord (back w) i, c_back w i⟩

theorem same_corner {u v : List Shift} (h : key (cWord u) = key (cWord v)) :
    cWord u = cWord v := by
  have hp : ∀ j, cWord u (probe j) = cWord v (probe j) := by
    intro j
    exact half_injective (congrFun h j)
  funext i
  obtain ⟨j, hj | hj⟩ := probe_cover i
  · rw [hj, hp]
  · rw [hj, word_flip, word_flip, hp]

theorem same_physical {u v : List Shift} (hc : key (cWord u) = key (cWord v))
    (he : eWord u = eWord v) (s : State) (hs : bounded s) :
    run s (u.map bmove) = run s (v.map bmove) :=
  CheckerSideSwap.same_run (same_corner hc) he s hs

/-- The sixth probe needs only its choice within the remaining flip pair. -/
def orientation (i : Tip) : Bool := i.val < (flip i).val

theorem orientation_flip : ∀ i, orientation (flip i) ≠ orientation i := by
  decide +kernel

theorem word_injective (w : List Shift) : Function.Injective (cWord w) := by
  induction w with
  | nil => exact fun _ _ h => h
  | cons m w ih =>
    intro i j h
    have h' : corner (move m) (cWord w i) = corner (move m) (cWord w j) := h
    have q := congrArg (corner (inverse (move m))) h'
    rw [corner_inv', corner_inv'] at q
    exact ih q

theorem probe_first : ∀ j : Fin 5, probe (Fin.castLE (by decide) j) ≠ probe 5 ∧
    flip (probe (Fin.castLE (by decide) j)) ≠ probe 5 := by decide +kernel

theorem first_five : ∀ i : Tip,
    (∃ j : Fin 5, i = probe (Fin.castLE (by decide) j) ∨
      i = flip (probe (Fin.castLE (by decide) j))) ∨
    i = probe 5 ∨ i = flip (probe 5) := by decide +kernel

theorem same_corner_five_bit {u v : List Shift}
    (h : CornerFingerprint.key (cWord u) = CornerFingerprint.key (cWord v))
    (bit : orientation (cWord u (probe 5)) = orientation (cWord v (probe 5))) :
    cWord u = cWord v := by
  have hp : ∀ j : Fin 5, cWord u (probe (Fin.castLE (by decide) j)) =
      cWord v (probe (Fin.castLE (by decide) j)) := by
    intro j
    have eq : cWord u (probe (Fin.castLE (by decide) j)) =
        cWord v (probe (Fin.castLE (by decide) j)) := by
      have hj := congrFun h j
      unfold CornerFingerprint.key at hj
      have hpj : (CornerFingerprint.probes j).2 = probe (Fin.castLE (by decide) j) := by
        exact (by decide +kernel : ∀ j : Fin 5,
          (CornerFingerprint.probes j).2 = probe (Fin.castLE (by decide) j)) j
      have inj : ∀ j : Fin 5, Function.Injective
          (fun i : Tip => (tipSite (CornerFingerprint.probes j).1 i).val / 2) := by
        have test : ∀ (j : Fin 5) (i k : Tip),
            (tipSite (CornerFingerprint.probes j).1 i).val / 2 =
            (tipSite (CornerFingerprint.probes j).1 k).val / 2 → i = k := by
          decide +kernel
        exact test
      rw [hpj] at hj
      exact inj j hj
    exact eq
  have last : cWord u (probe 5) = cWord v (probe 5) := by
    obtain ⟨i,hi⟩ := word_surjective u (cWord v (probe 5))
    rcases first_five i with ⟨j,hj|hj⟩ | hj | hj
    · rw [hj, hp] at hi
      exact False.elim ((probe_first j).1 (word_injective v hi))
    · rw [hj, word_flip, hp, ← word_flip] at hi
      exact False.elim ((probe_first j).2 (word_injective v hi))
    · rw [hj] at hi
      exact hi
    · rw [hj, word_flip] at hi
      have b : orientation (flip (cWord u (probe 5))) = orientation (cWord u (probe 5)) := by
        rw [hi, ← bit]
      exact False.elim (orientation_flip _ b)
  apply same_corner
  funext j
  by_cases hj : j.val < 5
  · exact congrArg (fun i => (tipSite 0 i).val / 2) (hp ⟨j.val,hj⟩)
  · have hj' : j = 5 := Fin.ext (by omega)
    rw [hj']
    exact congrArg (fun i => (tipSite 0 i).val / 2) last

theorem same_physical_five_bit {u v : List Shift}
    (hc : CornerFingerprint.key (cWord u) = CornerFingerprint.key (cWord v))
    (bit : orientation (cWord u (probe 5)) = orientation (cWord v (probe 5)))
    (he : eWord u = eWord v) (s : State) (hs : bounded s) :
    run s (u.map bmove) = run s (v.map bmove) :=
  CheckerSideSwap.same_run (same_corner_five_bit hc bit) he s hs

#print axioms same_physical
#print axioms same_physical_five_bit
end Fto.Construct23.SixProbe
