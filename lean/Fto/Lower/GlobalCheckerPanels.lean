import Std

/-! Corner-normalized centres. The puzzle actions, group counts and
assignment of bases to products are computed outside the kernel. -/
namespace Fto.Lower.GlobalCheckerPanels

section
variable {B R G : Type} (base : G → B → B) (row : G → R → R)

def related (x y : B × R) := ∃ g : G, base g x.1 = y.1 ∧ row g x.2 = y.2

/-- Once the base is fixed, only its stabilizer acts on the second list. -/
theorem sameBase (b : B) (r s : R) :
    related base row (b,r) (b,s) ↔ ∃ g, base g b = b ∧ row g r = s := Iff.rfl

theorem productUnique {I J : Type} (b : I → B) (r : I → J → R)
    (left : ∀ i j g, base g (b i) = b j → i = j)
    (right : ∀ i k l g, base g (b i) = b i → row g (r i k) = r i l → k = l)
    {i j : I} {k l : J}
    (e : related base row (b i,r i k) (b j,r j l)) : (i,k) = (j,l) := by
  obtain ⟨g,h,t⟩ := e
  have u := left i j g h
  subst j
  rw [right i k l g h t]

theorem productCover {I J : Type} (b : I → B) (r : I → J → R)
    (left : ∀ x, ∃ i g, base g x = b i)
    (right : ∀ i y, ∃ k g, base g (b i) = b i ∧ row g y = r i k)
    (compose : ∀ g h, ∃ a, (∀ x, base a x = base h (base g x)) ∧
                           (∀ y, row a y = row h (row g y)))
    (x : B) (y : R) : ∃ i k, related base row (x,y) (b i,r i k) := by
  obtain ⟨i,g,hg⟩ := left x
  obtain ⟨k,h,hb,hr⟩ := right i (row g y)
  obtain ⟨a,p,q⟩ := compose g h
  exact ⟨i,k,a,(p x).trans ((congrArg (base h) hg).trans hb),(q y).trans hr⟩

theorem filter {Y : Type} (recover : B → R → Y) (act : G → Y → Y)
    (law : ∀ g b r, act g (recover b r) = recover (base g b) (row g r))
    (inj : ∀ b r c s, recover b r = recover c s → b = c ∧ r = s)
    (g : G) (b : B) (r : R) :
    act g (recover b r) = recover b r ↔ base g b = b ∧ row g r = r := by
  rw [law]
  constructor
  · exact inj _ _ _ _
  · rintro ⟨p,q⟩
    rw [p,q]
end

structure Product where
  order : Nat
  bases : Nat
  columns : List (Nat × Nat)

def products : List Product := [
  ⟨1,4789926624,[(1, 136604160000)]⟩,
  ⟨2,45312,[(1, 68301260800), (2, 1638400)]⟩,
  ⟨2,15000,[(1, 68302028800), (2, 102400)]⟩,
  ⟨2,8848,[(1, 68301895200), (2, 369600)]⟩,
  ⟨2,91776,[(1, 68301895200), (2, 369600)]⟩,
  ⟨2,15142,[(1, 68301895200), (2, 369600)]⟩,
  ⟨3,2856,[(1, 45534716112), (3, 11664)]⟩,
  ⟨4,96,[(1, 34150579712), (2, 920064), (4, 1024)]⟩,
  ⟨4,112,[(1, 34150446240), (2, 1186880), (4, 1280)]⟩,
  ⟨4,160,[(1, 34150630400), (2, 818560), (4, 1280)]⟩,
  ⟨4,196,[(1, 34149813248), (2, 2451456), (4, 4096)]⟩,
  ⟨4,112,[(1, 34150446240), (2, 1186880), (4, 1280)]⟩,
  ⟨4,160,[(1, 34150630400), (2, 817152), (4, 4096)]⟩,
  ⟨4,96,[(1, 34150446240), (2, 1186880), (4, 1280)]⟩,
  ⟨4,224,[(1, 34150829760), (2, 420320), (4, 320)]⟩,
  ⟨4,220,[(1, 34150829760), (2, 420320), (4, 320)]⟩,
  ⟨6,8,[(1, 22767306874), (2, 102364), (3, 5814), (6, 36)]⟩,
  ⟨6,66,[(1, 22767296474), (2, 123164), (3, 5778), (6, 108)]⟩,
  ⟨6,32,[(1, 22767173310), (2, 369492), (3, 5778), (6, 108)]⟩,
  ⟨8,16,[(1, 17075197776), (2, 643568), (4, 1744), (8, 32)]⟩,
  ⟨8,16,[(1, 17074881280), (2, 1275168), (4, 4512), (8, 64)]⟩,
  ⟨8,16,[(1, 17075105984), (2, 826864), (4, 2320), (8, 32)]⟩,
  ⟨8,70,[(1, 17074723680), (2, 1589792), (4, 5664), (8, 64)]⟩,
  ⟨8,16,[(1, 17075131040), (2, 776288), (4, 3232), (8, 64)]⟩,
  ⟨8,16,[(1, 17074814544), (2, 1409280), (4, 3232), (8, 64)]⟩,
  ⟨8,16,[(1, 17075223120), (2, 592128), (4, 3232), (8, 64)]⟩,
  ⟨12,4,[(1, 11383267200), (2, 817152), (3, 11648), (4, 1360), (12, 16)]⟩,
  ⟨12,4,[(1, 11383530430), (2, 297039), (3, 2856), (4, 314), (6, 117), (12, 6)]⟩,
  ⟨16,28,[(1, 8537303272), (2, 911000), (4, 4828), (8, 164), (16, 8)]⟩,
  ⟨24,2,[(1, 5691572636), (2, 529896), (3, 5772), (4, 1886), (6, 104), (8, 20), (12, 6), (24, 4)]⟩,
  ⟨48,4,[(1, 2845727782), (2, 380990), (3, 2854), (4, 2936), (6, 114), (8, 141), (12, 6), (16, 6), (24, 3), (48, 2)]⟩]

