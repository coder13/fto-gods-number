import Std
/-! A finite catalogue cannot separate more outputs than it has entries. -/
namespace Fto.Construct23.CornerBankCapacity

theorem no_separated_bank {α β : Type} (bank : List α)
    (f : α → β) (words : Fin 11520 → α)
    (members : ∀ i, words i ∈ bank)
    (separated : Function.Injective (fun i => f (words i)))
    (small : bank.length < 11520) : False := by
  classical
  let idx := fun i => (List.get_of_mem (members i)).choose
  have hidx (i) : bank.get (idx i) = words i := (List.get_of_mem (members i)).choose_spec
  have inj : Function.Injective idx := by
    intro i j h
    apply separated
    change f (words i) = f (words j)
    rw [← hidx i, ← hidx j, h]
  have hn : ((List.finRange 11520).map idx).Nodup :=
    List.pairwise_map.mpr ((List.nodup_finRange _).imp
      (fun h e => h (inj e)))
  have hh := hn.length_le_of_subset
    (show (List.finRange 11520).map idx ⊆ List.finRange bank.length from
      fun x _ => List.mem_finRange x)
  simp only [List.length_map, List.length_finRange] at hh
  omega

/-- With minimum nonempty cost 12, a concatenation costing at most 23
    is itself a catalogue entry, provided the empty word is included. -/
theorem short_concat_mem {α : Type} (bank : List (List α))
    (empty : [] ∈ bank) (minimum : ∀ w ∈ bank, w = [] ∨ 12 ≤ w.length)
    (chunks : List (List α)) (members : ∀ w ∈ chunks, w ∈ bank)
    (cost : chunks.flatten.length ≤ 23) : chunks.flatten ∈ bank := by
  have short : ∀ (cs : List (List α)), (∀ w ∈ cs, w ∈ bank) →
      cs.flatten.length < 12 → cs.flatten = [] := by
    intro cs
    induction cs with
    | nil => simp
    | cons w ws ih =>
      intro hm hc
      rcases minimum w (hm w (by simp)) with hw | hw
      · subst w
        simpa using ih (fun v hv => hm v (by simp [hv])) (by simpa using hc)
      · simp only [List.flatten_cons, List.length_append] at hc
        omega
  induction chunks with
  | nil => simpa using empty
  | cons w ws ih =>
    have hw := members w (by simp)
    have hm : ∀ v ∈ ws, v ∈ bank := fun v hv => members v (by simp [hv])
    rcases minimum w hw with he | he
    · subst w
      simpa using ih hm (by simpa using cost)
    · have hc : ws.flatten.length < 12 := by
        simp only [List.flatten_cons, List.length_append] at cost
        omega
      simpa [short ws hm hc] using hw

end Fto.Construct23.CornerBankCapacity
#print axioms Fto.Construct23.CornerBankCapacity.no_separated_bank
#print axioms Fto.Construct23.CornerBankCapacity.short_concat_mem
