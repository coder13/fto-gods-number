import UniversalMultiRun
import B03SegmentSupply

/-! Recognize the target-owned priced schedules with a fixed number of
    alternating board slots. Empty slots allow padding without move cost. -/
namespace Fto.Construct23.SegmentRecognizer
open Fto Fto.Construct23.B03SegmentSupply Fto.Construct23.MultiRunRecognition
open Fto.Construct23.ShortRunGenerator Fto.Construct23.MultiRunMeet
open Fto.Construct23.UniversalMultiRun
open Fto.Construct23.NamedSlicePortfolio Fto.Fibre Fto.Lower.LegalCoordinates
open Fto.Construct23.Guard221Symmetry
open Fto.Construct23.B03Classification Fto.Construct23.B03Predecessors
open Fto.Construct23.B03Puncture

def alternating : Nat → Bool → List Bool
  | 0, _ => []
  | n+1, b => b :: alternating n (!b)

private theorem board_side (b : Bool) (m : Move) (h : board m = b) :
    onSide b m := by
  apply (mem_alphabet b m).1
  have hh : ∀ b : Bool, ∀ m : Move, board m = b → m ∈ alphabet b := by
    decide +kernel
  exact hh b m h

private theorem words_empty_local (bs : List Bool) (s : State) : words bs s s 0 := by
  induction bs with
  | nil => rfl
  | cons b bs ih => exact ⟨[],0,0,by simp,by decide,by decide,ih⟩

private theorem next_label (b : Bool) (xs : List Segment)
    (h : xs.head?.map Prod.fst ≠ some b) :
    xs.head?.map Prod.fst = some (!b) ∨ xs = [] := by
  cases xs with
  | nil => exact Or.inr rfl
  | cons x xs =>
    left
    change some x.1 = some (!b)
    change some x.1 ≠ some b at h
    cases hb : b <;> cases hx : x.1 <;> simp_all

private theorem words_schedule (n : Nat) (b : Bool) (p : List Segment)
    (hp : proper p) (hn : p.length ≤ n)
    (hb : p.head?.map Prod.fst = some b ∨ p = []) (s : State) :
    words (alternating n b) s (run s (flatten p)) (flatten p).length := by
  induction n generalizing b p s with
  | zero =>
    have : p = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst p
    rfl
  | succ n ih =>
    cases p with
    | nil => exact (words_empty_local _ s)
    | cons x xs =>
      have hx : x.1 = b := by
        rcases hb with hb | hb
        · exact Option.some.inj hb
        · contradiction
      obtain ⟨_, hside, hnext, htail⟩ := hp
      have hnext' : xs.head?.map Prod.fst = some (!b) ∨ xs = [] :=
        next_label b xs (by simpa only [hx] using hnext)
      have h := ih (!b) xs htail (by simp only [List.length_cons] at hn; omega)
        hnext' (run s x.2)
      have he : flatten (x :: xs) = x.2 ++ flatten xs := rfl
      rw [he, run_append, List.length_append]
      exact ⟨x.2, x.2.length, (flatten xs).length,
        (fun m hm => board_side b m ((hside m hm).trans hx)),
        Nat.le_refl _, Nat.le_refl _, h⟩

/-- A certified schedule can be recognized in its actual target frame
    using at most n alternating board slots and the actual total charge. -/
theorem keys_schedule {s : State} (hs : legal s) (p : List Segment)
    (hp : proper p) (n k : Nat) (hn : p.length ≤ n)
    (hk : (flatten p).length ≤ k) (b : Bool)
    (hb : p.head?.map Prod.fst = some b ∨ p = []) :
    keys (alternating n b) s (run s (flatten p)) k :=
  keys_mono _ ((keys_iff _ hs _).2 (words_schedule n b p hp hn hb s)) hk

/-- A target-owned recognizer for the concrete 80 records. Each target
    has a ≤21 route through at most 13 alternating board slots. -/
theorem supplied_keys (j : Fin 80) :
    ∃ b : Bool, ∃ r : Fin 12,
      keys (alternating 13 b) (B03SupplyOutside.chosenTarget j) (Orbit.frame r) 21 := by
  obtain ⟨p,hp,_,hn,hk,hg⟩ := B03SegmentSupply.target_schedule j
  let s := B03SupplyOutside.chosenTarget j
  have hs : legal s := (B03SupplyOutside.chosen_supply j).1
  obtain ⟨r,hr⟩ := hg
  have hb : ∃ b : Bool, p.head?.map Prod.fst = some b ∨ p = [] := by
    cases p with
    | nil => exact ⟨false, Or.inr rfl⟩
    | cons x xs => exact ⟨x.1, Or.inl rfl⟩
  obtain ⟨b,hb⟩ := hb
  refine ⟨b,r,?_⟩
  have h := keys_schedule hs p hp 13 21 hn (by omega) b hb
  rw [hr] at h
  exact h

/-- An arbitrary target-owned choice of starting side and frame is
    permitted. The key certificate pays a shared budget across all slots. -/
theorem keys_bound {s : State} (hs : legal s) (n k : Nat)
    (h : ∃ b : Bool, ∃ r : Fin 12, keys (alternating n b) s (Orbit.frame r) k) :
    within s k := by
  obtain ⟨b,r,h⟩ := h
  obtain ⟨w,hw,he⟩ := words_path _ ((keys_iff _ hs k).1 h)
  exact ⟨w,hw,r,he⟩

/-- A sufficient named-slice gate with independently priced routes at
    each canonical target. No coverage of these keys is assumed. -/
theorem slice_supply (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (n k : Nat)
    (supply : ∀ (q : Fin 369600) (e : Fin 239500800) (i : Fin 11520),
      ∃ b : Bool, ∃ r : Fin 12,
        keys (alternating n b)
          (join (bodyAt (fiber p t q) e) (corner i)) (Orbit.frame r) k) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  intro s hs hp
  obtain ⟨q,e,i,he⟩ := canonical_cover p t ht s hs hp
  have hl := (canonical_join p t ht q e i).1
  have h := keys_bound hl n k (supply q e i)
  rwa [he] at h

/-- The B03 patch permits a smaller supply obligation. Only the
    canonical joins outside its physical orbit need 21-turn keys.
    The global access premise is still independent. -/
theorem upper_from_keys
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (rep : Fin 24 → Position)
    (hr : ∀ j, sliceMatch (nativeSlices j) (rep j).val)
    (supply : ∀ (j : Fin 24) (q : Fin 369600) (e : Fin 239500800)
      (i : Fin 11520),
      ¬ orbit03 (join (bodyAt (fiber (nativeSlices j) (rep j) q) e) (corner i)) →
        ∃ b : Bool, ∃ r : Fin 12, keys (alternating 13 b)
          (join (bodyAt (fiber (nativeSlices j) (rep j) q) e) (corner i))
          (Orbit.frame r) 21) : upper 23 := by
  apply upper_B03_checked access
  intro s hs hp ho
  obtain ⟨j,hj⟩ := hp
  obtain ⟨q,e,i,he⟩ := canonical_cover (nativeSlices j) (rep j) (hr j) s hs hj
  have hl := (canonical_join (nativeSlices j) (rep j) (hr j) q e i).1
  have hn : ¬ orbit03 (join (bodyAt (fiber (nativeSlices j) (rep j) q) e) (corner i)) := by
    rwa [he]
  have h := keys_bound hl 13 21 (supply j q e i hn)
  rwa [he] at h

#print axioms upper_from_keys
#print axioms keys_schedule
#print axioms supplied_keys
end Fto.Construct23.SegmentRecognizer
