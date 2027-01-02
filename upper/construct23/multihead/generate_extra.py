"""Generate sparse-shell certificates for the extra 13-turn heads.
The two length-14 cases require a different radius-nine complement certificate.
"""
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
heads=defaultdict(list); shells=defaultdict(list)
for line in (root/'extra.tsv').read_text().splitlines():
    cut,key,frame,h,other,delta=line.split()
    heads[cut,key].append((int(frame),h,other,delta))
for line in (root/'extra-shell.tsv').read_text().splitlines():
    cut,key,x,w,y=line.split()
    shells[cut,key].append((x,w,y))
indices=[23,4,3,9,10,17,15,12,31,29,24,20,18,26,28,19,1,2,11,22,6,21,14,13,16,5,7,8,27,25,0,30]
shift=dict(zip('3476bcfe',range(8)))
def nums(ns): return '['+','.join(map(str,ns))+']'
def moves(s): return nums(int(c,16) for c in s)
def shifts(s): return nums(shift[c] for c in s)
manifest=[]
for (cut,key), hs in heads.items():
    frame,h,_,_=hs[0]
    rows=shells[cut,key]
    if len(h)!=13:
        assert len(h)==14 and len(rows)==2489
        continue
    assert len(rows)==32 and all(z[0]==frame for z in hs)
    table=dict(zip(indices,rows))
    assert sorted(table)==list(range(32))
    assert all(len(w+y)<=23 for x,w,y in rows)
    name=f'ExtraHead{key}'
    data=',\n  '.join('('+shifts(table[i][0])+','+moves(table[i][1]+table[i][2])+')' for i in range(32))
    out=f'''import MultiheadBlocks
namespace Fto.Construct23.{name}
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
def a : State := run (frame {frame}) {moves(h)}
def table : List (List Shift × List Move) := [
  {data}
]
theorem table_size : table.length = 32 := by decide +kernel
theorem checked : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let xk := table[i.val]'(by rw [table_size]; exact i.isLt)
      (∀ j : Tip, cWord xk.1 j = Shell.perm p.1 j) ∧ eWord xk.1 = p.2 ∧
      xk.2.length ≤ 23 ∧
      (∀ j : Site, run a (xk.1.map bmove) j = run (frame {frame}) xk.2 j) := by
  decide +kernel
theorem repairs_checked : repairsFrom a {frame} :=
  from_table a {frame} table table_size (fun i =>
    ⟨funext (checked i).1, (checked i).2.1, (checked i).2.2.1,
      funext (checked i).2.2.2⟩)
theorem full_orbit (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a w) 23 :=
  coveredFrom {frame} {moves(h)} (by decide) repairs_checked w hw
#print axioms full_orbit
end Fto.Construct23.{name}
'''
    (root.parent/(name+'.lean')).write_text(out)
    manifest.append(f'{cut}\t{key}\t{name}.lean\t{frame}\t{len(h)}')
(root/'extra-manifest.tsv').write_text('cut\tkey\tfile\tframe\thead_length\n'+'\n'.join(manifest)+'\n')
print(f'Generated {len(manifest)} certificates')
