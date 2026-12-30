import Fto.Twin

namespace Fto.Physical.KeyBatch
open Sliced Algebra

/-- Decode a column of small indices in parallel. Invalid indices use
the fallback, so no external range condition is needed. -/
def selectAt {k : Nat} (n code : Nat) (x : Fin k → Nat) (fallback : Fin k) :
    List (Fin k) → Nat
  | [] => x fallback
  | j :: js => choose (x j) (selectAt n code x fallback js) (mask n code j.val)

def decodeAt {k : Nat} (v : Nat) (fallback : Fin k) : List (Fin k) → Fin k
  | [] => fallback
  | j :: js => if v = j.val then j else decodeAt v fallback js

theorem selected {k n i} (small : k ≤ 256) (hi : i < n) (code : Nat)
    (x : Fin k → Nat) (fallback : Fin k) (js : List (Fin k)) :
    byte (selectAt n code x fallback js) i = byte (x (decodeAt (byte code i) fallback js)) i := by
  induction js with
  | nil => rfl
  | cons j js ih =>
    rw [selectAt,byte_choose hi (by omega),decodeAt,ih]
    split <;> rfl

structure Triple where
  first : Twin
  frames : Nat
  pairs : List Nat
  marked : Nat
  code : Nat
  rotation : Nat
  swap : Nat
  flip : Nat

namespace Triple

def main (t : Triple) := t.first.main
def alt (t : Triple) : Page := { t.main with frames := t.frames, pairs := t.pairs }
def combined (t : Triple) : Twin := { t.first with marked := t.marked }

def ix (t : Triple) (i : Nat) : Fin 128 := decodeAt (byte t.code i) 0 (List.finRange 128)
def rot (t : Triple) (i : Nat) : Fin 24 := decodeAt (byte t.rotation i) 0 (List.finRange 24)
def swapped (t : Triple) (i : Nat) := byte t.swap i != 0
def flipped (t : Triple) (i : Nat) := byte t.flip i != 0

/-- Materialize twelve values once. The nested 24-way and 128-way
selectors otherwise recompute equivalent inputs under different indices. -/
def cache (f : Tip → Nat) (i : Tip) := (Array.ofFn f)[i.val]'(by simp [i.isLt])

theorem cacheEq (f : Tip → Nat) (i : Tip) : cache f i = f i := by
  simp [cache]

def rotate (t : Triple) (sy : Fin 24 → Tip → Tip) (s : Rows) (r : Fin 2) (j : Tip) :=
  selectAt t.main.count t.rotation
    (fun d => cache (fun z => s (tipSite (Fin.ofNat 3 r.val) z).val) (sy d j)) 0 (List.finRange 24)

def pair (t : Triple) (sy : Fin 24 → Tip → Tip) (r : Fin 2) (j : Tip) (rev : Bool) :=
  let x := t.rotate sy t.main.batch.start r j
  let y := t.rotate sy t.alt.batch.start r j
  if rev then choose y x (mask t.main.count t.swap 0)
  else choose x y (mask t.main.count t.swap 0)

def left (t : Triple) (sy : Fin 24 → Tip → Tip) (r : Fin 2) (j : Tip) :=
  choose (t.pair sy r j false) (t.pair sy r (Algebra.flip j) false)
    (mask t.main.count t.flip 0)

def right (t : Triple) (sy : Fin 24 → Tip → Tip) (rp : Fin 128 → Tip → Tip)
    (r : Fin 2) (j : Tip) :=
  selectAt t.main.count t.code (fun d => cache (fun z => t.pair sy r z true) (rp d j)) 0 (List.finRange 128)

def fresh (t : Triple) :=
  choose t.marked 0 (mask t.main.count t.first.marked 0)

def matchesAt (t : Triple) (sy : Fin 24 → Tip → Tip) (rp : Fin 128 → Tip → Tip) :=
  decide (∀ r j, choose 0 t.fresh
    (mask t.main.count (t.left sy r j ^^^ t.right sy rp r j) 0) = 0)

theorem reads {t : Triple} {i : Nat} (hi : i < t.main.count) (sy : Fin 24 → Tip → Tip)
    (r : Fin 2) (j : Tip) (rev : Bool) :
    byte (t.pair sy r j rev) i =
      (if t.swapped i != rev then lane t.alt.batch.start i else lane t.main.batch.start i)
        (tipSite (Fin.ofNat 3 r.val) (sy (t.rot i) j)) := by
  cases rev <;> by_cases e : byte t.swap i = 0 <;>
    simp [pair,rotate,byte_choose hi (by decide : 0 < 256),
      selected (by decide : 24 ≤ 256) hi,swapped,rot,lane,e,cacheEq]

theorem matchAt {t : Triple} {i : Nat} (hi : i < t.main.count)
    {sy : Fin 24 → Tip → Tip} {rp : Fin 128 → Tip → Tip}
    (h : t.matchesAt sy rp = true) (marked : byte t.marked i ≠ 0)
    (old : byte t.first.marked i = 0) (r : Fin 2) (j : Tip) :
    (if t.swapped i then lane t.alt.batch.start i else lane t.main.batch.start i)
      (tipSite (Fin.ofNat 3 r.val) (sy (t.rot i) (if t.flipped i then Algebra.flip j else j))) =
    (if t.swapped i then lane t.main.batch.start i else lane t.alt.batch.start i)
      (tipSite (Fin.ofNat 3 r.val) (sy (t.rot i) (rp (t.ix i) j))) := by
  have eq := congrArg (fun x => byte x i) (of_decide_eq_true h r j)
  rw [byte_choose hi (by decide),byte_xor,fresh,byte_choose hi (by decide),old,ite_eq_left rfl] at eq
  have same : byte (t.left sy r j) i = byte (t.right sy rp r j) i := by
    split at eq
    · rename_i e
      simpa [Nat.xor_assoc] using congrArg (fun x => x ^^^ byte (t.right sy rp r j) i) e
    · exact False.elim (marked (by simpa [byte] using eq))
  rw [left,byte_choose hi (by decide),right,selected (by decide) hi,cacheEq,reads hi,reads hi,reads hi] at same
  unfold ix
  cases e : t.swapped i <;> by_cases he : byte t.flip i = 0 <;> simpa [e,flipped,he] using same

end Triple
end Fto.Physical.KeyBatch
