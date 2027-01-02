"""Emit chunked kernel certificates for a sorted body-fixed corner bank."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('bank',type=Path);p.add_argument('output',type=Path)
a=p.parse_args()
rows=[(k,tuple(int(c,16) for c in w)) for k,w in
      (l.split('\t') for l in a.bank.read_text().splitlines())]
assert all(len(bytes.fromhex(k))==24 for k,w in rows)
assert len({k for k,w in rows})==len(rows) and rows==sorted(rows)
chunks=[rows[i:i+100] for i in range(0,len(rows),100)]
s='''import Fto.Model

/-! Chunked kernel certificates for the expanded body-fixed corner bank. -/
namespace Fto.Construct23.ExpandedCorners
set_option maxHeartbeats 0
set_option maxRecDepth 100000

def wordSrc : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (wordSrc w i)

theorem run_at (s : State) (w : List Move) (i : Site) :
    run s w i = s (wordSrc w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

def cornerCode (w : List Move) : Nat :=
  ((List.finRange 24).map fun i => (wordSrc w ⟨i.val, by omega⟩).val).foldl
    (fun a b => 32 * a + b) 0

def risingB : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: xs => (a < b) && risingB (b :: xs)

theorem rising_head {a : Nat} {xs : List Nat} (h : risingB (a :: xs) = true) :
    ∀ b ∈ xs, a < b := by
  induction xs generalizing a with
  | nil => simp
  | cons b xs ih =>
    have hh : a < b ∧ risingB (b :: xs) = true := by
      simpa [risingB, Bool.and_eq_true] using h
    intro c hc
    rcases List.mem_cons.mp hc with e | e
    · subst c; exact hh.1
    · exact Nat.lt_trans hh.1 (ih hh.2 c e)

theorem rising_pairwise (xs : List Nat) (h : risingB xs = true) :
    xs.Pairwise (· < ·) := by
  induction xs with
  | nil => exact List.Pairwise.nil
  | cons a xs ih =>
    apply List.Pairwise.cons (rising_head h)
    apply ih
    cases xs with
    | nil => rfl
    | cons b xs =>
      have hh : a < b ∧ risingB (b :: xs) = true := by
        simpa [risingB, Bool.and_eq_true] using h
      exact hh.2
'''
def code(k):
    n=0
    for b in bytes.fromhex(k): n=32*n+b
    return n
for i,chunk in enumerate(chunks):
    ws=['['+', '.join(map(str,w))+']' for k,w in chunk]
    s+=f'\ndef block{i} : List (List Move) := [\n  '+',\n  '.join(ws)+'\n]\n'
    s+=f'\ndef codes{i} : List Nat := ['+', '.join(str(code(k)) for k,w in chunk)+']\n'
    s+=f'''
theorem block{i}_ok : ∀ w ∈ block{i}, w.length ≤ 23 ∧
    ∀ j : Site, 24 ≤ j.val → wordSrc w j = j := by
  decide +kernel

theorem block{i}_codes : (block{i}.map cornerCode) = codes{i} := by
  decide +kernel
'''
n=len(chunks)
s+='\ndef blocks : List (List (List Move)) := ['+', '.join(f'block{i}' for i in range(n))+']\n'
s+='def codeBlocks : List (List Nat) := ['+', '.join(f'codes{i}' for i in range(n))+']\n'
s+='''
def words := blocks.flatten
def codes := codeBlocks.flatten

theorem fixed_and_short : ∀ w ∈ words, w.length ≤ 23 ∧
    ∀ i : Site, 24 ≤ i.val → wordSrc w i = i := by
  intro w hw
  obtain ⟨b,hb,hw⟩ := List.mem_flatten.mp hw
'''
s+='  simp only [blocks, List.mem_cons, List.not_mem_nil, or_false] at hb\n'
s+='  rcases hb with '+ ' | '.join(['rfl']*n)+'\n'
for i in range(n):s+=f'  · exact block{i}_ok w hw\n'
s+='''
theorem words_codes : words.map cornerCode = codes := by
  simp only [words, blocks, codes, codeBlocks, List.flatten_cons,
    List.flatten_nil, List.map_append, List.map_nil,
'''
s+='    '+', '.join(f'block{i}_codes' for i in range(n))+']\n'
s+='''
set_option maxHeartbeats 0 in
theorem codes_rising : risingB codes = true := by decide +kernel

theorem distinct_actions : (words.map cornerCode).Nodup := by
  rw [words_codes]
  exact (rising_pairwise _ codes_rising).imp (fun h => Nat.ne_of_lt h)

theorem body_fixed (s : State) (w : List Move) (h : w ∈ words)
    (i : Site) (hi : 24 ≤ i.val) : run s w i = s i := by
  rw [run_at, (fixed_and_short w h).2 i hi]

#print axioms distinct_actions
#print axioms body_fixed
end Fto.Construct23.ExpandedCorners
'''
a.output.write_text(s)
