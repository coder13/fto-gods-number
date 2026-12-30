import Fto.NineIndex.Data
import Fto.NineBuckets.Rows

namespace Fto.NineBuckets
open SmallNine PairOrbit Algebra

def code (e : Vector4) : Nat :=
  (e 0).val + 3*(e 1).val + 9*(e 2).val + 27*(e 3).val

def start (a : Fin 335) (j : Nat) : Nat :=
  ((row a.val).1 >>> (16*j)) % 65536

def count (a : Fin 335) (j : Nat) := start a (j+1) - start a j

def get (a : Fin 335) (i : Nat) : Entry 2489 :=
  let w := (row a.val).2 >>> (24*i)
  (Fin.ofNat 2489 ((w >>> 12) % 4096), Fin.ofNat 2489 (w % 4096))

def b (a : Fin 335) (e : Vector4) : List (Entry 2489) :=
  (List.range' (start a (code e)) (count a (code e))).map (get a)

def key (x : Entry 2489) := x.1.val * 4096 + x.2.val

def tips (p : Tip → Bool) :=
  p 0 && p 1 && p 2 && p 3 && p 4 && p 5 && p 6 && p 7 && p 8 && p 9 && p 10 && p 11

def trits (p : Fin 4 → Bool) := p 0 && p 1 && p 2 && p 3

def check (a : Fin 335) (e : Vector4) (i : Nat) :=
  let x := get a i
  (i == start a (code e) || decide (key (get a (i-1)) < key x)) &&
  tips (fun j => NineIndex.c x.1 j == Shell.perm (rep a) (NineIndex.c x.2 j)) &&
  trits (fun j => difference NineIndex.edge x j == e j)

def test (a : Fin 335) (e : Vector4) :=
  (List.range' (start a (code e)) (count a (code e))).all (check a e)

private theorem tips_ok (p : Tip → Bool) (h : tips p = true) : ∀ j, p j = true := by
  simp only [tips,Bool.and_eq_true] at h
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero, and_true]
  exact ⟨h.1.1.1.1.1.1.1.1.1.1.1,h.1.1.1.1.1.1.1.1.1.1.2,h.1.1.1.1.1.1.1.1.1.2,
    h.1.1.1.1.1.1.1.1.2,h.1.1.1.1.1.1.1.2,h.1.1.1.1.1.1.2,h.1.1.1.1.1.2,
    h.1.1.1.1.2,h.1.1.1.2,h.1.1.2,h.1.2,h.2⟩

private theorem trits_ok (p : Fin 4 → Bool) (h : trits p = true) : ∀ j, p j = true := by
  simp only [trits,Bool.and_eq_true] at h
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero, and_true]
  exact ⟨h.1.1.1,h.1.1.2,h.1.2,h.2⟩

private theorem vec (e : Vector4) : Algebra.offset (Fin.ofNat 81 (code e)) = e := by
  have h : ∀ a b c d : Trit,
      ∀ i : Fin 4, Algebra.offset (Fin.ofNat 81 (a.val+3*b.val+9*c.val+27*d.val)) i =
        (if i = 0 then a else if i = 1 then b else if i = 2 then c else d) := by
    decide +kernel
  funext i
  refine (h (e 0) (e 1) (e 2) (e 3) i).trans ?_
  repeat' split
  all_goals congr 1 <;> omega

theorem mem_edges (e : Vector4) : e ∈ edges :=
  List.mem_map.mpr ⟨_,List.mem_finRange _,vec e⟩

theorem nodup_edges : edges.Nodup := by
  have h : ∀ j, code (Algebra.offset j) = j.val := by decide +kernel
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_map.mpr
  apply List.Pairwise.imp _ (List.nodup_iff_pairwise_ne.mp (List.nodup_finRange 81))
  intro i j ne eq
  exact ne (Fin.ext ((h i).symm.trans ((congrArg code eq).trans (h j))))

def Good (a : Fin 335) :=
  (∀ e, (b a e).Nodup ∧ ∀ x ∈ b a e,
    Matches NineIndex.c (Shell.perm (rep a)) x ∧ difference NineIndex.edge x = e) ∧
  (edges.map fun e => (b a e).length).sum = len a

