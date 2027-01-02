import Fto.Lower.GlobalCheckerCells
import Fto.Lower.Batch

/-! Fixed final checkerboard. The subgroup diameter, key counts and
finite pair and triple searches remain external inputs. -/
namespace Fto.Lower.GlobalCheckerBlocks
open GlobalCheckerCells GlobalFrontierOverlap

/-- Concrete FTO transfer for a whole block, given the supplied
representatives of its right actions. Use the displayed orientations
from the entry, since a last frame change costs zero. -/
theorem finish {s : State} (p : List Move) (start : run solved p = s)
    (short : p.length ≤ 12) (block : State → Prop)
    (ends : ∀ x, block x → ∃ q : List Move, q.length ≤ 11 ∧ run s q = x)
    (x : State) (hx : block x) : within x 23 := by
  obtain ⟨q,hq,rfl⟩ := ends x hx
  subst s
  rw [← run_append]
  refine ⟨undo (p++q),by rw [undo_length,List.length_append]; omega,?_⟩
  rw [run_undo]
  exact ⟨0,funext (by decide +kernel)⟩

def blockLines : List Line := [
  ⟨1,11520,81,0⟩,
  ⟨0,0,0,0⟩,
  ⟨48,552960,81,32⟩,
  ⟨576,6587136,81,2489⟩,
  ⟨7092,80352720,76,111381⟩,
  ⟨86616,974880960,33,96488⟩,
  ⟨1086264,12224761632,10,51837⟩,
  ⟨13884059,155946789108,3,22828⟩,
  ⟨177038067,1954697907648,1,9591⟩]

theorem completeBlocks {X : Type} (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ blockLines, matchesLine r (book r))
    (distinct : total blockLines (fun r => paid (book r)) ≤ population) :
    503268230311 ≤ population := by
  have cert : total blockLines bound = 503268230311 := by decide +kernel
  rw [← cert]
  exact priced blockLines book population counts distinct

variable {G : Type}
structure Group (G : Type) where
  mul : G → G → G
  inv : G → G
  dist : G → Nat
  assoc : ∀ x y z, mul (mul x y) z = mul x (mul y z)
  cancel : ∀ x y, mul x (mul (inv x) y) = y
  undo : ∀ x y, mul (mul x y) (inv y) = x
  twice : ∀ x, inv (inv x) = x

variable (d : Group G)

/-- The bad relative shifts for two balls are exactly the product
of their complements, with the second factor inverted. -/
theorem outside (y : G) (a b : Nat) :
    (∃ x, a < d.dist x ∧ b < d.dist (d.mul y x)) ↔
    ∃ x z, a < d.dist x ∧ b < d.dist z ∧ y = d.mul z (d.inv x) := by
  constructor
  · rintro ⟨x,h,g⟩
    exact ⟨x,d.mul y x,h,g,(d.undo y x).symm⟩
  · rintro ⟨x,z,h,g,rfl⟩
    refine ⟨x,h,?_⟩
    have e := d.undo z (d.inv x)
    rw [d.twice] at e
    rwa [e]

def miss (y z : G) : Prop :=
  ∃ x, 8 < d.dist x ∧ 8 < d.dist (d.mul y x) ∧ 8 < d.dist (d.mul z x)

/-- One bit per possible inverse centre. A set bit in the union
must have a witness, even if we stopped before the final column. -/
def unionBits (bits : G → Nat) (y : G) (idx : G → Nat) : List G → Nat
  | [] => 0
  | x::xs => (if (bits x).testBit (idx y) then bits x else 0) |||
      unionBits bits y idx xs

theorem maskSound (bits : G → Nat) (idx : G → Nat) (y z : G) (xs : List G)
    (outsideFirst : ∀ x ∈ xs, 8 < d.dist x)
    (valid : ∀ x t, (bits x).testBit (idx t) = true → 8 < d.dist (d.mul t x))
    (eliminated : (unionBits bits y idx xs).testBit (idx z) = true) :
    miss d y z := by
  induction xs with
  | nil => simp [unionBits] at eliminated
  | cons x xs ih =>
    rw [unionBits,Nat.testBit_or,Bool.or_eq_true] at eliminated
    rcases eliminated with hz | h
    · split at hz
      · rename_i hy
        exact ⟨x,outsideFirst x (by simp),valid x y hy,valid x z hz⟩
      · simp at hz
    · exact ih (fun t ht => outsideFirst t (by simp [ht])) h

structure Rotation where
  f : G → G
  onto : ∀ t, ∃ x, f x = t
  compose : ∀ a b, f (d.mul a b) = d.mul (f a) (f b)
  length : ∀ a, d.dist (f a) = d.dist a

