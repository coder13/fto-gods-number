/-! Arithmetic capacity of the pinned shared-conjugator architecture.
    The identification of the move grammar and the two bank histograms with
    the physical model is a separate native verification obligation. -/
namespace Fto.Lower.SharedConjugatorCapacity

def opposite (i : Nat) : Nat :=
  match i with
  | 0 => 7 | 1 => 6 | 2 => 3 | 3 => 2
  | 4 => 5 | 5 => 4 | 6 => 1 | _ => 0

def permitted (i j : Nat) : Bool :=
  i % 8 != j % 8 && (i % 8 < j % 8 || opposite (i % 8) != j % 8)

def next (v : List Nat) : List Nat :=
  (List.range 16).map fun j =>
    ((List.range 16).map fun i => if permitted i j then v[i]! else 0).sum

def ends : Nat → List Nat
  | 0 => List.replicate 16 1
  | n+1 => next (ends n)

def words : Nat → Nat
  | 0 => 1
  | n+1 => (ends n).sum

def edges : List (Nat × Nat) := [(0,1),(8,40),(9,72),(10,36),(11,12),(12,1464)]
def corners : List (Nat × Nat) := [(0,1),(9,16),(11,96),(12,348)]

def pairs (d : Nat) : Nat :=
  (edges.map fun e => (corners.map fun c =>
    if 0 < e.1+c.1 && 2*d+e.1+c.1 ≤ 23 then e.2*c.2 else 0).sum).sum

def oneOrder : Nat := 1 + ((List.range 8).map fun d => words d * pairs d).sum
def bothOrders : Nat := 2 * oneOrder - 1
def fibre : Nat := 2759049216000

theorem wordCounts : (List.range 8).map words =
    [1,16,208,2688,34752,449280,5808384,75091968] := by decide +kernel
theorem oneOrder_value : oneOrder = 12210961573 := by decide +kernel
theorem bothOrders_value : bothOrders = 24421923145 := by decide +kernel
theorem lessThanOnePercent : 100 * bothOrders < fibre := by
  rw [bothOrders_value]
  decide
theorem complement : fibre - bothOrders = 2734627292855 := by
  rw [bothOrders_value]
  decide

/-- If the distinct fixed-fibre outputs inject into the counted products,
    even granting every product a distinct valid output leaves >99% out. -/
theorem veto (covered : Nat) (h : covered ≤ bothOrders) :
    100 * covered < fibre := by
  have := lessThanOnePercent
  omega

-- With the audited legal-product census, the same bound applies to all
-- outputs from each solved frame, without fixing the target's centres.
def population : Nat := 11520 * 239500800 * 369600^2

theorem allFramesTiny : 1000000000000 * (12 * bothOrders) < population := by
  rw [bothOrders_value]
  decide +kernel

theorem allFramesVeto (covered : Nat) (h : covered ≤ 12 * bothOrders) :
    1000000000000 * covered < population := by
  have := allFramesTiny
  omega

-- A charged arbitrary preliminary alignment u is allowed as well. The
-- empty/empty bank pair is excluded because it is an unrestricted word.
def alignedPairs (u d : Nat) : Nat :=
  (edges.map fun e => (corners.map fun c =>
    if 0 < e.1+c.1 && u+2*d+e.1+c.1 ≤ 23 then e.2*c.2 else 0).sum).sum

def alignedOne : Nat := ((List.range 16).map fun u => words u *
  ((List.range 8).map fun d => words d * alignedPairs u d).sum).sum

def alignedFrames : Nat := 12 * 2 * alignedOne

theorem alignedOne_value : alignedOne = 3304565709339479076 := by decide +kernel
theorem alignedFrames_value : alignedFrames = 79309577024147497824 := by
  unfold alignedFrames
  rw [alignedOne_value]

theorem alignedVeto : 4000 * alignedFrames < population := by
  rw [alignedFrames_value]
  decide +kernel

theorem alignedCoverageVeto (covered : Nat) (h : covered ≤ alignedFrames) :
    4000 * covered < population := by
  have := alignedVeto
  omega

-- The extended corner table is used as a charged residual after an
-- arbitrary opening. The identity tail is excluded from this bound.
def extendedCorners : List (Nat × Nat) :=
  [(9,16),(11,96),(12,348),(13,354),(14,1071),(15,918),(16,756),
   (17,864),(18,1768),(19,1536),(20,1580),(21,1748),(22,219),(23,82)]

def cornerOnly : Nat := (extendedCorners.map fun c => c.2 *
  (((List.range (24-c.1)).map words).sum)).sum

theorem cornerOnly_value : cornerOnly = 82294660301802220 := by decide +kernel
theorem cornerOnlyVeto : 100000 * (12 * cornerOnly) < population := by
  rw [cornerOnly_value]
  decide +kernel

-- Budget 22, with arbitrary charged alignment and either shared-loop order,
-- or a charged corner-only correction. The two supplies may overlap.
def alignedPairs22 (u d : Nat) : Nat :=
  (edges.map fun e => (corners.map fun c =>
    if 0 < e.1+c.1 && u+2*d+e.1+c.1 ≤ 22 then e.2*c.2 else 0).sum).sum
def alignedOne22 : Nat := ((List.range 16).map fun u => words u *
  ((List.range 8).map fun d => words d * alignedPairs22 u d).sum).sum
def cornerOnly22 : Nat := (extendedCorners.map fun c => c.2 *
  (((List.range (23-c.1)).map words).sum)).sum
def supply22 : Nat := 24 * alignedOne22 + 12 * cornerOnly22
def guardPopulation : Nat := 11520 * 239500800 * 49078120896

theorem supply22_value : supply22 = 6211003249296243672 := by decide +kernel
theorem guardSupplyVeto : 10000 * supply22 < guardPopulation := by
  rw [supply22_value]
  decide +kernel
theorem liftedSupplyVeto : 10000 * (17 * supply22) < 3 * population := by
  rw [supply22_value]
  decide +kernel

-- Grant every nontrivial corner configuration at the native lower bound
-- of nine turns, independently of any pinned correction word.
def allCorner22 : Nat := 12 * 11519 * ((List.range 14).map words).sum
def broadSupply22 : Nat := 24 * alignedOne22 + allCorner22
theorem allCorner22_value : allCorner22 = 52526888434212083316 := by decide +kernel
theorem broadSupplyVeto : 10000 * (17 * broadSupply22) < 27 * population := by
  unfold broadSupply22
  rw [allCorner22_value]
  decide +kernel

#print axioms wordCounts
#print axioms veto
#print axioms allFramesVeto
#print axioms alignedCoverageVeto
#print axioms cornerOnlyVeto
#print axioms guardSupplyVeto
#print axioms liftedSupplyVeto
#print axioms broadSupplyVeto
end Fto.Lower.SharedConjugatorCapacity