private theorem sorted (f : Nat → Nat) (s n : Nat)
    (h : ∀ j, s < j → j < s+n → f (j-1) < f j)
    {i j : Nat} (hi : s ≤ i) (hj : j < s+n) (lt : i < j) : f i < f j := by
  induction j with
  | zero => omega
  | succ j ih =>
    have hj' : f j < f (j+1) := h (j+1) (by omega) hj
    by_cases he : i = j
    · exact he.symm ▸ hj'
    exact Nat.lt_trans (ih (by omega) (by omega)) hj'

def sizes (a : Fin 335) := (edges.map fun e => count a (code e)).sum

theorem good {a : Fin 335} (hs : sizes a = len a) (ht : edges.all (test a) = true) :
    Good a := by
  refine ⟨?_,by simpa only [sizes,b,List.length_map,List.length_range'] using hs⟩
  intro e
  have H := List.all_eq_true.mp (show test a e = true from List.all_eq_true.mp ht e (mem_edges e))
  simp only [check,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq,decide_eq_true_eq] at H
  constructor
  · apply List.nodup_iff_pairwise_ne.mpr
    apply List.pairwise_map.mpr
    apply List.Pairwise.imp_of_mem _ (List.pairwise_lt_range' 1)
    intro i j hi hj lt eq
    have less := sorted (fun k => key (get a k)) (start a (code e)) (count a (code e))
      (fun k hk hk' => (H k (List.mem_range'_1.mpr ⟨Nat.le_of_lt hk,hk'⟩)).1.1.resolve_left
        (Nat.ne_of_gt hk)) (List.mem_range'_1.mp hi).1 (List.mem_range'_1.mp hj).2 lt
    exact (Nat.ne_of_lt less) (congrArg key eq)
  · intro x hx
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
    exact ⟨fun j => beq_iff_eq.mp (tips_ok _ (H i hi).1.2 j),
      funext fun j => beq_iff_eq.mp (trits_ok _ (H i hi).2 j)⟩


-- Split long rows into disjoint intervals of pair positions. The first
-- comparison in an interval still reads the preceding pair, if needed.
def part (a : Fin 335) (lo hi : Nat) :=
  edges.all fun e =>
    let s := start a (code e)
    let r := s + count a (code e)
    (List.range' (max s lo) (min r hi - max s lo)).all (check a e)

def Part (a : Fin 335) (lo hi : Nat) : Prop :=
  ∀ e i, i ∈ List.range' (start a (code e)) (count a (code e)) →
    lo ≤ i → i < hi → check a e i = true

theorem part_ok {a : Fin 335} {lo hi : Nat} (h : part a lo hi = true) : Part a lo hi := by
  intro e i hi' l r
  have t := List.all_eq_true.mp h e (mem_edges e)
  apply List.all_eq_true.mp t
  apply List.mem_range'_1.mpr
  have := List.mem_range'_1.mp hi'
  omega

theorem join {a : Fin 335} {lo mid hi : Nat} (l : Part a lo mid) (r : Part a mid hi) :
    Part a lo hi := by
  intro e i h u v
  by_cases t : i < mid
  · exact l e i h u t
  · exact r e i h (by omega) v

theorem whole {a : Fin 335} (h : Part a 0 65536) : edges.all (test a) = true := by
  apply List.all_eq_true.mpr
  intro e _
  apply List.all_eq_true.mpr
  intro i hi
  apply h e i hi (Nat.zero_le _)
  have := List.mem_range'_1.mp hi
  have bound (j : Nat) : start a j < 65536 := Nat.mod_lt _ (by decide)
  have := bound (code e)
  have := bound (code e + 1)
  unfold count at *
  omega

def Span (lo hi : Nat) : Prop := ∀ a : Fin 335, lo ≤ a.val → a.val < hi → Good a

theorem single {i : Nat} (h : Good (Fin.ofNat 335 i)) : Span i (i+1) := by
  intro a l r
  have he : a = Fin.ofNat 335 i := by
    rw [show i = a.val by omega]
    exact Fin.ext (Nat.mod_eq_of_lt a.isLt).symm
  exact he.symm ▸ h

theorem combine {lo mid hi : Nat} (l : Span lo mid) (r : Span mid hi) : Span lo hi := by
  intro a u v
  by_cases t : a.val < mid
  · exact l a u t
  · exact r a (by omega) v

end Fto.NineBuckets
