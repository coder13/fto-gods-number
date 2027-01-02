import ShortRunGenerator
import AlternatingKernel
import DoubleBScoreData

/-! Parameterized short-run prefixes with a priced A tail. A conserved score
    selects one physical prefix per score. A caller may exclude scores already
    owned by another A-tail family. -/
namespace Fto.Construct23.PricedScheduleSupply
open Fto Fto.Algebra Fto.Construct23.ShortRunGenerator
open Fto.Construct23.AlternatingKernel Fto.Construct23.VariableCheckerScores8
open Fto.Construct23.FullBPhysical

private def pack (xs : List Nat) := xs.foldr (fun a b => a + 256*b) 0

private theorem pack_inj (xs ys : List Nat) (hx : ∀ a ∈ xs, a < 256)
    (hy : ∀ a ∈ ys, a < 256) (hl : xs.length = ys.length)
    (he : pack xs = pack ys) : xs = ys := by
  induction xs generalizing ys with
  | nil => cases ys with
    | nil => rfl
    | cons b ys => simp at hl
  | cons a xs ih =>
    cases ys with
    | nil => simp at hl
    | cons b ys =>
      have ha := hx a (by simp)
      have hb := hy b (by simp)
      change a + 256 * pack xs = b + 256 * pack ys at he
      have hab : a = b := by omega
      have ht : pack xs = pack ys := by omega
      have hl' : xs.length = ys.length := by simpa using hl
      have hr := ih ys (fun x h => hx x (by simp [h]))
        (fun x h => hy x (by simp [h])) hl' ht
      rw [hab,hr]

/-- On legal states the packed score has no base-256 carries. Thus its
    equality is exactly equality of the eight physical triple sums. -/
theorem code_parts {s t : State} (hs : legal s) (ht : legal t) :
    code s = code t ↔ ∀ i : Fin 8, part s i = part t i := by
  have bound (u : State) (hu : legal u) (i : Fin 8) : part u i < 256 := by
    have h := Fto.Symmetry.legal_labels hu
    unfold part
    have h0 := h (site i 0)
    have h1 := h (site i 1)
    have h2 := h (site i 2)
    omega
  constructor
  · intro h
    have hp (u : State) : pack ((List.finRange 8).map (part u)) = code u := by
      simp only [pack, List.foldr_map, code]
    have hb (u : State) (hu : legal u) :
        ∀ a ∈ (List.finRange 8).map (part u), a < 256 := by
      intro a ha
      obtain ⟨i,_,rfl⟩ := List.mem_map.mp ha
      exact bound u hu i
    have he := pack_inj _ _ (hb s hs) (hb t ht) (by simp)
      ((hp s).trans (h.trans (hp t).symm))
    exact fun i => (List.map_inj_left.mp he) i (List.mem_finRange i)
  · intro h
    have he : part s = part t := funext h
    unfold code
    rw [he]

theorem generated_length (bs : List Bool) (k : Nat) (w : List Move)
    (hw : w ∈ generate bs k) : w.length ≤ k := by
  induction bs generalizing k w with
  | nil =>
    have he : w = [] := by simpa [generate] using hw
    subst w
    simp
  | cons b bs ih =>
    obtain ⟨u,hu,huv⟩ := List.mem_flatMap.mp hw
    obtain ⟨v,hv,he⟩ := List.mem_map.mp huv
    subst w
    have ha := ((mem_sideWords b k u).1 hu).1
    have hb := ih (k-u.length) v hv
    rw [List.length_append]
    omega

def score (w : List Move) := code (run solved w)

def allowed (bs : List Bool) (k : Nat) (deny : List Nat) :=
  (generate bs k).filter (fun w => !(deny.contains (score w)))

def scores (bs : List Bool) (k : Nat) (deny : List Nat) : List Nat :=
  (allowed bs k deny).map score

