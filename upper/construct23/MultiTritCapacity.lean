import MultiTritPriced

/-! Cost arithmetic for the fixed priced all-trit bank. The word count is
    an upper bound on tuples, with no quotient by collisions. -/
namespace Fto.Construct23.MultiTritCapacity
open Fto Fto.Construct23.MultiTritSymmetry Fto.Construct23.MultiTritPriced
open Fto.Construct23.MultiTritSliceCriterion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def prices : List Nat :=
  (List.finRange 96).map (fun i => price (.inl i)) ++
  (List.finRange 81).map (fun i => price (.inr i))

def words : Nat → List (List Move)
  | 0 => [[]]
  | d+1 => [] :: (List.finRange 16).flatMap
      (fun m => (words d).map (fun w => m :: w))

def wordSlots : Nat → Nat
  | 0 => 1
  | d+1 => 1 + 16 * wordSlots d

theorem words_complete (w : List Move) (d : Nat) (h : w.length ≤ d) :
    w ∈ words d := by
  induction d generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    simp [this, words]
  | succ d ih =>
    cases w with
    | nil => simp [words]
    | cons m w =>
      apply List.mem_cons_of_mem
      apply List.mem_flatMap.mpr
      exact ⟨m, List.mem_finRange m, List.mem_map.mpr
        ⟨w, ih w (by simpa using h), rfl⟩⟩

theorem words_sound (w : List Move) (d : Nat) (h : w ∈ words d) :
    w.length ≤ d := by
  induction d generalizing w with
  | zero =>
    have : w = [] := by simpa [words] using h
    simp [this]
  | succ d ih =>
    change w ∈ [] :: _ at h
    rcases List.mem_cons.mp h with he | he
    · simp [he]
    · obtain ⟨m,_,hm⟩ := List.mem_flatMap.mp he
      obtain ⟨v,hv,rfl⟩ := List.mem_map.mp hm
      have := ih v hv
      simp only [List.length_cons]
      omega

private theorem sum_const (n k : Nat) :
    ((List.finRange n).map (fun _ => k)).sum = n*k := by
  have aux {α : Type} (l : List α) :
      (l.map (fun _ => k)).sum = l.length * k := by
    induction l with
    | nil => simp
    | cons a l ih => simp [ih, Nat.succ_mul, Nat.add_comm]
  simpa using aux (List.finRange n)

theorem words_length (d : Nat) : (words d).length = wordSlots d := by
  induction d with
  | zero => rfl
  | succ d ih =>
    simp only [words, List.length_cons, List.length_flatMap, List.length_map, ih]
    rw [sum_const]
    simp only [wordSlots]
    omega

def tupleSlots : Nat :=
  ((prices.map fun p => wordSlots (23-p)).sum) * 576 * 11520

theorem price_range :
    (∀ i : Fin 96, 16 ≤ price (.inl i) ∧ price (.inl i) ≤ 23) ∧
    (∀ i : Fin 81, 16 ≤ price (.inr i) ∧ price (.inr i) ≤ 23) := by
  decide +kernel

theorem slots_exact : tupleSlots = 2139028781875200 := by
  decide +kernel

theorem slots_less_than_slice : tupleSlots < 1019744590233600000 := by
  rw [slots_exact]
  decide

private theorem flat_length {α β : Type} (l : List α) (f : α → List β)
    (k : Nat) (h : ∀ x ∈ l, (f x).length = k) :
    (l.flatMap f).length = l.length * k := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have ha := h a (List.mem_cons_self ..)
    have hl : ∀ x ∈ l, (f x).length = k :=
      fun x hx => h x (List.mem_cons_of_mem _ hx)
    change (f a ++ l.flatMap f).length = (l.length + 1) * k
    rw [List.length_append, ha, ih hl, Nat.succ_mul]
    omega

private def frames : List Symmetry.Index :=
  (List.finRange 12).flatMap fun r => (List.finRange 48).map fun c => (r,c)

private theorem frames_length : frames.length = 576 := by decide +kernel

