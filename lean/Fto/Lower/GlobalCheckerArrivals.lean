import Fto.Lower.GlobalCheckerCross

/-! Pricing several routes into the same checkerboard block.
The physical enumeration and the sector bound remain hypotheses. -/
namespace Fto.Lower.GlobalCheckerArrivals
open GlobalFrontierOverlap

variable {X : Type}

/-- Left translation cancels from every relative placement. This applies
both to a common z and to relabellings of all possible first corners. -/
theorem displacement (g : GlobalCheckerCross.Group X) (z x y : X) :
    g.mul (g.inv (g.mul z x)) (g.mul z y) = g.mul (g.inv x) y := by
  rw [g.invert, g.assoc, g.cancel']

/-- A displacement and its inverse exchange the radii. The transformation
x ↦ y*x is bijective with inverse x ↦ y⁻¹*x. -/
theorem transpose (g : GlobalCheckerCross.Group X) (cost : X → Nat)
    (y x : X) (a b : Nat) :
    (cost x ≤ a ∧ cost (g.mul y x) ≤ b) ↔
    (cost (g.mul y x) ≤ b ∧ cost (g.mul (g.inv y) (g.mul y x)) ≤ a) := by
  rw [g.cancel', and_comm]

/-- A colour change acts on the key independently of the middle.
The hypothesis identifies a lift of that colour change. -/
theorem translate {A I : Type} (d : GlobalCheckerCells.Data X A I)
    (w : A) (b : I → Nat) (p : I → I) (rho : Nat → Nat) (t z : X)
    (acts : b ∘ d.site t = rho ∘ b) :
    (GlobalCheckerCells.first d w (d.mul t z),
     GlobalCheckerCells.second d b (d.mul t z) p) =
    (d.app (GlobalCheckerCells.first d w z) (d.inv t),
     rho ∘ GlobalCheckerCells.second d b z p) := by
  unfold GlobalCheckerCells.first GlobalCheckerCells.second
  rw [d.invert, d.right, d.compose]
  exact Prod.ext rfl (funext fun i => congrFun acts (d.site z (p i)))

/-- Contributions of two placements sharing a block are additive at
the stated rates even when their individual radii are different. -/
theorem pair (a b meet cap union x y size : Nat)
    (overlap : meet ≤ cap) (ie : union + meet = a + b)
    (price : x + y ≤ 10 * (a + b - cap) - size) :
    x + y ≤ 10 * union - size := by omega

/-- The role of a bundle fixes one price. Its charge can exceed its
actual credit by at most the largest shortfall across all possible
roles. No condition on the algorithm that chose the prices is needed. -/
theorem charge (xs : List X) (role : X → Nat) (price : Nat → Nat)
    (weight : X → Nat → Nat) (loss : X → Nat)
    (safe : ∀ x ∈ xs, price (role x) - weight x (role x) ≤ loss x) :
    total xs (fun x => price (role x)) ≤
    total xs (fun x => weight x (role x)) + total xs loss := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    have h := safe x (by simp)
    have t := ih (fun y hy => safe y (by simp [hy]))
    simp only [total,List.map_cons,List.sum_cons] at t ⊢
    omega

structure Tier where
  demand : List Nat
  price : List Nat
  loss : Nat

def gross (r : Tier) := (r.demand.zipWith (· * ·) r.price).sum
def bound (r : Tier) := gross r - r.loss

structure Book (X : Type) where
  xs : List X
  role : X → Nat
  weight : X → Nat → Nat
  loss : X → Nat

def rate (r : Tier) (i : Nat) := r.price[i]?.getD 0
def earned (a : Book X) := total a.xs (fun i => a.weight i (a.role i))

def matchesTier (r : Tier) (a : Book X) : Prop :=
  total a.xs (fun i => rate r (a.role i)) = gross r ∧
  total a.xs a.loss = r.loss ∧
  ∀ i ∈ a.xs, rate r (a.role i) - a.weight i (a.role i) ≤ a.loss i

theorem priced (rs : List Tier) (book : Tier → Book X)
    (counts : ∀ r ∈ rs, matchesTier r (book r)) :
    total rs bound ≤ total rs (fun r => earned (book r)) := by
  induction rs with
  | nil => exact Nat.le_refl _
  | cons r rs ih =>
    have step : bound r ≤ earned (book r) := by
      obtain ⟨a,b,c⟩ := counts r (by simp)
      have h := charge (book r).xs (book r).role (rate r) (book r).weight (book r).loss c
      rw [a,b] at h
      unfold bound earned
      omega
    exact Nat.add_le_add step (ih (fun s hs => counts s (by simp [hs])))


def tiers : List Tier := [
  ⟨[0,960,0,0,0,0,0,0,0,0,0,0,0],[0,8162933760,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880],0⟩,
  ⟨[0,0,0,0,0,0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0,0,0,0,0,0],0⟩,
  ⟨[0,46080,0,0,0,0,0,0,0,0,0,0,0],[0,8162933760,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880],491520⟩,
  ⟨[4032,548928,0,0,0,0,0,0,0,0,0,0,0],[0,8162933760,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880,4081466880],911646720⟩,
  ⟨[112260,6696060,0,0,0,0,0,0,0,0,0,0,0],[0,8162894720,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560,4081459560],928267979400⟩,
  ⟨[1911280,81240080,0,0,0,0,0,0,0,0,0,0,0],[0,8159730140,4081231820,4081250730,4081250730,4081250730,4081250730,4081250730,4081250730,4081250730,4081292210,4081292210,4081292210],482554554228720⟩,
  ⟨[31633878,998897670,2489828,532524,240918,2017894,2665012,10922466,7086748,9208000,4429878,71664,0],[0,7941600305,4036570080,4048442280,4052909025,4053056010,4053056010,4053056010,4053056010,4053056010,4053233490,4053233490,4053233490],107575378992705240⟩,
  ⟨[365431954,12721310992,30174154,7287788,3493474,25536200,46715884,154826750,95719918,144980368,39439666,335092,240],[0,6461396540,3568104780,3639731765,3669189860,3672501980,3674615260,3674615260,3675915780,3675915780,3676008260,3679840280,3679840280],4038628326985742160⟩,
  ⟨[6554553506,157588524994,498923378,111298958,56433946,356618636,666792016,2139331190,2190319926,3558930452,1015519718,11698068,68332],[0,3289040600,2083325730,2200019890,2253808210,2265207480,2273893560,2273893560,2278743860,2278743860,2278758480,2290510580,2290510580],42104424547599870500⟩]

def whole : List Tier := [
  ⟨[0,960],[0,972],0⟩,
  ⟨[0,0],[0,0],0⟩,
  ⟨[0,46080],[0,972],1536⟩,
  ⟨[4032,548928],[0,972],1433664⟩,
  ⟨[112260,6696060],[0,850],366266340⟩,
  ⟨[1911280,81240080],[0,337],3432765312⟩,
  ⟨[24083304,1018730136],[0,88],22762662120⟩,
  ⟨[333130881,12995565759],[0,22],128413661691⟩,
  ⟨[7065052016,162891492304],[0,6],661237180245⟩]

/-- Bundled prices for a whole free finishing block. The physically
enumerated demands and deficits are not generated in Lean. -/
theorem complete (book : Tier → Book X) (blocks : Nat)
    (counts : ∀ r ∈ whole, matchesTier r (book r))
    (distinct : total whole (fun r => earned (book r)) ≤ blocks) :
    570334520438 ≤ blocks := by
  have cert : total whole bound = 570334520438 := by decide +kernel
  rw [← cert]
  exact Nat.le_trans (priced whole book counts) distinct

/- Apply the sector overlap inequality to a subcollection of the
same full blocks. Net contributions include the cost of the hull. -/
set_option maxRecDepth 4096 in
set_option maxHeartbeats 800000 in
theorem combined (book : Tier → Book X) (one both overlap hull moment : Nat)
    (counts : ∀ r ∈ tiers, matchesTier r (book r))
    (net : total tiers (fun r => earned (book r)) + hull ≤ 10*one)
    (entries : 2*one ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (energy : moment ≤ 81*230130697894368270336) :
    116531917796031839108 ≤ both := by
  have cert : total tiers bound = 589132014858438303140 := by decide +kernel
  have h := priced tiers book counts
  rw [cert] at h
  omega

#print axioms displacement
#print axioms transpose
#print axioms translate
#print axioms pair
#print axioms charge
#print axioms complete
#print axioms combined
end Fto.Lower.GlobalCheckerArrivals