abbrev Index (bs : List Bool) (k : Nat) (deny : List Nat) :=
  {n : Nat // n ∈ scores bs k deny}

def head (bs : List Bool) (k : Nat) (deny : List Nat)
    (i : Index bs k deny) : List Move :=
  ((allowed bs k deny).find? (fun w => score w == i.val)).getD []

theorem head_spec (bs : List Bool) (k : Nat) (deny : List Nat)
    (i : Index bs k deny) : head bs k deny i ∈ allowed bs k deny ∧
      score (head bs k deny i) = i.val := by
  unfold head
  cases he : (allowed bs k deny).find? (fun w => score w == i.val) with
  | none =>
    obtain ⟨w,hw,heq⟩ := List.mem_map.mp i.property
    have hn := (List.find?_eq_none.mp he) w hw
    simp [heq] at hn
  | some w =>
    have hw := List.mem_of_find?_eq_some he
    have hv := List.find?_some he
    exact ⟨hw,by simpa using hv⟩

theorem head_cost (bs : List Bool) (k : Nat) (deny : List Nat)
    (i : Index bs k deny) : (head bs k deny i).length ≤ k :=
  generated_length bs k _ (List.mem_filter.mp (head_spec bs k deny i).1).1

theorem score_not_denied (bs : List Bool) (k : Nat) (deny : List Nat)
    (i : Index bs k deny) : i.val ∉ deny := by
  have h := (List.mem_filter.mp (head_spec bs k deny i).1).2
  have hn : !(deny.contains (score (head bs k deny i))) = true := h
  rw [(head_spec bs k deny i).2] at hn
  simpa using hn

noncomputable def image (bs : List Bool) (k : Nat) (deny : List Nat) :=
  point (head bs k deny)

theorem image_injective (bs : List Bool) (k : Nat) (deny : List Nat) :
    Function.Injective (image bs k deny) := by
  apply AlternatingKernel.point_injective
  intro i j h
  apply Subtype.ext
  exact (head_spec bs k deny i).2.symm.trans (h.trans (head_spec bs k deny j).2)

/-- Each selected prefix is independently priced. Tail keys may be cheaper
    than the full eleven-turn A orbit. -/
theorem image_cost (bs : List Bool) (k : Nat) (deny : List Nat)
    (i : Index bs k deny) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (image bs k deny (i,z)) ∧ within (image bs k deny (i,z)) (k+d) := by
  have h := point_cost (head bs k deny) i z d hz
  exact ⟨h.1,weaken h.2 (by have := head_cost bs k deny i; omega)⟩

/-- Separation from an existing A-tail family follows from score exclusion.
    This does not establish separation from families with other tails. -/
theorem image_avoids {I : Type} (bs : List Bool) (k : Nat) (deny : List Nat)
    (other : I → List Move) (ho : ∀ j, score (other j) ∈ deny)
    (i : Index bs k deny) (z : Shell.Index × Edge) (j : I)
    (y : Shell.Index × Edge) : image bs k deny (i,z) ≠ point other (j,y) := by
  intro he
  have hh := congrArg code he
  change code (run (start (head bs k deny) i) ((wordAt z.1 z.2).map move)) =
    code (run (start other j) ((wordAt y.1 y.2).map move)) at hh
  simp only [code_word] at hh
  have hs : score (head bs k deny i) = score (other j) := hh
  have hi := score_not_denied bs k deny i
  rw [← (head_spec bs k deny i).2,hs] at hi
  exact hi (ho j)

/-- A baseline of up to three alternating runs, with either starting board.
    Deny its scores before selecting four-run prefixes. -/
def baselineScores (k : Nat) : List Nat :=
  ((generate [false,true,false] k ++ generate [true,false,true] k).map score)

def archiveDeny (k : Nat) : List Nat := baselineScores k ++
  Fto.Construct23.DoubleBScoreData.codes ++ Fto.Construct23.DoubleBScoreData.priorCodes

theorem avoids_archive_code (k : Nat)
    (i : Index [false,true,false,true] k (archiveDeny k)) (z y : Shell.Index × Edge)
    (w : List Move) (hw : score w ∈ archiveDeny k) :
    image [false,true,false,true] k (archiveDeny k) (i,z) ≠
      point (fun _ : Unit => w) ((),y) :=
  image_avoids _ _ _ (fun _ : Unit => w) (fun _ => hw) i z () y

theorem avoids_baseline (k : Nat) (i : Index [false,true,false,true] k (baselineScores k))
    (z y : Shell.Index × Edge) (w : List Move)
    (hw : w ∈ generate [false,true,false] k ∨ w ∈ generate [true,false,true] k) :
    image [false,true,false,true] k (baselineScores k) (i,z) ≠
      point (fun _ : Unit => w) ((),y) := by
  apply image_avoids _ _ _ (fun _ : Unit => w) ?_ i z () y
  intro _
  apply List.mem_map.mpr
  refine ⟨w,?_,rfl⟩
  exact List.mem_append.mpr hw

theorem four_run_bound (k : Nat) (i : Index [false,true,false,true] k (baselineScores k))
    (z : Shell.Index × Edge) :
    legal (image [false,true,false,true] k (baselineScores k) (i,z)) ∧
      within (image [false,true,false,true] k (baselineScores k) (i,z)) (k+11) := by
  apply image_cost _ _ _ _ _ 11
  exact ⟨wordAt z.1 z.2,(wordAt_spec _ _).1,
    (wordAt_spec _ _).2.1,(wordAt_spec _ _).2.2⟩

theorem archive_bound (k : Nat) (i : Index [false,true,false,true] k (archiveDeny k))
    (z : Shell.Index × Edge) :
    legal (image [false,true,false,true] k (archiveDeny k) (i,z)) ∧
      within (image [false,true,false,true] k (archiveDeny k) (i,z)) (k+11) := by
  apply image_cost _ _ _ _ _ 11
  exact ⟨wordAt z.1 z.2,(wordAt_spec _ _).1,
    (wordAt_spec _ _).2.1,(wordAt_spec _ _).2.2⟩

#print axioms image_injective
#print axioms image_cost
#print axioms image_avoids
#print axioms avoids_baseline
#print axioms avoids_archive_code
#print axioms four_run_bound
#print axioms archive_bound
end Fto.Construct23.PricedScheduleSupply
