import Fto.Lower.PhysicalNormalizer

/-! Relate an injective physical rank to the native body-first ordering. -/
namespace Fto.Lower.PhysicalLexRank
open Fto Fto.Lower.PhysicalNormalizer
set_option maxRecDepth 8192

theorem digitsCongr (n : Nat) (f g : Nat → Nat)
    (h : ∀ i, i < n → f i = g i) : digits n f = digits n g := by
  induction n generalizing f g with
  | zero => rfl
  | succ n ih =>
    change f 0 + 60 * digits n _ = g 0 + 60 * digits n _
    rw [h 0 (by omega), ih _ _ (fun i hi => h _ (by omega))]

def More (n : Nat) (f g : Nat → Nat) : Prop :=
  ∃ k, k < n ∧ f k < g k ∧ ∀ j, k < j → j < n → f j = g j

theorem digitsLess (n : Nat) (f g : Nat → Nat)
    (hf : ∀ i, i < n → f i < 60) (hg : ∀ i, i < n → g i < 60) :
    digits n f < digits n g ↔ More n f g := by
  induction n generalizing f g with
  | zero => simp [digits, More]
  | succ n ih =>
    let f' := fun i => f (i+1)
    let g' := fun i => g (i+1)
    have ff : ∀ i, i < n → f' i < 60 := fun i hi => hf _ (by omega)
    have gg : ∀ i, i < n → g' i < 60 := fun i hi => hg _ (by omega)
    have f0 := hf 0 (by omega)
    have g0 := hg 0 (by omega)
    change f 0 + 60 * digits n f' < g 0 + 60 * digits n g' ↔ _
    constructor
    · intro h
      by_cases lt : digits n f' < digits n g'
      · obtain ⟨k,hk,hl,he⟩ := (ih f' g' ff gg).mp lt
        exact ⟨k+1, by omega, hl, fun j hj hn => by
          cases j with
          | zero => omega
          | succ j => exact he j (by omega) (by omega)⟩
      · have eq : digits n f' = digits n g' := by omega
        have tail : ∀ j, j < n → f' j = g' j :=
          digitsInjective n f' g' ff gg eq
        refine ⟨0, by omega, by omega, ?_⟩
        intro j hj hn
        cases j with
        | zero => omega
        | succ j => exact tail j (by omega)
    · rintro ⟨k,hk,hl,he⟩
      cases k with
      | zero =>
        have eq : digits n f' = digits n g' :=
          digitsCongr n f' g' (fun j hj => he (j+1) (by omega) (by omega))
        omega
      | succ k =>
        have lt : digits n f' < digits n g' := (ih f' g' ff gg).mpr
          ⟨k, by omega, hl, fun j hj hn => he (j+1) (by omega) (by omega)⟩
        omega

/-- Index order used by the native key: edges, centres, then corners. -/
def prioritySite (i : Site) : Site :=
  if h : i.val < 36 then ⟨i.val+24, by omega⟩
  else ⟨i.val-36, by have := i.isLt; omega⟩

def reverseSite (i : Site) : Site := ⟨59-i.val, by have := i.isLt; omega⟩

theorem reverseTwice (i : Site) : reverseSite (reverseSite i) = i := by
  apply Fin.ext
  have := i.isLt
  simp [reverseSite]
  omega

def nativeRank (s : State) : Nat :=
  digits 60 (fun i => s (prioritySite (reverseSite (Fin.ofNat 60 i))))

def NativeLess (s t : State) : Prop :=
  ∃ i : Site, s (prioritySite i) < t (prioritySite i) ∧
    ∀ j : Site, j.val < i.val → s (prioritySite j) = t (prioritySite j)