/-- To normalize the second entry, we can swap the first two entries
and rotate. The third entry must still range over the whole group. -/
theorem allTriples (rep : G → Prop)
    (normalize : ∀ y, ∃ r : Rotation d, rep (r.f y) ∨ rep (r.f (d.inv y)))
    (tested : ∀ y, rep y → ∀ z, miss d y z) (y z : G) : miss d y z := by
  obtain ⟨r,hr⟩ := normalize y
  have move (u v : G) (h : rep (r.f u)) : miss d u v := by
    obtain ⟨x,hx,hu,hv⟩ := tested _ h (r.f v)
    obtain ⟨t,rfl⟩ := r.onto x
    rw [r.length] at hx
    rw [← r.compose,r.length] at hu hv
    exact ⟨t,hx,hu,hv⟩
  rcases hr with h | h
  · exact move y z h
  · obtain ⟨x,hx,hy,hz⟩ := move (d.inv y) (d.mul z (d.inv y)) h
    refine ⟨d.mul (d.inv y) x,hy,?_,?_⟩
    · rwa [d.cancel]
    · rwa [d.assoc] at hz

/-- Anchors reached in 15 or more turns leave at most eight for
the final subgroup. Any common miss disproves that particular cover. -/
theorem longEntries (y z : G) (h : miss d y z) {a b c : Nat}
    (ha : 15 ≤ a) (hb : 15 ≤ b) (hc : 15 ≤ c) :
    ∃ x, 23 < a + d.dist x ∧ 23 < b + d.dist (d.mul y x) ∧
      23 < c + d.dist (d.mul z x) := by
  obtain ⟨x,hx,hy,hz⟩ := h
  exact ⟨x,by omega,by omega,by omega⟩

/-- Charge one unit per prefix through 14, another through 13, and
a third through 12. The local conditions come from diameter 11,
the failed 9+8 test and the failed triple test, respectively. -/
theorem charge (k a b c : Nat) (pos : 0 < k)
    (nest1 : a ≤ b) (nest2 : b ≤ c)
    (one : k = 1 → 1 ≤ a)
    (two : k = 2 → 1 ≤ b ∨ 2 ≤ c)
    (three : k = 3 → 1 ≤ c) : 4 ≤ k+a+b+c := by omega

theorem globalFloor (n a b c few : Nat)
    (sum : 4*33659265024000000 ≤ n+a+b+c)
    (p12 : a ≤ 13641450767049) (p13 : b ≤ 176359447872201)
    (p14 : c ≤ 2280010783670985) (threeOrFewer : few ≤ c) :
    132167048413689765 ≤ n ∧ 31379254240329015 + few ≤ 33659265024000000 := by
  omega

structure Block where
  entries : Nat
  at12 : Nat
  at13 : Nat
  at14 : Nat
  pos : 0 < entries
  nest1 : at12 ≤ at13
  nest2 : at13 ≤ at14
  one : entries = 1 → 1 ≤ at12
  two : entries = 2 → 1 ≤ at13 ∨ 2 ≤ at14
  three : entries = 3 → 1 ≤ at14

def few (b : Block) := if b.entries ≤ 3 then 1 else 0

theorem charges (xs : List Block) :
    4*xs.length ≤ total xs Block.entries + total xs Block.at12 +
      total xs Block.at13 + total xs Block.at14 ∧
    total xs few ≤ total xs Block.at14 := by
  induction xs with
  | nil => simp [total]
  | cons b xs ih =>
    have h := charge _ _ _ _ b.pos b.nest1 b.nest2 b.one b.two b.three
    have g : few b ≤ b.at14 := by
      have ab := b.nest1
      have bc := b.nest2
      unfold few
      split <;> omega
    simp only [total,List.map_cons,List.sum_cons,List.length_cons] at ih ⊢
    omega

-- State of the normal-prefix recurrence after depth n+2.
def sums : Nat → Nat × Nat × Nat
  | 0 => (8,96,105)
  | n+1 =>
    let (p,q,z) := sums n
    (q,12*(q+p),z+12*(q+p))

def capacity (n : Nat) := (sums (n-2)).2.2

theorem requiredEntries (xs : List Block) (n : xs.length = 33659265024000000)
    (p12 : total xs Block.at12 ≤ capacity 12)
    (p13 : total xs Block.at13 ≤ capacity 13)
    (p14 : total xs Block.at14 ≤ capacity 14) :
    132167048413689765 ≤ total xs Block.entries ∧
      31379254240329015 + total xs few ≤ 33659265024000000 := by
  obtain ⟨h,g⟩ := charges xs
  rw [n] at h
  exact globalFloor _ _ _ _ _ h p12 p13 p14 g

/-- Even allowing a different final side for each target, all entries
can pay for at most the first nine distance layers each. Only the
shorter prefixes can add layers 9 to 11. No disjointness is needed. -/
theorem eitherSide (k m9 m10 m11 : Nat)
    (coverage : 31408133379194880000000 ≤
      k*764355 + m9*166276 + m10*2457 + m11*32)
    (p9 : m9 ≤ 2*capacity 14)
    (p10 : m10 ≤ 2*capacity 13)
    (p11 : m11 ≤ 2*capacity 12) :
    40097917498654204 ≤ k := by
  change m9 ≤ 4560021567341970 at p9
  change m10 ≤ 352718895744402 at p10
  change m11 ≤ 27282901534098 at p11
  omega

#print axioms eitherSide
#print axioms finish
#print axioms completeBlocks
#print axioms outside
#print axioms maskSound
#print axioms allTriples
#print axioms longEntries
#print axioms charge
#print axioms globalFloor
#print axioms requiredEntries
end Fto.Lower.GlobalCheckerBlocks
