"""Generate/check concrete Lean action tables used by the seven-body schedule."""
import argparse
import gzip
from pathlib import Path
from model import group_actions

HERE=Path(__file__).resolve().parent

def source(provenance,export):
    actions=group_actions();native={v:i for i,v in enumerate(actions)}
    mapping={}
    for line in export.read_text().splitlines():
        r,c,p,q=line.split()
        mapping[native[bytes(map(int,p.split(','))),bytes(map(int,q.split(',')))]]=(int(r),int(c))
    with gzip.open(provenance,'rt') as f:
        used=sorted({int(l.split()[-1]) for l in f})
    rows=[]
    for g in used:
        p,c=actions[g];r,k=mapping[g]
        pi=int.from_bytes(p,'little');ci=int.from_bytes(c,'little')
        rows.append(f'  ⟨{g}, {r}, {k}, 0x{pi:x}, 0x{ci:x}⟩')
    return '''import Fto.Symmetry

/-! Concrete native action tables used by the seven-body schedule.
The kernel checks every site and colour against the proved symmetry action. -/
namespace Fto.Lower.SevenNativeSymmetry
open Fto
set_option maxRecDepth 8192
set_option maxHeartbeats 1000000000

structure Entry where
  nativeId : Nat
  rotation : Nat
  relabel : Nat
  sites : Nat
  colours : Nat

def rows : Array Entry := #[
''' + ',\n'.join(rows) + '''
]

def row (i : Fin '''+str(len(rows))+''') : Entry := rows.getD i.val ⟨0,0,0,0,0⟩
def action (i : Fin '''+str(len(rows))+''') : Symmetry.Index :=
  (Fin.ofNat 12 (row i).rotation, Fin.ofNat 48 (row i).relabel)

theorem tables : ∀ i : Fin '''+str(len(rows))+''', ∀ p : Site,
    (Symmetry.pos (action i) p).val = readSite (row i).sites p ∧
    Symmetry.col (action i) p.val = readSite (row i).colours p := by
  decide +kernel

end Fto.Lower.SevenNativeSymmetry
#print axioms Fto.Lower.SevenNativeSymmetry.tables
'''

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('provenance','export','output'):p.add_argument(n,type=Path)
    p.add_argument('--check',action='store_true')
    a=p.parse_args();s=source(a.provenance,a.export)
    if a.check:
        if a.output.read_text()!=s:raise ValueError('generated source mismatch')
    else:
        with a.output.open('x') as f:f.write(s)
