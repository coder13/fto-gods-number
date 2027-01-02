import PricedScheduleSupply
import WholeScheduleCriterion

/-! A priced, parameterized A-prefix / B / A / B / A-tail family.
    The first A word has at most four turns. The final A action has
    its own certificate and is charged separately. -/
namespace Fto.Construct23.CornerInterleaved
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.AlternatingKernel Fto.Construct23.VariableCheckerScores8
open Fto.Construct23.FullBPhysical

noncomputable section

abbrev Seed := {u : List Shift // u.length ≤ 4} × Shift × Shift × Shift

def raw (s : Seed) : List Move :=
  (s.1.val.map move) ++ [bmove s.2.1, move s.2.2.1, bmove s.2.2.2]

theorem raw_cost (s : Seed) : (raw s).length ≤ 7 := by
  simp only [raw, List.length_append, List.length_map, List.length_cons,
    List.length_nil]
  have := s.1.property
  omega

def denied (n : Nat) : Prop :=
  n ∈ Fto.Construct23.DoubleBScoreData.codes ++
      Fto.Construct23.DoubleBScoreData.priorCodes ∨
    ∃ w : List Move, w.length ≤ 4 ∧ code (run solved w) = n

/-- One owner for each score of a genuine physical head. -/
abbrev Index := {n : Nat // ∃ s : Seed, code (run solved (raw s)) = n ∧ ¬ denied n}

def head (i : Index) : List Move := raw (Classical.choose i.property)

theorem head_spec (i : Index) :
    code (run solved (head i)) = i.val ∧ ¬ denied i.val :=
  Classical.choose_spec i.property

theorem head_cost (i : Index) : (head i).length ≤ 7 :=
  raw_cost (Classical.choose i.property)

def image := point head

theorem image_injective : Function.Injective image := by
  apply AlternatingKernel.point_injective
  intro i j h
  apply Subtype.ext
  exact (head_spec i).1.symm.trans (h.trans (head_spec j).1)

theorem image_cost (i : Index) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (image (i,z)) ∧ within (image (i,z)) (7+d) := by
  have h := point_cost head i z d hz
  exact ⟨h.1,weaken h.2 (by have := head_cost i; omega)⟩

theorem bound (i : Index) (z : Shell.Index × Edge) :
    legal (image (i,z)) ∧ within (image (i,z)) 18 := by
  apply image_cost i z 11
  exact ⟨wordAt z.1 z.2,(wordAt_spec _ _).1,
    (wordAt_spec _ _).2.1,(wordAt_spec _ _).2.2⟩

/-- Score denial separates this family from all A-tail families whose
    physical heads are short or have one of the named archived scores. -/
theorem avoids {J : Type} (other : J → List Move)
    (ho : ∀ j, denied (code (run solved (other j))))
    (i : Index) (z : Shell.Index × Edge) (j : J) (y : Shell.Index × Edge) :
    image (i,z) ≠ point other (j,y) := by
  intro h
  have hh := congrArg code h
  change code (run (run solved (head i)) ((wordAt z.1 z.2).map move)) =
    code (run (run solved (other j)) ((wordAt y.1 y.2).map move)) at hh
  rw [code_word,code_word,(head_spec i).1] at hh
  exact (head_spec i).2 (hh ▸ ho j)

/-- A finite physical seed table can be linked without expanding its
    933,120 A-tail endpoints. Score separation is the table obligation. -/
def panel {n : Nat} (seed : Fin n → Seed) :=
  AlternatingKernel.point (fun i => raw (seed i))

theorem panel_injective {n : Nat} (seed : Fin n → Seed)
    (separate : Function.Injective (fun i => code (run solved (raw (seed i))))) :
    Function.Injective (panel seed) :=
  AlternatingKernel.point_injective _ separate

theorem panel_bound {n : Nat} (seed : Fin n → Seed)
    (i : Fin n) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (panel seed (i,z)) ∧ within (panel seed (i,z)) (7+d) := by
  have h := point_cost (fun i => raw (seed i)) i z d hz
  exact ⟨h.1,weaken h.2 (by have := raw_cost (seed i); omega)⟩

/- The raw head family has a finite ceiling even if every A tail key
   may vary independently by destination. -/
open Fto.Construct23.ShortRunGenerator

private def middles : List (List Move) :=
  (List.finRange 8).flatMap fun b =>
    (List.finRange 8).flatMap fun a =>
      (List.finRange 8).map fun c => [bmove b, move a, bmove c]

private def heads (k : Nat) : List (List Move) :=
  (sideWords false k).flatMap fun u => middles.map (u ++ ·)

private theorem flat_length {α β : Type} (xs : List α) (f : α → List β)
    (n : Nat) (h : ∀ x ∈ xs, (f x).length = n) :
    (xs.flatMap f).length = xs.length * n := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    have ha := h a (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons, ha, ht, Nat.succ_mul]
    omega

private theorem middles_length : middles.length = 512 := by
  unfold middles
  rw [flat_length _ _ 64]
  · rfl
  · intro b _
    rw [flat_length _ _ 8]
    · rfl
    · intro a _
      simp

private theorem side_length (n : Nat) :
    (sideWords false (n+1)).length = 1 + 8 * (sideWords false n).length := by
  change ((alphabet false).flatMap (fun m => (sideWords false n).map (m :: ·))).length + 1 = _
  rw [flat_length _ _ (sideWords false n).length]
  · change 8 * _ + 1 = _
    omega
  · intro m _
    simp

private theorem heads_length : (heads 4).length = 2396672 := by
  unfold heads
  rw [flat_length _ _ 512]
  · change (sideWords false 4).length * 512 = _
    rw [side_length 3,side_length 2,side_length 1,side_length 0]
    rfl
  · intro u _
    simp only [List.length_map, middles_length]

private theorem raw_mem (s : Seed) : raw s ∈ heads 4 := by
  have hu : s.1.val.map move ∈ sideWords false 4 := by
    apply (mem_sideWords false 4 _).2
    refine ⟨by simpa using s.1.property,?_⟩
    intro m hm
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp hm
    exact ⟨i,rfl⟩
  apply List.mem_flatMap.mpr
  refine ⟨_,hu,List.mem_map.mpr ⟨_,?_,rfl⟩⟩
  unfold middles
  apply List.mem_flatMap.mpr
  refine ⟨s.2.1,List.mem_finRange _,?_⟩
  apply List.mem_flatMap.mpr
  refine ⟨s.2.2.1,List.mem_finRange _,?_⟩
  exact List.mem_map.mpr ⟨s.2.2.2,List.mem_finRange _,rfl⟩

/-- Even varying the complete final A key by destination cannot make
    this particular head architecture cover a whole named slice. -/
theorem no_whole_slice (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Index) (z : Shell.Index × Edge),
        Fto.Fibre.sameBase (point head (i,z))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) := by
  intro hs
  let h := fun j : Fin (heads 4).length => (heads 4)[j.val]
  have supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (j : Fin (heads 4).length) (z : Shell.Index × Edge),
        Fto.Fibre.sameBase (point h (j,z))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e) := by
    intro q e
    obtain ⟨i,z,hi⟩ := hs q e
    obtain ⟨j,hj,he⟩ := List.getElem_of_mem (raw_mem (Classical.choose i.property))
    refine ⟨⟨j,hj⟩,z,?_⟩
    have hh : h ⟨j,hj⟩ = head i := he
    have hp : AlternatingKernel.point h (⟨j,hj⟩,z) = AlternatingKernel.point head (i,z) := by
      unfold AlternatingKernel.point start
      rw [hh]
    rw [hp]
    exact hi
  have hn := Fto.Construct23.WholeScheduleCriterion.variable_key_supply_bound
    _ h p t supply
  rw [heads_length] at hn
  omega

