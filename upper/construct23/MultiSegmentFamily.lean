import CornerInterleaved

/-! Physical A-prefix / B / B / A / B / A-tail certificates.
    Every move is charged. The prefix may vary by score. -/
namespace Fto.Construct23.MultiSegmentFamily
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.AlternatingKernel Fto.Construct23.VariableCheckerScores8
open Fto.Construct23.FullBPhysical Fto.Construct23.ShortRunGenerator

noncomputable section

abbrev Seed (k : Nat) := {u : List Shift // u.length ≤ k} × Shift × Shift × Shift × Shift

def raw {k : Nat} (s : Seed k) : List Move :=
  s.1.val.map move ++ [bmove s.2.1, bmove s.2.2.1, move s.2.2.2.1, bmove s.2.2.2.2]

theorem raw_cost {k : Nat} (s : Seed k) : (raw s).length ≤ k+4 := by
  simp only [raw, List.length_append, List.length_map, List.length_cons, List.length_nil]
  have := s.1.property
  omega

/-- Excludes all four-turn heads, the named archive, and the entire
    A≤4/B/A/B family, not just the sampled representatives. -/
def denied (n : Nat) : Prop :=
  Fto.Construct23.CornerInterleaved.denied n ∨
    ∃ s : Fto.Construct23.CornerInterleaved.Seed,
      code (run solved (Fto.Construct23.CornerInterleaved.raw s)) = n

abbrev Index (k : Nat) := {n : Nat // ∃ s : Seed k, code (run solved (raw s)) = n ∧ ¬ denied n}

def head {k : Nat} (i : Index k) : List Move := raw (Classical.choose i.property)

theorem head_spec {k : Nat} (i : Index k) :
    code (run solved (head i)) = i.val ∧ ¬ denied i.val :=
  Classical.choose_spec i.property

theorem head_cost {k : Nat} (i : Index k) : (head i).length ≤ k+4 :=
  raw_cost (Classical.choose i.property)

def image {k : Nat} := AlternatingKernel.point (@head k)

theorem image_injective (k : Nat) : Function.Injective (@image k) := by
  apply AlternatingKernel.point_injective
  intro i j h
  apply Subtype.ext
  exact (head_spec i).1.symm.trans (h.trans (head_spec j).1)

theorem image_cost {k : Nat} (i : Index k) (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (image (i,z)) ∧ within (image (i,z)) (k+4+d) := by
  have h := point_cost (@head k) i z d hz
  exact ⟨h.1,weaken h.2 (by have := head_cost i; omega)⟩

theorem bound (i : Index 8) (z : Shell.Index × Edge) :
    legal (image (i,z)) ∧ within (image (i,z)) 23 := by
  exact image_cost i z 11 ⟨wordAt z.1 z.2,(wordAt_spec _ _).1,
    (wordAt_spec _ _).2.1,(wordAt_spec _ _).2.2⟩

theorem avoids_prior {k : Nat} (i : Index k) (z : Shell.Index × Edge)
    (j : Fto.Construct23.CornerInterleaved.Index) (y : Shell.Index × Edge) :
    image (i,z) ≠ Fto.Construct23.CornerInterleaved.image (j,y) := by
  intro h
  have hh := congrArg code h
  change code (run (run solved (head i)) ((wordAt z.1 z.2).map move)) =
    code (run (run solved (Fto.Construct23.CornerInterleaved.head j))
      ((wordAt y.1 y.2).map move)) at hh
  rw [code_word,code_word,(head_spec i).1,
    (Fto.Construct23.CornerInterleaved.head_spec j).1] at hh
  apply (head_spec i).2
  right
  exact ⟨Classical.choose j.property, (Classical.choose_spec j.property).1.trans hh.symm⟩

/-- A finite table of physical seeds can be linked by checking score
    separation. No expansion of the final A orbit is required. -/
def panel {n k : Nat} (seed : Fin n → Seed k) :=
  AlternatingKernel.point (fun i => raw (seed i))

theorem panel_injective {n k : Nat} (seed : Fin n → Seed k)
    (sep : Function.Injective (fun i => code (run solved (raw (seed i))))) :
    Function.Injective (panel seed) :=
  AlternatingKernel.point_injective _ sep

theorem panel_cost {n k : Nat} (seed : Fin n → Seed k) (i : Fin n)
    (z : Shell.Index × Edge) (d : Nat) (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (panel seed (i,z)) ∧ within (panel seed (i,z)) (k+4+d) := by
  have h := point_cost (fun i => raw (seed i)) i z d hz
  exact ⟨h.1,weaken h.2 (by have := raw_cost (seed i); omega)⟩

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

private def middles : List (List Move) :=
  (List.finRange 8).flatMap fun b =>
  (List.finRange 8).flatMap fun c =>
  (List.finRange 8).flatMap fun a =>
    (List.finRange 8).map fun d => [bmove b,bmove c,move a,bmove d]

private theorem middles_length : middles.length = 4096 := by
  unfold middles
  rw [flat_length _ _ 512]
  · rfl
  · intro b _
    rw [flat_length _ _ 64]
    · rfl
    · intro c _
      rw [flat_length _ _ 8]
      · rfl
      · intro a _
        simp

private def heads (k : Nat) : List (List Move) :=
  (sideWords false k).flatMap fun u => middles.map (u ++ ·)

private theorem side_length (n : Nat) :
    (sideWords false (n+1)).length = 1 + 8 * (sideWords false n).length := by
  change ((alphabet false).flatMap (fun m => (sideWords false n).map (m :: ·))).length + 1 = _
  rw [flat_length _ _ (sideWords false n).length]
  · change 8 * _ + 1 = _
    omega
  · intro m _
    simp

private theorem heads_four_length : (heads 4).length = 19173376 := by
  unfold heads
  rw [flat_length _ _ 4096]
  · change (sideWords false 4).length * 4096 = _
    rw [side_length 3,side_length 2,side_length 1,side_length 0]
    rfl
  · intro u _
    simp only [List.length_map, middles_length]

/-- The four-turn prefix is still insufficient for full-slice supply,
    even with arbitrary B/B/A/B middles and per-body A keys. -/
theorem no_four_prefix (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ w ∈ heads 4, ∃ z : Shell.Index × Edge,
        Fto.Fibre.sameBase (AlternatingKernel.point (fun _ : Unit => w) ((),z))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) := by
  intro hs
  let h := fun j : Fin (heads 4).length => (heads 4)[j.val]
  have supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (j : Fin (heads 4).length) (z : Shell.Index × Edge),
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
  have hn := Fto.Construct23.WholeScheduleCriterion.variable_key_supply_bound _ h p t supply
  rw [heads_four_length] at hn
  omega

#print axioms raw_cost
#print axioms image_injective
#print axioms image_cost
#print axioms bound
#print axioms avoids_prior
#print axioms panel_injective
#print axioms panel_cost
#print axioms no_four_prefix
end
end Fto.Construct23.MultiSegmentFamily
