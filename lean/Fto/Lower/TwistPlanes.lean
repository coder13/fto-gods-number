import Fto.Lower.Twist

/-!
Bit-parallel search. A plane has one bit per word. Each new move creates
a block of lanes by copying a single previous plane. An extra block
retains the old lanes so all shorter words are included as well.
The generated sources are checked against the 60-site model.
-/
namespace Fto.Lower.Twist.Planes
open Orbit

set_option maxHeartbeats 10000000

/-- Concatenate the low n bits of each row, first row least significant. -/
def pack (n : Nat) : List Nat → Nat
  | [] => 0
  | a :: l => (a &&& ((1 <<< n) - 1)) ||| (pack n l <<< n)

theorem packed_bit {n i : Nat} (hi : i < n) (l : List Nat) (j : Nat) (hj : j < l.length) :
    (pack n l).testBit (j*n+i) = l[j].testBit i := by
  induction l generalizing j with
  | nil => simp at hj
  | cons a l ih =>
    rw [pack,Nat.testBit_or,Nat.testBit_and,Nat.testBit_shiftLeft,
      Nat.shiftLeft_eq (a := 1),Nat.one_mul,Nat.testBit_two_pow_sub_one]
    cases j with
    | zero => simp [hi,Nat.not_le_of_gt hi]
    | succ j =>
      have big : n ≤ (j+1)*n+i := by rw [Nat.succ_mul]; omega
      have sub : (j+1)*n+i-n = j*n+i := by rw [Nat.succ_mul]; omega
      simp [big,Nat.not_lt.mpr big,sub,ih j (Nat.lt_of_succ_lt_succ hj)]