private theorem heads_five_length : (heads 5).length = 19173888 := by
  unfold heads
  rw [flat_length _ _ 512]
  · change (sideWords false 5).length * 512 = _
    rw [side_length 4,side_length 3,side_length 2,side_length 1,side_length 0]
    rfl
  · intro u _
    simp only [List.length_map, middles_length]

/-- A five-turn A prefix followed by B/A/B still has too few raw
    heads for whole-slice supply with one full A tail per body.
    The threshold is a necessary count, not a sufficient reach test. -/
theorem no_five_prefix (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ w ∈ heads 5, ∃ z : Shell.Index × Edge,
        Fto.Fibre.sameBase (AlternatingKernel.point (fun _ : Unit => w) ((),z))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) := by
  intro hs
  let h := fun j : Fin (heads 5).length => (heads 5)[j.val]
  have supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (j : Fin (heads 5).length) (z : Shell.Index × Edge),
        Fto.Fibre.sameBase (AlternatingKernel.point h (j,z))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e) := by
    intro q e
    obtain ⟨w,hw,z,hz⟩ := hs q e
    obtain ⟨j,hj,he⟩ := List.getElem_of_mem hw
    refine ⟨⟨j,hj⟩,z,?_⟩
    have hp : AlternatingKernel.point h (⟨j,hj⟩,z) =
        AlternatingKernel.point (fun _ : Unit => w) ((),z) := by
      unfold AlternatingKernel.point start
      rw [show h ⟨j,hj⟩ = w from he]
    rw [hp]
    exact hz
  have hn := Fto.Construct23.WholeScheduleCriterion.variable_key_supply_bound
    _ h p t supply
  rw [heads_five_length] at hn
  omega

#print axioms raw_cost
#print axioms image_injective
#print axioms bound
#print axioms panel_injective
#print axioms panel_bound
#print axioms avoids
#print axioms no_whole_slice
#print axioms no_five_prefix
end
end Fto.Construct23.CornerInterleaved
