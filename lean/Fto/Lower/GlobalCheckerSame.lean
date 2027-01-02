import Fto.Lower.GlobalCheckerCross

/-! Two outer phases in the same checkerboard. A membership test here
discards the outer lengths. It can certify absence from a proposed
collection of middles but cannot certify absence of short solutions. -/
namespace Fto.Lower.GlobalCheckerSame
open GlobalCheckerCross

section
variable {X : Type} (g : Group X)
local infixl:70 " ⬝ " => g.mul
local prefix:80 "~ " => g.inv

def conjBy (c q : X) := c ⬝ q ⬝ ~c

/-- Undo the visible corner factor after a first corner c, the middle
with opposite-centre permutation v and coupled corner permutation t,
and a last corner b. The last corner cancels. -/
theorem normalize (c v t b : X) :
    c ⬝ v ⬝ b ⬝ ~(c ⬝ t ⬝ b) = conjBy g c (v ⬝ ~t) := by
  simp only [conjBy, g.invert, g.assoc, g.cancel]

theorem nested (c h q : X) :
    conjBy g c (conjBy g h q) = conjBy g (c ⬝ h) q := by
  simp only [conjBy, g.invert, g.assoc]

variable {Y : Type} (row : X → Y) (allowed : X → Prop)

def reaches (q : X) (y : Y) :=
  ∃ c, allowed c ∧ row (conjBy g c q) = y

/-- Middles with conjugate displacements have identical supports. -/
theorem sameSupport (q h : X) (y : Y)
    (fwd : ∀ c, allowed c → allowed (c ⬝ h))
    (rev : ∀ c, allowed c → allowed (c ⬝ ~h)) :
    reaches g row allowed (conjBy g h q) y ↔ reaches g row allowed q y := by
  constructor
  · rintro ⟨c,hc,e⟩
    exact ⟨_,fwd c hc,(congrArg row (nested g c h q).symm).trans e⟩
  · rintro ⟨c,hc,e⟩
    refine ⟨_,rev c hc,?_⟩
    have undo : c ⬝ ~h ⬝ h = c := by
      simpa only [g.twice] using g.undo c (~h)
    rwa [nested,undo]

/-- A simultaneous relabelling of colours and sites leaves each
template's support invariant. -/
theorem sameColumn (q h : X) (y : Y) (rename : Y → Y)
    (action : ∀ p, row (conjBy g h p) = rename (row p))
    (inj : Function.Injective rename)
    (fwd : ∀ c, allowed c → allowed (h ⬝ c))
    (rev : ∀ c, allowed c → allowed (~h ⬝ c)) :
    reaches g row allowed q y ↔ reaches g row allowed q (rename y) := by
  constructor
  · rintro ⟨c,hc,e⟩
    refine ⟨_,fwd c hc,?_⟩
    rw [← nested, action, e]
  · rintro ⟨c,hc,e⟩
    refine ⟨_,rev c hc,inj ?_⟩
    rwa [← action, nested, g.cancel]

end

theorem reject {I Y : Type} (ok : I → Y → Prop) (qs : List I)
    (probe : Y) (gap : ∀ i ∈ qs, ¬ ok i probe) :
    ¬ (∀ y, ∃ i ∈ qs, ok i y) := by
  intro full
  obtain ⟨i,hi,e⟩ := full probe
  exact gap i hi e

/-- A conditional capacity bound before applying the rare-column probes. -/
theorem need (n union : Nat) (maxSize : union ≤ n*11454)
    (full : 369600 ≤ union) : 33 ≤ n := by omega

/- Each row records counts for nonempty masks 1 through 31. The row
label is the stabilizer size in the edge alignment. These tables are
the native input, rather than a formal enumeration of the puzzle. -/
def counts : List (Nat × List Nat) := [
  (1,[3548401,19008,240,98211,3468,1420,996,75228,3372,1420,996,252,27,0,24,95133,603,24,0,108,12,12,0,23091,108,12,0,84,0,0,0]),
  (3,[705112,3216,0,17652,324,144,144,8316,288,144,144,0,0,0,0,11724,144,0,0,0,0,0,0,9336,36,0,0,0,0,0,0]),
  (9,[173250,0,0,3276,0,0,216,2088,0,0,216,0,0,0,0,2700,0,0,0,0,0,0,0,1188,0,0,0,0,0,0,0]),
  (81,[16855,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0])]

def countMask (k : Nat) (r : Nat × List Nat) :=
  (r.2.zipIdx 1 |>.map fun (n,m) => if m &&& k = k then n else 0).sum

def hits (k : Nat) := (counts.map (countMask k)).sum
def positions (k : Nat) :=
  (counts.map fun r => countMask k r * (81 * 81 / r.1) * 11520).sum

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem arithmetic : hits 19 = 0 ∧ hits 2 = 28376 ∧
    positions 2 = 1924638382080 := by decide +kernel

/-- If the three-probe count is exact, no row has the full support. -/
theorem gap {R : Type} (available : R → Nat → Prop) (r : R)
    (exactCount : (available r 0 ∧ available r 1 ∧ available r 4) → 0 < hits 19) :
    ¬ (∀ i, available r i) := by
  intro h
  have pos := exactCount ⟨h 0, h 1, h 4⟩
  rw [arithmetic.1] at pos
  exact Nat.lt_irrefl 0 pos

#print axioms arithmetic
#print axioms gap
#print axioms normalize
#print axioms sameSupport
#print axioms sameColumn
#print axioms reject
#print axioms need
end Fto.Lower.GlobalCheckerSame