private theorem frames_mem (g : Symmetry.Index) : g ∈ frames := by
  rcases g with ⟨r,c⟩
  exact List.mem_flatMap.mpr ⟨r, List.mem_finRange r,
    List.mem_map.mpr ⟨c,List.mem_finRange c,rfl⟩⟩

private def families : List Family :=
  (List.finRange 96).map Sum.inl ++ (List.finRange 81).map Sum.inr

private theorem families_mem (i : Family) : i ∈ families := by
  cases i with
  | inl i => exact List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨i,List.mem_finRange i,rfl⟩))
  | inr i => exact List.mem_append.mpr (Or.inr (List.mem_map.mpr ⟨i,List.mem_finRange i,rfl⟩))

private theorem families_prices : families.map price = prices := by
  simp [families, prices, List.map_append, List.map_map, Function.comp_def]

noncomputable def bankFor (i : Family) : List State :=
  (words (23 - price i)).flatMap fun w => frames.flatMap fun g =>
    (List.finRange 11520).map fun c => run (placed g i c) w

noncomputable def bank : List State := families.flatMap bankFor

theorem bank_contains (g : Symmetry.Index) (i : Family) (c : Shell.Index)
    (w : List Move) (hw : w.length ≤ 23 - price i) :
    run (placed g i c) w ∈ bank := by
  apply List.mem_flatMap.mpr
  refine ⟨i, families_mem i, ?_⟩
  apply List.mem_flatMap.mpr
  refine ⟨w, words_complete w _ hw, ?_⟩
  apply List.mem_flatMap.mpr
  exact ⟨g, frames_mem g, List.mem_map.mpr ⟨c,List.mem_finRange c,rfl⟩⟩

private theorem price_le (i : Family) : price i ≤ 23 := by
  cases i with
  | inl i => exact (price_range.1 i).2
  | inr i => exact (price_range.2 i).2

theorem bank_sound {s : State} (hs : s ∈ bank) :
    legal s ∧ within s 23 := by
  obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hs
  obtain ⟨w,hw,hg⟩ := List.mem_flatMap.mp hi
  obtain ⟨g,_,hc⟩ := List.mem_flatMap.mp hg
  obtain ⟨c,_,rfl⟩ := List.mem_map.mp hc
  have h := Fto.Construct23.MultiTritPriced.endpoint_spec
    (fun _ : Unit => (g,i)) (fun _ => w) ((),c)
  exact ⟨h.1, weaken h.2 (by
    change price i + w.length ≤ 23
    have := words_sound w _ hw
    have := price_le i
    omega)⟩

private theorem bankFor_length (i : Family) :
    (bankFor i).length = wordSlots (23-price i) * (576*11520) := by
  have inner (w : List Move) :
      (frames.flatMap (fun g =>
        (List.finRange 11520).map fun c => run (placed g i c) w)).length =
          576*11520 := by
    rw [flat_length _ _ 11520 (by intro g _; simp), frames_length]
  unfold bankFor
  rw [flat_length _ _ _ (fun w _ => inner w), words_length]

private theorem sum_scaled {α : Type} (l : List α) (f : α → Nat) (k : Nat) :
    (l.map (fun x => f x * k)).sum = (l.map f).sum * k := by
  induction l with
  | nil => simp
  | cons a l ih => simp [ih, Nat.add_mul]

/-- The list is a symbolic enumeration of physical states, with repetitions
    allowed. Its length bounds the number of distinct covered states. -/
theorem bank_length : bank.length = tupleSlots := by
  unfold bank
  rw [List.length_flatMap]
  have h : (families.map fun i => (bankFor i).length) =
      families.map (fun i => wordSlots (23-price i) * (576*11520)) := by
    exact List.map_congr_left (fun i _ => bankFor_length i)
  rw [h, sum_scaled]
  unfold tupleSlots
  rw [← families_prices, List.map_map]
  simp only [Function.comp_def, Nat.mul_assoc]

#print axioms price_range
#print axioms words_complete
#print axioms words_sound
#print axioms words_length
#print axioms slots_exact
#print axioms slots_less_than_slice
#print axioms bank_contains
#print axioms bank_sound
#print axioms bank_length
end Fto.Construct23.MultiTritCapacity
