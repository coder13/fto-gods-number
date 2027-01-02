import Fto.Lower.MixedPrefix

/-! A symbolic length and coverage proof. The lists are specifications
of loops. Their lengths count attempts, with no claim of distinct states.
The proof evaluates only local block choices and a scalar recurrence. -/
namespace Fto.Lower.MixedCount
open MixedPrefix

def options (a : Block) (k : Nat) :=
  (List.finRange 32).filter fun b => decide (axis a ≠ axis b ∧ (MixedPrefix.block b).length = k)

def branch (a : Block) (k : Nat) (f : Block → List (List Move)) :=
  (options a k).flatMap fun b => (f b).map (MixedPrefix.block b ++ ·)

def tails : Nat → Block → List (List Move)
  | 0 => fun _ => [[]]
  | 1 => fun a => branch a 1 (tails 0)
  | n+2 => fun a => branch a 1 (tails (n+1)) ++ branch a 2 (tails n)

def ways : Nat → Nat
  | 0 => 1
  | 1 => 12
  | n+2 => 12 * ways (n+1) + 12 * ways n

def pairWords (d : Nat) (p : Block × Block) : List (List Move) :=
  let u := MixedPrefix.block p.1 ++ MixedPrefix.block p.2
  if u.length ≤ d then (tails (d-u.length) p.2).map (u ++ ·) else []

def entries (d : Nat) : List (List Move) := starts.flatMap (pairWords d)
def range3to12 : List (List Move) := [3,4,5,6,7,8,9,10,11,12].flatMap entries

private theorem branchMem {a b : Block} {k : Nat} {f : Block → List (List Move)}
    {w : List Move} (diff : axis a ≠ axis b) (len : (MixedPrefix.block b).length = k) (e : w ∈ f b) :
    MixedPrefix.block b ++ w ∈ branch a k f :=
  List.mem_flatMap.mpr ⟨b,List.mem_filter.mpr ⟨List.mem_finRange _,decide_eq_true ⟨diff,len⟩⟩,
    List.mem_map.mpr ⟨_,e,rfl⟩⟩

private theorem tailsMem {a : Block} {bs : List Block} (h : off a bs) :
    spell bs ∈ tails (spell bs).length a := by
  induction bs generalizing a with
  | nil => exact List.mem_cons_self
  | cons b bs ih =>
    rw [off] at h
    rw [spell,List.length_append,Nat.add_comm]
    have hit := ih h.2
    have bound := (by decide +kernel : ∀ b, (MixedPrefix.block b).length = 1 ∨ (MixedPrefix.block b).length = 2) b
    rcases bound with len|len
    · rw [len]
      cases e : (spell bs).length with
      | zero =>
        rw [e] at hit
        exact branchMem h.1 len (f := tails 0) hit
      | succ n =>
        rw [e] at hit
        exact List.mem_append_left _ (branchMem h.1 len (f := tails (n+1)) hit)
    · rw [len,tails]
      exact List.mem_append_right _ (branchMem h.1 len (f := tails (spell bs).length) hit)

theorem mem {w : List Move} (hw : Retain w) : w ∈ entries w.length := by
  obtain ⟨a,b,bs,ab,h,rfl⟩ := hw
  refine List.mem_flatMap.mpr ⟨(a,b),ab,?_⟩
  simp only [pairWords,spell,← List.append_assoc,List.length_append,
    Nat.le_add_right,↓reduceIte,Nat.add_sub_cancel_left]
  exact List.mem_map.mpr ⟨_,tailsMem h,rfl⟩

theorem memRange {w : List Move} (hw : Retain w) (lo : 3 ≤ w.length) (hi : w.length ≤ 12) :
    w ∈ range3to12 := by
  refine List.mem_flatMap.mpr ⟨w.length,?_,mem hw⟩
  simp only [List.mem_cons,List.not_mem_nil]
  omega

private theorem flatLength {f : Block → List (List Move)} {n : Nat}
    (h : ∀ b, (f b).length = n) (xs : List Block) :
    (xs.flatMap fun b => (f b).map (MixedPrefix.block b ++ ·)).length = xs.length*n := by
  induction xs with
  | nil => simp
  | cons b xs ih =>
    rw [List.flatMap_cons,List.length_append,List.length_map,h,ih,List.length_cons,Nat.succ_mul,Nat.add_comm]

set_option maxHeartbeats 8000000 in
private theorem counts : ∀ a, (options a 1).length = 12 ∧ (options a 2).length = 12 := by
  decide +kernel

theorem tailsLength : ∀ n a, (tails n a).length = ways n
  | 0, _ => rfl
  | 1, a => by
    change (branch a 1 (tails 0)).length = ways 1
    rw [branch,flatLength (tailsLength 0),(counts a).1]
    rfl
  | n+2, a => by
    rw [tails,List.length_append,branch,branch,flatLength (tailsLength (n+1)),
      flatLength (tailsLength n),(counts a).1,(counts a).2,ways]

def total (d : Nat) := (starts.map fun p =>
  let k := (MixedPrefix.block p.1 ++ MixedPrefix.block p.2).length
  if k ≤ d then ways (d-k) else 0).sum

theorem length (d : Nat) : (entries d).length = total d := by
  rw [entries,List.length_flatMap,total]
  apply congrArg List.sum
  apply congrArg (fun f => starts.map f)
  funext p
  simp only [pairWords]
  split
  · rw [List.length_map,tailsLength]
  · rfl

theorem size8 : (entries 8).length = 20277216 := by rw [length]; decide +kernel
theorem size11 : (entries 11).length = 43815002112 := by rw [length]; decide +kernel
theorem sizeRange : range3to12.length = 613937481278 := by
  rw [range3to12,List.length_flatMap]
  simp only [length]
  decide +kernel

#print axioms memRange
#print axioms sizeRange
end Fto.Lower.MixedCount
