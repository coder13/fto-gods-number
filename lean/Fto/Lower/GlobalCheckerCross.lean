import Fto.Lower.GlobalCheckerCells

/-! Cross-checkerboard overlap. Native conjugacy counts and the
interpretation as a class convolution are separate obligations. -/
namespace Fto.Lower.GlobalCheckerCross

def mat : List (List Int) := [
  [264960,4147200,15851520,15851520,5898240,11059200,4976640,5898240,11059200,3409920,2672640,4147200,3409920,5898240,5898240,10506240,829440,9584640,6359040,1071360,2672640,1232640,11520],
  [25920,3041280,14100480,14100480,7962624,12026880,6220800,7962624,12026880,2488320,1824768,6967296,2488320,7962624,7962624,6773760,1866240,8294400,6428160,160704,1824768,195264,5184],
  [13760,1958400,14571520,13329920,8192000,12710400,7257600,8192000,13542400,2150400,1945600,5587200,2150400,8192000,8192000,7257600,1670400,8192000,5299200,164800,1945600,185600,9600],
  [13760,1958400,13329920,14571520,8192000,13542400,7257600,8192000,12710400,2150400,1945600,5587200,2150400,8192000,8192000,7257600,1670400,8192000,5299200,164800,1945600,185600,9600],
  [8192,1769472,13107200,13107200,9805824,13107200,7077888,8478720,13107200,1900544,1966080,5308416,1966080,8978432,8978432,7077888,1769472,7733248,5308416,122880,1900544,122880,8192],
  [9600,1670400,12710400,13542400,8192000,14571520,7257600,8192000,13329920,1945600,2150400,5299200,1945600,8192000,8192000,7257600,1958400,8192000,5587200,185600,2150400,164800,13760],
  [7776,1555200,13063680,13063680,7962624,13063680,9469440,7962624,13063680,2115072,2115072,5080320,2115072,7962624,7962624,8833536,1693440,8460288,4665600,168480,2115072,194400,16416],
  [8192,1769472,13107200,13107200,8478720,13107200,7077888,9805824,13107200,1900544,1966080,5308416,1966080,8978432,8978432,7077888,1769472,7733248,5308416,122880,1900544,122880,8192],
  [9600,1670400,13542400,12710400,8192000,13329920,7257600,8192000,14571520,1945600,2150400,5299200,1945600,8192000,8192000,7257600,1958400,8192000,5587200,185600,2150400,164800,13760],
  [18944,2211840,13762560,13762560,7602176,12451840,7520256,7602176,12451840,3082240,2336768,5898240,2254848,7864320,7864320,7520256,1622016,9273344,5308416,214528,1837056,235008,14848],
  [14848,1622016,12451840,12451840,7864320,13762560,7520256,7864320,13762560,2336768,3082240,5308416,1837056,7602176,7602176,7520256,2211840,9273344,5898240,235008,2254848,214528,18944],
  [8640,2322432,13409280,13409280,7962624,12718080,6773760,7962624,12718080,2211840,1990656,7326720,2211840,7962624,7962624,6220800,2142720,8515584,6511104,159552,1990656,205632,13248],
  [18944,2211840,13762560,13762560,7864320,12451840,7520256,7864320,12451840,2254848,1837056,5898240,3082240,7602176,7602176,7520256,1622016,9273344,5308416,214528,2336768,235008,14848],
  [8192,1769472,13107200,13107200,8978432,13107200,7077888,8978432,13107200,1966080,1900544,5308416,1900544,9805824,8478720,7077888,1769472,7733248,5308416,122880,1966080,122880,8192],
  [8192,1769472,13107200,13107200,8978432,13107200,7077888,8978432,13107200,1966080,1900544,5308416,1900544,8478720,9805824,7077888,1769472,7733248,5308416,122880,1966080,122880,8192],
  [16416,1693440,13063680,13063680,7962624,13063680,8833536,7962624,13063680,2115072,2115072,4665600,2115072,7962624,7962624,9469440,1555200,8460288,5080320,194400,2115072,168480,7776],
  [5184,1866240,12026880,12026880,7962624,14100480,6773760,7962624,14100480,1824768,2488320,6428160,1824768,7962624,7962624,6220800,3041280,8294400,6967296,195264,2488320,160704,25920],
  [13312,1843200,13107200,13107200,7733248,13107200,7520256,7733248,13107200,2318336,2318336,5677056,2318336,7733248,7733248,7520256,1843200,9510912,5677056,228352,2318336,228352,13312],
  [13248,2142720,12718080,12718080,7962624,13409280,6220800,7962624,13409280,1990656,2211840,6511104,1990656,7962624,7962624,6773760,2322432,8515584,7326720,205632,2211840,159552,8640],
  [71424,1714176,12656640,12656640,5898240,14254080,7188480,5898240,14254080,2574336,2820096,5105664,2574336,5898240,5898240,8294400,2082816,10960896,6580224,1350912,2820096,1075968,82176],
  [14848,1622016,12451840,12451840,7602176,13762560,7520256,7602176,13762560,1837056,2254848,5308416,2336768,7864320,7864320,7520256,2211840,9273344,5898240,235008,3082240,214528,18944],
  [82176,2082816,14254080,14254080,5898240,12656640,8294400,5898240,12656640,2820096,2574336,6580224,2820096,5898240,5898240,7188480,1714176,10960896,5105664,1075968,2574336,1350912,71424],
  [11520,829440,11059200,11059200,5898240,15851520,10506240,5898240,15851520,2672640,3409920,6359040,2672640,5898240,5898240,4976640,4147200,9584640,4147200,1232640,3409920,1071360,264960]]

