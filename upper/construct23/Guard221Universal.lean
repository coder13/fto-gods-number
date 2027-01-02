import Guard220Layers
import GuardSideCodec

/-! Universal selective guard lift. The selection and route table are
    physical obligations, separate from the ≤21 full-state solver. -/
namespace Fto.Construct23.Guard221Universal
open Fto Fto.Construct23.Guard220Layers Fto.Construct23.GuardSideCodec
open Fto.Construct23.GuardPatternTransfer

/-- If either selected side can be entered in two turns, a full-state
    solution on the union of the selected sides gives the global bound. -/
theorem upper_of_selected (h₀ h₁ : State → Prop)
    (solve : ∀ s, legal s → (h₀ s ∨ h₁ s) → within s 21)
    (access : ∀ s, legal s → near 2 h₀ s ∨ near 2 h₁ s) :
    upper 23 := by
  intro s hs
  rcases access s hs with ⟨w,hw,hh⟩ | ⟨w,hw,hh⟩
  · exact prepend (solve _ (legal_run hs w) (Or.inl hh)) (by omega)
  · exact prepend (solve _ (legal_run hs w) (Or.inr hh)) (by omega)

/-- A checked packed route produces the actual physical entry, including
    the zero- and one-turn cases. -/
theorem entry_access (e : Entry) (h : check e = true) (len : e.word.length ≤ 2)
    (s : State) (hs : pattern (slot e.side) (fun i => (label e.source i).val) s) :
    near 2 (pattern (slot e.side) (fun i => (label e.target i).val)) s :=
  ⟨e.word,len,check_sound e h s hs⟩

/-- Native selected-side counts imply the advertised product count,
    conditional on the partition census and distinct color assignments. -/
theorem selected_arithmetic :
    (263 * 15400 + 261 * 15400 - 263 * 261) * 576 = 4608551232 := by
  decide +kernel

/-- One universally accessible side alone suffices. The other side
    need not be selected, and the full-state bound is still charged. -/
theorem upper_of_one_side (h : State → Prop)
    (solve : ∀ s, legal s → h s → within s 21)
    (access : ∀ s, legal s → near 2 h s) : upper 23 := by
  intro s hs
  obtain ⟨w,hw,hh⟩ := access s hs
  exact prepend (solve _ (legal_run hs w) hh) (by omega)

theorem one_side_arithmetic :
    261 * 15400 * 576 = 2315174400 ∧
      263 * 15400 * 576 = 2332915200 ∧
      2315174400 ≤ 4608551232 := by
  decide +kernel

/-- Assemble a checked physical route bank. Coverage of source patterns
    and the full-state ≤21 target certificates are separate obligations. -/
theorem upper_of_bank (es : List Entry)
    (checks : es.all check = true)
    (lengths : ∀ e ∈ es, e.word.length ≤ 2)
    (cover : ∀ s, legal s → ∃ e ∈ es,
      pattern (slot e.side) (fun i => (label e.source i).val) s)
    (solve : ∀ e ∈ es, ∀ s, legal s →
      pattern (slot e.side) (fun i => (label e.target i).val) s → within s 21) :
    upper 23 := by
  intro s hs
  obtain ⟨e,he,hp⟩ := cover s hs
  have h := List.all_eq_true.mp checks e he
  exact prepend (solve e he _ (legal_run hs e.word) (check_sound e h s hp))
    (by have := lengths e he; omega)

#print axioms upper_of_bank
#print axioms upper_of_one_side
#print axioms one_side_arithmetic
#print axioms upper_of_selected
#print axioms entry_access
#print axioms selected_arithmetic
end Fto.Construct23.Guard221Universal