theorem rankLess {s t : State} (hs : Bounded s) (ht : Bounded t) :
    nativeRank s < nativeRank t ↔ NativeLess s t := by
  let f := fun i => s (prioritySite (reverseSite (Fin.ofNat 60 i)))
  let g := fun i => t (prioritySite (reverseSite (Fin.ofNat 60 i)))
  have hf : ∀ i, i < 60 → f i < 60 := fun i _ => hs _
  have hg : ∀ i, i < 60 → g i < 60 := fun i _ => ht _
  change digits 60 f < digits 60 g ↔ _
  rw [digitsLess 60 f g hf hg]
  constructor
  · rintro ⟨k,hk,hl,he⟩
    let i := reverseSite (⟨k,hk⟩ : Site)
    have fi : Fin.ofNat 60 k = (⟨k,hk⟩ : Site) := Fin.ext (Nat.mod_eq_of_lt hk)
    refine ⟨i, ?_, ?_⟩
    · simpa only [f,g,fi] using hl
    · intro j hj
      let l := reverseSite j
      have hlk : k < l.val := by
        have := j.isLt
        dsimp [i,l,reverseSite] at *
        omega
      have e := he l.val hlk l.isLt
      have fl : Fin.ofNat 60 l.val = l := Fin.ext (Nat.mod_eq_of_lt l.isLt)
      simpa only [f,g,fl,l,reverseTwice] using e
  · rintro ⟨i,hl,he⟩
    let k := reverseSite i
    have fk : Fin.ofNat 60 k.val = k := Fin.ext (Nat.mod_eq_of_lt k.isLt)
    refine ⟨k.val, k.isLt, ?_, ?_⟩
    · simpa only [f,g,fk,k,reverseTwice] using hl
    · intro j hj hn
      let l := reverseSite (⟨j,hn⟩ : Site)
      have hli : l.val < i.val := by
        have := i.isLt
        dsimp [k,l,reverseSite] at *
        omega
      have fj : Fin.ofNat 60 j = (⟨j,hn⟩ : Site) := Fin.ext (Nat.mod_eq_of_lt hn)
      simpa only [f,g,fj,l] using he l hli

theorem prioritySurjective (p : Site) : ∃ i, prioritySite i = p := by
  by_cases h : p.val < 24
  · let i : Site := ⟨p.val+36, by omega⟩
    refine ⟨i, Fin.ext ?_⟩
    have hi : ¬ i.val < 36 := by dsimp [i]; omega
    simp only [prioritySite, hi, ↓reduceDIte]
    dsimp [i]
    omega
  · let i : Site := ⟨p.val-24, by have := p.isLt; omega⟩
    refine ⟨i, Fin.ext ?_⟩
    have hi : i.val < 36 := by have := p.isLt; dsimp [i]; omega
    simp only [prioritySite, hi, ↓reduceDIte]
    dsimp [i]
    omega

theorem nativeRankInjective (s t : State) (hs : Bounded s) (ht : Bounded t)
    (h : nativeRank s = nativeRank t) : s = t := by
  funext p
  obtain ⟨i,hi⟩ := prioritySurjective p
  let k := reverseSite i
  have fk : Fin.ofNat 60 k.val = k := Fin.ext (Nat.mod_eq_of_lt k.isLt)
  have e := digitsInjective 60
    (fun j => s (prioritySite (reverseSite (Fin.ofNat 60 j))))
    (fun j => t (prioritySite (reverseSite (Fin.ofNat 60 j))))
    (fun j _ => hs _) (fun j _ => ht _) h k.val k.isLt
  simpa only [fk, k, reverseTwice, hi] using e

theorem nativeCanonical {s t : State} (hs : Bounded s) (h : Related s t) :
    PhysicalNormalizer.normal nativeRank s = PhysicalNormalizer.normal nativeRank t :=
  invariant hs h nativeRank nativeRankInjective

/-- The representative has the least body-first physical key in its orbit. -/
theorem nativeMinimal {s t : State} (hs : Bounded s) (h : Related s t) :
    ¬ NativeLess t (PhysicalNormalizer.normal nativeRank s) := by
  intro hl
  have lt := (rankLess (relatedBounded hs h) (normalBounded hs nativeRank)).mpr hl
  have le := minimal hs h nativeRank
  omega

end Fto.Lower.PhysicalLexRank

#print axioms Fto.Lower.PhysicalLexRank.rankLess
#print axioms Fto.Lower.PhysicalLexRank.nativeMinimal