-- BEGIN SOURCES
def sources : Nat → List Nat
  | 0 => [20, 0, 16, 0, 22, 0, 18, 0, 13, 0, 9, 0, 11, 0, 15, 0, 0]
  | 1 => [21, 1, 17, 1, 23, 1, 19, 1, 14, 1, 10, 1, 8, 1, 12, 1, 1]
  | 2 => [22, 2, 18, 2, 20, 2, 16, 2, 15, 2, 11, 2, 9, 2, 13, 2, 2]
  | 3 => [23, 3, 19, 3, 21, 3, 17, 3, 12, 3, 8, 3, 10, 3, 14, 3, 3]
  | 4 => [4, 22, 4, 20, 4, 18, 4, 16, 4, 9, 4, 15, 4, 13, 4, 11, 4]
  | 5 => [5, 23, 5, 21, 5, 19, 5, 17, 5, 10, 5, 12, 5, 14, 5, 8, 5]
  | 6 => [6, 20, 6, 22, 6, 16, 6, 18, 6, 11, 6, 13, 6, 15, 6, 9, 6]
  | 7 => [7, 21, 7, 23, 7, 17, 7, 19, 7, 8, 7, 14, 7, 12, 7, 10, 7]
  | 8 => [8, 7, 3, 8, 1, 8, 8, 5, 8, 21, 19, 8, 23, 8, 8, 17, 8]
  | 9 => [9, 4, 0, 9, 2, 9, 9, 6, 9, 22, 16, 9, 20, 9, 9, 18, 9]
  | 10 => [10, 5, 1, 10, 3, 10, 10, 7, 10, 23, 17, 10, 21, 10, 10, 19, 10]
  | 11 => [11, 6, 2, 11, 0, 11, 11, 4, 11, 20, 18, 11, 22, 11, 11, 16, 11]
  | 12 => [3, 12, 12, 5, 12, 7, 1, 12, 23, 12, 12, 21, 12, 17, 19, 12, 12]
  | 13 => [0, 13, 13, 6, 13, 4, 2, 13, 20, 13, 13, 22, 13, 18, 16, 13, 13]
  | 14 => [1, 14, 14, 7, 14, 5, 3, 14, 21, 14, 14, 23, 14, 19, 17, 14, 14]
  | 15 => [2, 15, 15, 4, 15, 6, 0, 15, 22, 15, 15, 20, 15, 16, 18, 15, 15]
  | 16 => [16, 16, 9, 16, 16, 15, 13, 11, 16, 16, 0, 16, 16, 6, 2, 4, 16]
  | 17 => [17, 17, 10, 17, 17, 12, 14, 8, 17, 17, 1, 17, 17, 7, 3, 5, 17]
  | 18 => [18, 18, 11, 18, 18, 13, 15, 9, 18, 18, 2, 18, 18, 4, 0, 6, 18]
  | 19 => [19, 19, 8, 19, 19, 14, 12, 10, 19, 19, 3, 19, 19, 5, 1, 7, 19]
  | 20 => [13, 11, 20, 15, 9, 20, 20, 20, 0, 6, 20, 4, 2, 20, 20, 20, 20]
  | 21 => [14, 8, 21, 12, 10, 21, 21, 21, 1, 7, 21, 5, 3, 21, 21, 21, 21]
  | 22 => [15, 9, 22, 13, 11, 22, 22, 22, 2, 4, 22, 6, 0, 22, 22, 22, 22]
  | 23 => [12, 10, 23, 14, 8, 23, 23, 23, 3, 5, 23, 7, 1, 23, 23, 23, 23]
  | 24 => [24, 24, 26, 24, 27, 24, 24, 24, 24, 24, 32, 24, 33, 24, 24, 24, 24]
  | 25 => [27, 25, 25, 25, 25, 25, 26, 25, 35, 25, 25, 25, 25, 25, 34, 25, 25]
  | 26 => [26, 26, 32, 26, 26, 26, 34, 26, 26, 26, 24, 26, 26, 26, 25, 26, 26]
  | 27 => [35, 27, 27, 27, 33, 27, 27, 27, 25, 27, 27, 27, 24, 27, 27, 27, 27]
  | 28 => [28, 31, 28, 28, 28, 28, 28, 30, 28, 33, 28, 28, 28, 28, 28, 32, 28]
  | 29 => [29, 29, 29, 31, 29, 30, 29, 29, 29, 29, 29, 35, 29, 34, 29, 29, 29]
  | 30 => [30, 30, 30, 30, 30, 34, 30, 32, 30, 30, 30, 30, 30, 29, 30, 28, 30]
  | 31 => [31, 33, 31, 35, 31, 31, 31, 31, 31, 28, 31, 29, 31, 31, 31, 31, 31]
  | 32 => [32, 32, 24, 32, 32, 32, 32, 28, 32, 32, 26, 32, 32, 32, 32, 30, 32]
  | 33 => [33, 28, 33, 33, 24, 33, 33, 33, 33, 31, 33, 33, 27, 33, 33, 33, 33]
  | 34 => [34, 34, 34, 34, 34, 29, 25, 34, 34, 34, 34, 34, 34, 30, 26, 34, 34]
  | 35 => [25, 35, 35, 29, 35, 35, 35, 35, 27, 35, 35, 31, 35, 35, 35, 35, 35]
  | 36 => [38, 36, 36, 36, 41, 36, 44, 36, 37, 36, 36, 36, 43, 36, 52, 36, 36]
  | 37 => [36, 37, 37, 51, 37, 37, 42, 37, 38, 37, 37, 41, 37, 37, 53, 37, 37]
  | 38 => [37, 38, 38, 52, 40, 38, 38, 38, 36, 38, 38, 39, 42, 38, 38, 38, 38]
  | 39 => [39, 41, 39, 38, 39, 39, 39, 53, 39, 40, 39, 52, 39, 39, 39, 43, 39]
  | 40 => [40, 39, 40, 40, 42, 40, 40, 51, 40, 41, 40, 40, 38, 40, 40, 44, 40]
  | 41 => [41, 40, 41, 37, 43, 41, 41, 41, 41, 39, 41, 51, 36, 41, 41, 41, 41]
  | 42 => [42, 42, 44, 42, 38, 42, 53, 42, 42, 42, 43, 42, 40, 42, 37, 42, 42]
  | 43 => [43, 43, 42, 43, 36, 43, 43, 39, 43, 43, 44, 43, 41, 43, 43, 53, 43]
  | 44 => [44, 44, 43, 44, 44, 44, 52, 40, 44, 44, 42, 44, 44, 44, 36, 51, 44]
  | 45 => [45, 50, 45, 47, 45, 59, 45, 45, 45, 58, 45, 46, 45, 55, 45, 45, 45]
  | 46 => [54, 46, 46, 45, 46, 57, 46, 46, 50, 46, 46, 47, 46, 56, 46, 46, 46]
  | 47 => [55, 49, 47, 46, 47, 47, 47, 47, 48, 57, 47, 45, 47, 47, 47, 47, 47]
  | 48 => [47, 48, 56, 48, 50, 48, 48, 48, 55, 48, 58, 48, 49, 48, 48, 48, 48]
  | 49 => [49, 57, 54, 49, 48, 49, 49, 49, 49, 47, 59, 49, 50, 49, 49, 49, 49]
  | 50 => [46, 58, 50, 50, 49, 50, 50, 50, 54, 45, 50, 50, 48, 50, 50, 50, 50]
  | 51 => [51, 51, 51, 41, 51, 53, 51, 44, 51, 51, 51, 37, 51, 52, 51, 40, 51]
  | 52 => [52, 52, 52, 39, 52, 51, 36, 52, 52, 52, 52, 38, 52, 53, 44, 52, 52]
  | 53 => [53, 53, 53, 53, 53, 52, 37, 43, 53, 53, 53, 53, 53, 51, 42, 39, 53]
  | 54 => [50, 54, 59, 54, 54, 54, 56, 54, 46, 54, 49, 54, 54, 54, 55, 54, 54]
  | 55 => [48, 55, 55, 55, 55, 45, 54, 55, 47, 55, 55, 55, 55, 59, 56, 55, 55]
  | 56 => [56, 56, 58, 56, 56, 46, 55, 56, 56, 56, 48, 56, 56, 57, 54, 56, 56]
  | 57 => [57, 47, 57, 57, 57, 56, 57, 59, 57, 49, 57, 57, 57, 46, 57, 58, 57]
  | 58 => [58, 45, 48, 58, 58, 58, 58, 57, 58, 50, 56, 58, 58, 58, 58, 59, 58]
  | 59 => [59, 59, 49, 59, 59, 55, 59, 58, 59, 59, 54, 59, 59, 45, 59, 57, 59]
  | _ => []
