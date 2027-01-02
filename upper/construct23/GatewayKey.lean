import MiniBalance
import BalancedTransport
import ArrivalUnion

/-! Physical linkage for routes on the twelve-site equality partition.
    The key forgets colour names and retains all pairwise equalities. -/
namespace Fto.Construct23.GatewayKey
open Fto Fto.Construct23.MiniCover
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def key (x : State) (i j : Site) : Bool :=
  if i ∈ sites ∧ j ∈ sites then x i == x j else false

private theorem closed : ∀ (m : Move) (i : Site), i ∈ sites → src m i ∈ sites := by
  decide +kernel

theorem key_step (x y : State) (h : key x = key y) (m : Move) :
    key (step x m) = key (step y m) := by
  funext i j
  by_cases hi : i ∈ sites ∧ j ∈ sites
  · have eq := congrFun (congrFun h (src m i)) (src m j)
    have hs : src m i ∈ sites ∧ src m j ∈ sites := ⟨closed m i hi.1,closed m j hi.2⟩
    simpa [key, hi, hs, step] using eq
  · simp [key, hi]

theorem key_run (x y : State) (h : key x = key y) (w : List Move) :
    key (run x w) = key (run y w) := by
  induction w generalizing x y with
  | nil => exact h
  | cons m w ih => exact ih _ _ (key_step x y h m)

theorem key_run_iff (x y : State) (w : List Move) :
    key (run x w) = key (run y w) ↔ key x = key y := by
  constructor
  · intro h
    have q := key_run _ _ h (Fto.Construct23.ArrivalUnion.back w)
    simpa only [Fto.Construct23.ArrivalUnion.undo] using q
  · intro h
    exact key_run _ _ h w

/-- One checked representative per route establishes the exact fibre
    equivalence for every physical source, including repeated colours. -/
theorem route_keys (x representative destination : State) (w : List Move)
    (endpoint : key (run representative w) = key destination) :
    key x = key representative ↔ key (run x w) = key destination := by
  rw [← endpoint, key_run_iff]

/-- A relabelling and a permutation preserving the chosen sites carry
    equality partitions bijectively. The reverse site condition is essential
    when a symmetry can exchange the two checkerboards. -/
def transform (p : Site → Site) (c : Nat → Nat) (x : State) : State :=
  fun i => c (x (p i))

theorem transform_key_iff (p : Site → Site) (c : Nat → Nat)
    (cinj : Function.Injective c)
    (maps : ∀ i ∈ sites, p i ∈ sites)
    (onto : ∀ i ∈ sites, ∃ j ∈ sites, p j = i) (x y : State) :
    key (transform p c x) = key (transform p c y) ↔ key x = key y := by
  constructor
  · intro h
    funext i j
    by_cases hij : i ∈ sites ∧ j ∈ sites
    · obtain ⟨a,ha,hpa⟩ := onto i hij.1
      obtain ⟨b,hb,hpb⟩ := onto j hij.2
      have he := congrFun (congrFun h a) b
      have ee : (c (x i) == c (x j)) = (c (y i) == c (y j)) := by
        simpa [key, transform, ha, hb, hpa, hpb] using he
      simp only [key, hij]
      cases hx : x i == x j <;> cases hy : y i == y j
      · rfl
      · have ey : y i = y j := beq_iff_eq.mp hy
        have ex : c (x i) = c (x j) := by
          rw [ey] at ee
          simpa using ee
        have : x i = x j := cinj ex
        simp [this] at hx
      · have ex : x i = x j := beq_iff_eq.mp hx
        have ey : c (y i) = c (y j) := by
          rw [ex] at ee
          simpa using ee.symm
        have : y i = y j := cinj ey
        simp [this] at hy
      · rfl
    · simp [key, hij]
  · intro h
    funext i j
    by_cases hij : i ∈ sites ∧ j ∈ sites
    · have hp : p i ∈ sites ∧ p j ∈ sites := ⟨maps i hij.1, maps j hij.2⟩
      have he := congrFun (congrFun h (p i)) (p j)
      have eq : (x (p i) == x (p j)) = (y (p i) == y (p j)) := by
        simpa [key, hp] using he
      have ee : (x (p i) = x (p j)) ↔ (y (p i) = y (p j)) := by
        simpa only [beq_iff_eq] using (show (x (p i) == x (p j)) = true ↔
          (y (p i) == y (p j)) = true from by rw [eq])
      simp only [key, hij, transform]
      apply Bool.eq_iff_iff.mpr
      simpa [hij, beq_iff_eq] using
        (show c (x (p i)) = c (x (p j)) ↔ c (y (p i)) = c (y (p j)) from
          ⟨fun q => congrArg c (ee.mp (cinj q)), fun q => congrArg c (ee.mpr (cinj q))⟩)
    · simp [key, hij]

