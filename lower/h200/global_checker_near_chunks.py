"""Generate bounded exact-label checks for the remaining 4117 openings."""
from global_checker_near_rectangle import generate,ROOT,signature,play,solved,trits,require
rows=generate()
bank=sorted(set(x[:3] for x in rows))
require(len(bank)==104 and len(rows)==4629,'input size')
def label(x):return signature(play(solved,list(x[:3])+trits(x[3])))
def body(xs):
    return '[\n  '+',\n  '.join(','.join(xs[j:j+8]) for j in range(0,len(xs),8))+']'
header='''import Fto.Lower.NearRectangleUnion
namespace Fto.Lower.NearRectangle.Expanded
set_option maxRecDepth 50000
set_option maxHeartbeats 5000000
abbrev Code := Fin 104 × Algebra.Edge
'''
chunks=[]
for i,start in enumerate(range(512,len(rows),384)):
    batch=rows[start:start+384]
    codes=body([f'⟨{bank.index(x[:3])},{x[3]}⟩' for x in batch])
    keys=body([str(label(x)) for x in batch])
    chunks.append(f'''def batch{i} : List Code := {codes}
def keys{i} : List Nat := {keys}
theorem audit{i} : (batch{i}.map build).map label = keys{i} := by
  exact of_decide_eq_true (by decide +kernel)
''')
end='end Fto.Lower.NearRectangle.Expanded\n'
out=ROOT/'lean/Fto/Lower/NearChunks.lean'
if __name__=='__main__':
    # Always emit the full certificate.
    k=len(chunks)
    out.write_text(header+'\n'.join(chunks[:k])+f'#print axioms audit{k-1}\n'+end)

def aggregate():
    n=len(chunks)
    bs=' ++ '.join(f'batch{i}' for i in range(n))
    ks=' ++ '.join(f'keys{i}' for i in range(n))
    audits=','.join(f'audit{i}' for i in range(n))
    return f'''def extra := ({bs}).map build
def labels := {ks}

theorem checked : extra.map label = labels := by
  simp only [extra,labels,List.map_append,{audits}]

theorem validExtra : ∀ i ∈ extra, valid i := by
  have allValid : ∀ k : Fin 104, valid (bank[k.val]!) := by decide +kernel
  intro i hi
  obtain ⟨k,_,rfl⟩ := List.mem_map.mp hi
  exact allValid k.1

theorem distinctExtra : (old ++ (fresh ++ extra.map label)).Nodup := by
  rw [checked]
  apply (perm 7100 old (fresh ++ labels)).nodup_iff.mp
  apply (CheckerRectangle.strict _ ?_).imp (fun e => Nat.ne_of_lt e)
  decide +kernel

theorem extraResult : RegionMass.HasMass (area extra) {4117*11519*933088} ∧
    RegionMass.Sound (area extra) 23 := by
  have h := compile extra validExtra (List.nodup_append.mp (List.nodup_append.mp distinctExtra).2.1).2.1
  rw [show extra.length = 4117 by decide +kernel] at h
  exact h

#print axioms extraResult
'''

if __name__=="__main__":
    out.with_name('NearExpanded.lean').write_text(header.replace('NearRectangleUnion','NearChunks').split('abbrev Code')[0]+aggregate()+end)