-- END SOURCES

private theorem sizes : ∀ p : Site, (sources p.val).length = 17 := by decide +kernel
private theorem native : ∀ p : Site, ∀ m : Move,
    (sources p.val)[m.val]? = some (src m p).val := by decide +kernel
private theorem skip : ∀ p : Site, (sources p.val)[16]? = some p.val := by decide +kernel

/-- Input planes indexed first by label bit, then by sticker position. -/
abbrev Planes := Nat → Nat → Nat

def Has (q : Planes) (n : Nat) (x : State) :=
  ∃ i, i < n ∧ ∀ (b : Nat) (p : Site), (q b p.val).testBit i = (x p).testBit b

def next (n : Nat) (q : Planes) : Planes := fun b p =>
  pack n ((sources p).map (q b))

private theorem child {n q x} (h : Has q n x) (a : Fin 17)
    (f : Site → Site) (ok : ∀ p, (sources p.val)[a.val]? = some (f p).val) :
    Has (next n q) (17*n) (x ∘ f) := by
  obtain ⟨i,hi,he⟩ := h
  refine ⟨a.val*n+i,?_,?_⟩
  · have l := Nat.mul_le_mul_right n a.isLt
    rw [Nat.succ_mul] at l
    omega
  intro b p
  have l : a.val < (sources p.val).length := by rw [sizes]; exact a.isLt
  have eq := ok p
  rw [List.getElem?_eq_getElem l,Option.some.injEq] at eq
  rw [next,packed_bit hi _ _ (by rw [List.length_map]; exact l),List.getElem_map,eq]
  exact he b (f p)

def width (n : Nat) : Nat → Nat
  | 0 => n
  | d+1 => 17 * width n d

def expand (n : Nat) (q : Planes) : Nat → Planes
  | 0 => q
  | d+1 => next (width n d) (expand n q d)

theorem covers {n q x} (h : Has q n x) {d : Nat} {w : List Move} (l : w.length ≤ d) :
    Has (expand n q d) (width n d) (run x w) := by
  induction d generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero l)
    subst w
    exact h
  | succ d ih =>
    rw [expand,width]
    cases e : w.reverse with
    | nil =>
      have : w = [] := by simpa using congrArg List.reverse e
      subst w
      exact child (ih (w := []) (Nat.zero_le d)) 16 id skip
    | cons m v =>
      have hw : w = v.reverse ++ [m] := by simpa using congrArg List.reverse e
      rw [hw,run_append]
      rw [hw,List.length_append,List.length_singleton] at l
      exact child (ih (Nat.le_of_succ_le_succ l)) ⟨m.val,by omega⟩ (src m) (fun p => native p m)


def seedRows (xs : List State) : Planes := fun b p =>
  pack 1 (xs.map fun x => ((x (Fin.ofNat 60 p)).testBit b).toNat)