def g : Int := 11520

def applyFactor (v : List Int) (d : Int) :=
  mat.zipWith (fun row w => (row.zipWith (· * ·) v).sum - (g/d)*(g/d)*w) v

def degrees : List Int := [5,6,8,9,10,15,18,24,30,40,45]

/- M is unnormalised. Translation of this identity at the centred
point mass suffices whenever M represents central convolution. -/
set_option maxRecDepth 4096 in
set_option maxHeartbeats 30000000 in
theorem kernelPolynomial :
    degrees.foldl applyFactor (11519 :: List.replicate 22 (-1)) =
      List.replicate 23 0 := by decide +kernel

structure Group (X : Type) where
  mul : X → X → X
  inv : X → X
  assoc : ∀ x y z, mul (mul x y) z = mul x (mul y z)
  cancel : ∀ x y, mul x (mul (inv x) y) = y
  cancel' : ∀ x y, mul (inv x) (mul x y) = y
  undo : ∀ x y, mul (mul x y) (inv y) = x
  invert : ∀ x y, inv (mul x y) = mul (inv y) (inv x)
  twice : ∀ x, inv (inv x) = x

section
variable {X : Type} (h : Group X)
local infixl:70 " ⬝ " => h.mul
local prefix:80 "~ " => h.inv

private theorem reverseUndo (x y : X) : x ⬝ ~y ⬝ y = x := by
  have e := h.undo x (~y)
  rwa [h.twice] at e

/-- Uniformly drawing four factors also draws the new four
coordinates uniformly, since the following maps undo each other. -/
def change (a b c d : X) :=
  (a ⬝ b ⬝ c ⬝ d, ~(a ⬝ ~c) ⬝ (a ⬝ b) ⬝ a, a ⬝ b, a ⬝ ~c)

def restore (x j u k : X) :=
  let a := ~u ⬝ k ⬝ j
  let c := ~k ⬝ a
  (a, ~a ⬝ u, c, ~c ⬝ ~u ⬝ x)