/-- Native colour tables need only be permutations on the legal palette. -/
def extendColor (c : Nat → Nat) (v : Nat) := if v < 60 then c v else v

theorem extendColor_injective (c : Nat → Nat)
    (bound : ∀ a, a < 60 → c a < 60)
    (inj : ∀ a b, a < 60 → b < 60 → c a = c b → a = b) :
    Function.Injective (extendColor c) := by
  intro a b h
  unfold extendColor at h
  by_cases ha : a < 60 <;> by_cases hb : b < 60
  · exact inj a b ha hb (by simpa [ha, hb] using h)
  · have := bound a ha
    simp only [ha, hb, ↓reduceIte] at h
    omega
  · have := bound b hb
    simp only [ha, hb, ↓reduceIte] at h
    omega
  · simpa only [ha, hb, ↓reduceIte] using h

theorem palette_key_iff (p : Site → Site) (c : Nat → Nat)
    (bound : ∀ a, a < 60 → c a < 60)
    (inj : ∀ a b, a < 60 → b < 60 → c a = c b → a = b)
    (maps : ∀ i ∈ sites, p i ∈ sites)
    (onto : ∀ i ∈ sites, ∃ j ∈ sites, p j = i)
    (x y : State) (hx : ∀ i, x i < 60) (hy : ∀ i, y i < 60) :
    key (transform p c x) = key (transform p c y) ↔ key x = key y := by
  have ex (z : State) (hz : ∀ i, z i < 60) :
      transform p (extendColor c) z = transform p c z := by
    funext i
    simp only [transform, extendColor, hz, ↓reduceIte]
  have h := transform_key_iff p (extendColor c) (extendColor_injective c bound inj)
    maps onto x y
  rwa [ex x hx, ex y hy] at h

/-- Specialize palette transport to the project's physical symmetry action.
    Site and palette conditions remain explicit for each selected symmetry. -/
theorem symmetry_key (a : Fto.Symmetry.Index)
    (bound : ∀ v, v < 60 → Fto.Symmetry.col a v < 60)
    (inj : ∀ u v, u < 60 → v < 60 → Fto.Symmetry.col a u = Fto.Symmetry.col a v → u = v)
    (maps : ∀ i ∈ sites, Fto.Symmetry.pos a i ∈ sites)
    (onto : ∀ i ∈ sites, ∃ j ∈ sites, Fto.Symmetry.pos a j = i)
    (x y : State) (hx : ∀ i, x i < 60) (hy : ∀ i, y i < 60) :
    key (Fto.Symmetry.act a x) = key (Fto.Symmetry.act a y) ↔ key x = key y := by
  exact palette_key_iff (Fto.Symmetry.pos a) (Fto.Symmetry.col a)
    bound inj maps onto x y hx hy

/-- A finite, computable representation of the physical equality key.
    Native encodings may use a different representation of this partition. -/
def matrix (x : State) : List (List Bool) :=
  sites.map fun i => sites.map fun j => x i == x j

theorem matrix_iff (x y : State) : matrix x = matrix y ↔ key x = key y := by
  constructor
  · intro h
    have rows := List.map_inj_left.mp h
    funext i j
    by_cases hij : i ∈ sites ∧ j ∈ sites
    · have row := rows i hij.1
      have cell := List.map_inj_left.mp row j hij.2
      simpa [key, hij] using cell
    · simp [key, hij]
  · intro h
    apply List.map_congr_left
    intro i hi
    apply List.map_congr_left
    intro j hj
    have he := congrFun (congrFun h i) j
    simpa [key, hi, hj] using he

#print axioms symmetry_key
#print axioms matrix_iff
#print axioms palette_key_iff
#print axioms transform_key_iff
#print axioms route_keys
end Fto.Construct23.GatewayKey