def width (b : Product) (minOrder : Nat) :=
  (b.columns.map fun x => if minOrder ≤ x.1 then x.2 else 0).sum

def mass (b : Product) :=
  (b.columns.map fun x => (b.order / x.1) * x.2).sum

def total (k : Nat) := (products.map fun b => b.bases * width b k).sum

set_option maxRecDepth 8192 in
set_option maxHeartbeats 10000000 in
theorem counts :
    products.length = 31 ∧
    (products.map Product.bases).sum = 4790107248 ∧
    products.all (fun b => mass b == 369600 * 369600) = true ∧
    total 1 = 654336112126691174304 ∧
    (products.map fun b => b.bases * (48 / b.order) * mass b).sum =
      31408133379194880000000 ∧
    (products.filter fun b => width b 4 > 0).length = 24 ∧
    ((products.filter fun b => width b 4 > 0).map Product.bases).sum = 1690 ∧
    (products.map fun b => width b 4).sum = 51589 ∧
    total 4 = 3186388 ∧ total 6 = 27200 ∧
    total 1 * 99998 < 100000 * (4789926624 * 136604160000) := by decide +kernel

#print axioms productUnique
#print axioms productCover
#print axioms filter
#print axioms counts

/-- Input rows give full stabilizer order, a bit for each source, and
the number of orbits with exactly that evidence mask. The native check
binds the masks to the individual states. -/
def evidence : List (Nat × Nat × Nat) := [
  (4,1,21300), (4,4,15), (4,8,55), (4,16,6), (4,32,125), (4,48,50),
  (6,1,143), (6,3,15), (6,8,3), (6,32,233), (6,34,694), (6,36,1),
  (6,38,4), (6,42,8), (6,48,12), (6,50,7), (8,1,14796), (12,1,124),
  (16,1,248), (24,1,20), (48,1,8)]

def credit (f : Nat → Nat → Nat) :=
  (evidence.map fun x => f x.1 x.2.1 * x.2.2).sum

set_option maxRecDepth 8192 in
set_option maxHeartbeats 10000000 in
theorem inventory :
    credit (fun _ _ => 1) = 37867 ∧
    credit (fun h _ => 48/h) = 357636 ∧
    credit (fun _ m => m % 2) = 36654 ∧
    total 4 - credit (fun _ _ => 1) = 3148521 ∧
    total 6 - credit (fun h _ => if h ≥ 6 then 1 else 0) = 10884 ∧
    121237344 + credit (fun _ m => 1 - m%2) = 121238557 ∧
    5815157760 + credit (fun h m => (48/h) * (1 - m%2)) = 5815168468 := by decide +kernel

#print axioms inventory
end Fto.Lower.GlobalCheckerPanels
