from pathlib import Path
import gzip
d=Path(__file__).resolve().parent
archive=[l for l in gzip.decompress((d/'prefix1053-heads.tsv.gz').read_bytes()).decode().splitlines()
         if l.split()[:2]==['12','1002330']]
assert archive == (d/'pilot-heads.tsv').read_text().splitlines() and len(archive)==13
assert archive[0].split()[2:] == ['7','09bcfa976aebd']
idx=[23,4,3,9,10,17,15,12,31,29,24,20,18,26,28,19,1,2,11,22,6,21,14,13,16,5,7,8,27,25,0,30]
shift=dict(zip('3476bcfe',range(8)))
def ns(v):return '['+','.join(map(str,v))+']'
def mv(s):return ns(int(c,16) for c in s)
def sh(s):return ns(shift[c] for c in s)
rows=[l.split() for l in (d/'pilot-repairs.tsv').read_text().splitlines()]
src=[l.split() for l in (d/'shell.tsv').read_text().splitlines() if l.startswith('12918435 ')]
assert len(rows)==len(src)==32 and [r[0] for r in rows]==[r[1] for r in src]
table={i:(x,r,h,'' if tail=='-' else tail) for i,(x,r,h,tail) in zip(idx,rows)}
assert sorted(table)==list(range(32))
data=',\n  '.join('('+sh(x)+','+r+','+mv(h+tail)+')' for x,r,h,tail in (table[i] for i in range(32)))
(d.parent/'Prefix1053Pilot13.lean').write_text('''import MultiheadAny
namespace Fto.Construct23.Prefix1053Pilot13
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadAny
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000

def headWord : List Move := [0,9,11,12,15,10,9,7,6,10,14,11,13]
def a : State := run (frame 7) headWord
def table : List (List Shift × Fin 12 × List Move) := [
  '''+data+'''
]
theorem size : table.length = 32 := by decide +kernel
theorem checked : ∀ i : Fin 32,
    let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
    let z := table[i.val]'(by rw [size]; exact i.isLt)
    (∀ j : Tip, cWord z.1 j = Shell.perm p.1 j) ∧ eWord z.1 = p.2 ∧
    z.2.2.length ≤ 23 ∧
    (∀ j : Site, run a (z.1.map bmove) j = run (frame z.2.1) z.2.2 j) := by
  decide +kernel
theorem repairs_checked : repairs a :=
  from_table a table size (fun i =>
    ⟨funext (checked i).1, (checked i).2.1, (checked i).2.2.1,
      funext (checked i).2.2.2⟩)
theorem full_orbit (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a w) 23 :=
  covered 7 headWord (by decide) repairs_checked w hw
#print axioms full_orbit
end Fto.Construct23.Prefix1053Pilot13
''')