theorem leftInverse (a b c d : X) :
    (let p := change h a b c d
     restore h p.1 p.2.1 p.2.2.1 p.2.2.2) = (a,b,c,d) := by
  simp only [change,restore,h.invert,h.twice,h.assoc,h.cancel']
  simp only [← h.assoc,reverseUndo]

theorem rightInverse (x j u k : X) :
    (let p := restore h x j u k
     change h p.1 p.2.1 p.2.2.1 p.2.2.2) = (x,j,u,k) := by
  simp only [change,restore,h.invert,h.twice,h.assoc,h.cancel,h.cancel']
  all_goals simp only [← h.assoc,h.undo,h.twice]

/-- The second coordinate of the four-step displacement is conjugate
to the inverse of the first times an independent commutator. -/
theorem fourStep (a b c d : X) :
    (let p := change h a b c d
     let x := p.1
     let j := p.2.1
     let u := p.2.2.1
     let k := p.2.2.2
     ~j ⬝ ~x ⬝ (u ⬝ ~k ⬝ ~u ⬝ k) ⬝ j) = ~a ⬝ ~b ⬝ ~c ⬝ ~d := by
  simp only [change,h.invert,h.twice,h.assoc,h.cancel']
  simp only [← h.assoc,reverseUndo]

end

private theorem square (x : Int) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have aux := Int.mul_nonneg (a := -x) (b := -x) (by omega) (by omega)
    grind

/-- For population n and counts a,b the norm inequality followed by
AM-GM gives the assumption. Separate the remaining mixed product so
that one pass over the sectors suffices. -/
theorem sector (n a b joint : Int)
    (spectral : 10 * (n * joint - a*b) ≤ a*(n-a) + b*(n-b)) :
    10*n*joint ≤ n*(a+b) + 4*(a*a+b*b) := by
  have sq := square (a-b)
  grind

/-- A sum of row overlaps can be bounded using one square per middle.
The incremental bound is the variance identity with one new term. -/
theorem rowSquares (l : List Int) :
    l.sum*l.sum ≤ (l.length : Int)*(l.map (fun t => t*t)).sum := by
  have dev (x : Int) (r : List Int) :
      0 ≤ (r.map (fun t => t*t)).sum - 2*x*r.sum + (r.length : Int)*x*x := by
    induction r with
    | nil => simp
    | cons y ys ih =>
      have h := square (x-y)
      simp only [List.map_cons, List.sum_cons, List.length_cons, Int.natCast_add,
        Int.natCast_one]
      grind
  induction l with
  | nil => simp
  | cons x xs ih =>
    have h := dev x xs
    simp only [List.map_cons, List.sum_cons, List.length_cons, Int.natCast_add,
      Int.natCast_one]
    grind

/-- The chamber counts are external. The first assumption is the
integer form of summing the norm bound over paired chambers. The
second numerator bounds the sum of squared occupancies. -/
theorem combined (both overlap hull moment : Nat)
    (entries : 2*73272526161840415181 ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (size : hull = 2123931843684*81*81*11520)
    (energy : moment ≤ 81*230130697894368270336) :
    overlap ≤ 33400994343706129616 ∧ 113144057979974700746 ≤ both := by
  omega

open GlobalFrontierOverlap GlobalCheckerCells

/-- Retain the block if and only if its contribution is positive.
The Nat subtraction in the pricing function truncates at zero. -/
theorem retain (ball size : Nat) :
    (10*ball - size) + (if size < 10*ball then size else 0) =
      10 * (if size < 10*ball then ball else 0) := by
  split <;> omega

def netLines : List Line := [
  ⟨1,11520,680244480,0⟩,
  ⟨0,0,0,0⟩,
  ⟨48,552960,680244480,10240⟩,
  ⟨576,6587136,680244480,1582720⟩,
  ⟨7092,80352720,680242880,150004970⟩,
  ⟨86616,974880960,680079780,6761149690⟩,
  ⟨1086264,12224761632,668916820,179171228790⟩,
  ⟨13884059,155946789108,564539170,585446143020⟩,
  ⟨177038067,1954697907648,294254860,467477609050⟩]

/-- The hull is now only the retained blocks on one side. We can keep
the full second moment as an upper bound by monotonicity. -/
theorem selective {X : Type} (book : Line → Occurrences X)
    (one both overlap hull moment : Nat)
    (counts : ∀ r ∈ netLines, matchesLine r (book r))
    (net : total netLines (fun r => paid (book r)) + hull ≤ 10*one)
    (entries : 2*one ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (energy : moment ≤ 81*230130697894368270336) :
    114911991775384094950 ≤ both := by
  have cert : total netLines bound = 581032384755199582350 := by decide +kernel
  have h := priced netLines book _ counts (Nat.le_refl _)
  rw [cert] at h
  omega

#print axioms retain
#print axioms selective
#print axioms leftInverse
#print axioms rightInverse
#print axioms fourStep
#print axioms sector
#print axioms rowSquares
#print axioms combined
#print axioms kernelPolynomial
end Fto.Lower.GlobalCheckerCross
