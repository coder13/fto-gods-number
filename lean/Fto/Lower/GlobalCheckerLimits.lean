import Fto.Model

/-! Partial formalization of the checkerboard resource bounds. The
normalization and histogram inputs require separate validation. -/
namespace Fto.Lower.GlobalCheckerLimits

/-- On the aligned edge labels a shared trit acting nontrivially on
a face determines its whole triple. If it fixes the unique invariant
face pointwise, that triple is all its fixed points. In either case
the two partitions must share a triple. The two action laws and the
existence of the invariant face are external hypotheses. -/
theorem sharedTriple {S : Type} (σ : S → S) (first last : S → S → Prop)
    (trit : ∀ i, (σ i ≠ i → ∀ j, first i j ↔ j = i ∨ j = σ i ∨ j = σ (σ i)) ∧
      (σ i = i → ∀ j, first i j → σ j = j))
    (fixedTriple : ∀ i, (∀ j, first i j → σ j = j) →
      (∀ j, last i j ↔ σ j = j) → ∀ j, first i j ↔ last i j)
    (invariantFace : ∃ i,
       (σ i ≠ i ∧ ∀ j, last i j ↔ j = i ∨ j = σ i ∨ j = σ (σ i)) ∨
       (σ i = i ∧ ∀ j, last i j ↔ σ j = j)) :
    ∃ i, ∀ j, first i j ↔ last i j := by
  obtain ⟨i,h⟩ := invariantFace
  refine ⟨i,?_⟩
  rcases h with ⟨m,f⟩ | ⟨m,f⟩
  · exact fun j => ((trit i).1 m j).trans (f j).symm
  · exact fixedTriple i ((trit i).2 m) f

/-- If a tied partition stays tied, it contains the turned face.
Two transverse partitions cannot both contain it. -/
theorem anyTurn {P M : Type} (tied : P → Prop) (hasFace : P → M → Prop)
    (act : P → M → P) (p q : P) (m : M)
    (transverse : ∀ t, hasFace p t → ¬ hasFace q t)
    (persists : ∀ x t, tied x → tied (act x t) → hasFace x t)
    (hp : tied p) (hq : tied q) : ¬ (tied (act p m) ∧ tied (act q m)) :=
  fun h => transverse m (persists p m hp h.1) (persists q m hq h.2)

/-- Failure of every common setup distributes over both bad projections.
In particular an escape found on either side suffices. -/
theorem jointFailure {X Y : Type} (p q : X) (badA badB : X → Prop)
    (stepP : X → Y → X) :
    (∀ m, badB (stepP p m) ∧ badA (stepP q m)) ↔
    (∀ m, badB (stepP p m)) ∧ (∀ m, badA (stepP q m)) :=
  ⟨fun h => ⟨fun m => (h m).1, fun m => (h m).2⟩,fun h m => ⟨h.1 m,h.2 m⟩⟩

/-- A short setup on the edge row is useful only with a solution
through the residual budget on the resulting full physical position. -/
theorem transfer (s : State) (path : List Move) (small : path.length ≤ 2)
    (solve : within (run s path) (23 - path.length)) : within s 23 :=
  prepend solve (by omega)

/-- One unit of price for each selected occurrence, plus all excess,
including that of occurrences which will not be selected. -/
def excess (pool : List Nat) (t : Nat) : Nat := (pool.map (· - t)).sum

theorem capacity (pool : List Nat) (use : Nat → Bool) (t : Nat) :
    ((pool.zipIdx.filter (fun x => use x.2)).map Prod.fst).sum ≤
      t * (pool.zipIdx.filter (fun x => use x.2)).length + excess pool t := by
  suffices h : ∀ (xs : List Nat) (n : Nat),
      (((xs.zipIdx n).filter (fun x => use x.2)).map Prod.fst).sum ≤
        t * ((xs.zipIdx n).filter (fun x => use x.2)).length + excess xs t from h pool 0
  intro xs
  induction xs with
  | nil => intro n; simp [excess]
  | cons w xs ih =>
    intro n
    have bound := ih (n+1)
    simp only [List.zipIdx_cons, List.filter_cons, excess, List.map_cons,
      List.sum_cons] at *
    split
    · simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.mul_add,Nat.mul_one]
      omega
    · omega

