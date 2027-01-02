"""Choose a reverse-injective arrival first on each remaining signature."""
from global_checker_stabilizer_panel import extra,PAIRS,play,solved,trits,signature,product,A,B,require
from global_checker_near_membership import marks
from model import ROOT

def valid(s):
    return len({(s[i],s[j]) for p,q in PAIRS for i,j in [(p,q),(q,p)]})==12

def reverse():
    remaining=extra()
    rows={}
    for faces in [(A,B,B),(A,A,B),(B,A,B)]:
        for w in product(*[list(f)+[m+8 for m in f] for f in faces]):
            s=play(solved,w)
            if len(set(marks(s)))==12:continue
            for a in range(81):
                x=play(s,trits(a))
                k=signature(x)
                if k in remaining and k not in rows and valid(x):rows[k]=(*w,a)
    return rows

if __name__=='__main__':
    r=reverse()
    print(len(r),len(r)*11519*933088)
    def body(xs):
        return '[\n  '+',\n  '.join(','.join(xs[j:j+8]) for j in range(0,len(xs),8))+']'
    require(len(r)==2932,'row count')
    ordered=sorted(r)
    batches=[]
    for n,i in enumerate(range(0,len(r),128)):
        batch=ordered[i:i+128]
        data=body(['⟨'+','.join(map(str,r[x]))+'⟩' for x in batch])
        keys=body(list(map(str,batch)))
        batches.append(f'''def row{n} : List Input := {data}
def key{n} : List Nat := {keys}
theorem price{n} : row{n}.all check = true := by decide +kernel
theorem edge{n} : row{n}.map label = key{n} := by decide +kernel
''')
    header='''import Fto.Lower.NearReverse
namespace Fto.Lower.NearReverse
open NearRectangle
set_option maxRecDepth 16000
set_option maxHeartbeats 2000000
'''
    end='end Fto.Lower.NearReverse\n'
    out=ROOT/'lean/Fto/Lower/NearReverseData.lean'
    def series(prefix,sep):return sep.join(prefix+str(i) for i in range(len(batches)))
    out.write_text(header+'\n'.join(batches)+f'''
def selected := {series('row',' ++ ')}
def stamps := {series('key',' ++ ')}

theorem verified : selected.all check = true := by
  simp only [selected,List.all_append,{series('price',',')},Bool.and_self]
theorem labelled : selected.map label = stamps := by
  simp only [selected,stamps,List.map_append,{series('edge',',')}]

theorem result : RegionMass.HasMass (area selected) {len(r)*11519*933088} ∧ RegionMass.Sound (area selected) 23 := by
  have d : (selected.map label).Nodup := by
    rw [labelled]
    exact (CheckerRectangle.strict stamps (by decide +kernel)).imp (fun e => Nat.ne_of_lt e)
  have h := compileRows selected verified d
  rw [show selected.length = {len(r)} by decide +kernel] at h
  exact h

#print axioms result
'''+end)