theorem seed_has {x : State} {xs : List State} (h : x ∈ xs) :
    Has (seedRows xs) xs.length x := by
  obtain ⟨j,hj,rfl⟩ := List.mem_iff_getElem.mp h
  refine ⟨j,hj,?_⟩
  intro b p
  have e : Fin.ofNat 60 p.val = p := Fin.ext (Nat.mod_eq_of_lt p.isLt)
  unfold seedRows
  conv => lhs; arg 2; rw [show j = j*1+0 from by simp]
  rw [packed_bit (i := 0) (by decide) _ _ (by rw [List.length_map]; exact hj),List.getElem_map,e]
  cases (xs[j] p).testBit b <;> decide

inductive Test where
  | no
  | yes
  | ask (b : Nat) (p : Site) (t f : Test)

def Test.eval (x : State) : Test → Bool
  | .no => false
  | .yes => true
  | .ask b p t f => if (x p).testBit b then t.eval x else f.eval x

def ones (n : Nat) := (1 <<< n) - 1

def Test.batch (q : Planes) (n : Nat) : Test → Nat
  | .no => 0
  | .yes => ones n
  | .ask b p t f =>
    let y := t.batch q n
    let z := f.batch q n
    z ^^^ ((y ^^^ z) &&& q b p.val)

theorem classified {q n x} (h : Has q n x) (t : Test) (accept : Bool)
    (check : t.batch q n = if accept then ones n else 0) :
    t.eval x = accept := by
  obtain ⟨i,hi,he⟩ := h
  have o : (ones n).testBit i = true := by
    simp [ones,Nat.shiftLeft_eq,Nat.testBit_two_pow_sub_one,hi]
  have bit : ∀ a : Test, (a.batch q n).testBit i = a.eval x := by
    intro a
    induction a with
    | no => simp [Test.batch,Test.eval]
    | yes => exact o
    | ask b p t f ih jh =>
      simp only [Test.batch,Test.eval,Nat.testBit_xor,Nat.testBit_and,ih,jh,he]
      cases (x p).testBit b <;> cases t.eval x <;> cases f.eval x <;> decide
  rw [← bit,check]
  cases accept <;> simp [o]

def roots := (List.finRange 12).map frame
def starts := ([1,3,7,9,11,15] : List Move).map (step (step target 0))

def verdict (t : Test) (xs : List State) (d : Nat) :=
  t.batch (expand xs.length (seedRows xs) d) (width xs.length d)

/-- A batch can be split into separate kernel reductions to cap peak memory. -/
def Check (t : Test) (d : Nat) (result : Bool) (xs : List State) :=
  ∀ x ∈ xs, ∀ w : List Move, w.length ≤ d → t.eval (run x w) = result

theorem check_batch {t : Test} {d : Nat} {result : Bool} {xs : List State}
    (h : verdict t xs d = if result then ones (width xs.length d) else 0) :
    Check t d result xs :=
  fun _ hx _ l => classified (covers (seed_has hx) l) t result h

theorem combine {t : Test} {d : Nat} {r : Bool} {xs ys : List State}
    (a : Check t d r xs) (b : Check t d r ys) : Check t d r (xs ++ ys) := by
  intro x hx
  exact (List.mem_append.mp hx).elim (a x) (b x)

/-- General meet-in-the-middle pruning lemma. The left batch may contain
any targets or descendants, with no symmetry or legality requirements. -/
theorem separate {t : Test} {a b : Nat} {xs : List State}
    (safe : Check t b true roots) (miss : Check t a false xs)
    {x : State} (hx : x ∈ xs) : ¬ within x (a+b) := by
  rintro ⟨w,l,r,g⟩
  have left := miss x hx (w.take a) (by rw [List.length_take]; omega)
  have hr : frame r ∈ roots := List.mem_map.mpr ⟨_,List.mem_finRange r,rfl⟩
  have right := safe _ hr (undo (w.drop a)) (by rw [undo_length,List.length_drop]; omega)
  have cut : run x (w.take a) = run (frame r) (undo (w.drop a)) := by
    apply (run_eq _ _ _).mp
    rw [← run_append,List.take_append_drop]
    exact g
  rw [cut] at left
  exact Bool.false_ne_true (left.symm.trans right)

theorem exclude_batches {t : Test} {a b : Nat}
    (safe : Check t b true roots) (miss : Check t a false starts) :
    ¬ within target (a+b+2) := by
  intro h
  obtain ⟨m,hm,g⟩ := (six (a+b)).mp h
  exact separate safe miss (List.mem_map.mpr ⟨m,hm,rfl⟩) g

#print axioms separate
#print axioms exclude_batches
end Fto.Lower.Twist.Planes