def population : Nat := 31408133379194880000000

def selected (pool : List Nat) (use : Nat → Bool) :=
  (pool.zipIdx.filter (fun x => use x.2)).map Prod.fst

theorem upperPrice (pool : List Nat) (use : Nat → Bool) (t : Nat) :
    (selected pool use).sum ≤ t*(selected pool use).length + excess pool t := by
  simpa only [selected, List.length_map] using capacity pool use t

theorem oppositeSingle (pool : List Nat) (use : Nat → Bool)
    (slots : (selected pool use).length ≤ 2*3584*369600^2)
    (supply : excess pool 2287404 ≤ 2097827752553304663936) :
    (selected pool use).sum ≤ 4337604842093892183936 := by
  have := upperPrice pool use 2287404
  omega

theorem allSingle (pool : List Nat) (use : Nat → Bool)
    (slots : (selected pool use).length ≤ 4*3584*369600^2)
    (supply : excess pool 2287404 ≤ 4195655518616401972992) :
    (selected pool use).sum ≤ 8675209697697577012992 := by
  have := upperPrice pool use 2287404
  omega

theorem oppositeNeeded (pool : List Nat) (use : Nat → Bool)
    (cover : population ≤ (selected pool use).sum)
    (supply : excess pool 765596 ≤ 7758080660950503065472) :
    30891034851598464 ≤ (selected pool use).length := by
  have := upperPrice pool use 765596
  unfold population at cover
  omega

theorem allNeeded (pool : List Nat) (use : Nat → Bool)
    (cover : population ≤ (selected pool use).sum)
    (supply : excess pool 930847 ≤ 10882268123764171064064) :
    22050740084493702 ≤ (selected pool use).length := by
  have := upperPrice pool use 930847
  unfold population at cover
  omega

/-- All left corners at once. Compute excess for every middle length
directly from the subgroup histogram and the two boundary counts. -/
def hist := [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]

def weight (d : Nat) : Nat :=
  (hist.zipIdx.map (fun a => a.1 * (hist.take (24 - d - a.2)).sum)).sum

def counts (same : Bool) : List Nat :=
  let tail := (List.range 20).foldl
    (fun l _ => (12*(l[0]! + l[1]!)) :: l) ([576,48] : List Nat)
  1 :: (if same then 8 else 0) :: tail.reverse

def middleExcess (same : Bool) (t : Nat) : Nat :=
  ((counts same).zipIdx.map (fun a => a.1*(weight a.2 - t))).sum

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
theorem convolution :
    2*middleExcess false 2646539055 = 11817543142479083669634 ∧
    2*middleExcess false 2646539055 + 2*middleExcess true 2646539055 =
      23635086298847229664788 := by decide +kernel

theorem allMiddles (pool : List Nat) (use : Nat → Bool)
    (cover : population ≤ (selected pool use).sum)
    (supply : excess pool 2646539055 ≤
        2*middleExcess false 2646539055 + 2*middleExcess true 2646539055) :
    2937061165095 ≤ (selected pool use).length := by
  have := upperPrice pool use 2646539055
  rw [convolution.2] at supply
  unfold population at cover
  omega

theorem oppositeMiddles (pool : List Nat) (use : Nat → Bool)
    (cover : population ≤ (selected pool use).sum)
    (supply : excess pool 2646539055 ≤ 2*middleExcess false 2646539055) :
    7402343146875 ≤ (selected pool use).length := by
  have := upperPrice pool use 2646539055
  rw [convolution.1] at supply
  unfold population at cover
  omega

theorem accounts :
    56453829900287740 + 345631309632482 + 2846114834 + 546417788800 =
      56800010473823856 ∧
    11625 + 99 + 158 + 2 = 11884 ∧
    (238041108 + 1457376 + 12 + 2304) / 12 * 369600^2 * 11520 = population := by
  decide +kernel

#print axioms sharedTriple
#print axioms anyTurn
#print axioms jointFailure
#print axioms transfer
#print axioms capacity
#print axioms oppositeSingle
#print axioms allSingle
#print axioms oppositeNeeded
#print axioms allNeeded
#print axioms convolution
#print axioms oppositeMiddles
#print axioms allMiddles
#print axioms accounts
end Fto.Lower.GlobalCheckerLimits
