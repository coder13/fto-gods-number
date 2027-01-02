from pathlib import Path
from collections import defaultdict
d=Path(__file__).resolve().parent
out=d.parent
heads={}
for line in (d/'extra.tsv').read_text().splitlines():
    cut,key,r,h,_,_=line.split()
    heads.setdefault(key,(int(r),h))
keys=['10292937','7903032']
coords=[tuple(map(int,l.split())) for l in (d/'radius-nine-coordinates.tsv').read_text().splitlines()]
words=defaultdict(list)
for line in (d/'extra-shell.tsv').read_text().splitlines():
    _,key,x,w,y=line.split()
    if key in keys: words[key].append((x,w+y))
assert len(coords)==2489 and [x for x,k in words[keys[0]]]==[x for x,k in words[keys[1]]]
shift=dict(zip('3476bcfe',range(8)))
def nums(x): return '['+','.join(map(str,x))+']'
def mv(s): return nums(int(c,16) for c in s)
def sh(s): return nums(shift[c] for c in s)
def entry(i):
    c,e=coords[i]; x,k0=words[keys[0]][i]; _,k1=words[keys[1]][i]
    return f'⟨{c},{e},{sh(x)},{mv(k0)},{mv(k1)}⟩'
header='''import RadiusNineCertificate
namespace Fto.Construct23.RadiusNineData
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.RadiusNineCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
'''
r0,h0=heads[keys[0]]; r1,h1=heads[keys[1]]
model=[bytes.fromhex(l) for l in (d/'model.txt').read_text().splitlines()]
def play(state,word):
    for ch in word:
        state=bytes(state[i] for i in model[int(ch,16)])
    return state
def packed(state): return str(int.from_bytes(state,'little'))
prefixes=[sorted({k[:14] for _,k in words[key]}) for key in keys]
assert list(map(len,prefixes))==[1,2]

(out/'RadiusNineHeads.lean').write_text(header+f'''
def r₀ : Fin 12 := {r0}
def r₁ : Fin 12 := {r1}
def h₀ : List Move := {mv(h0)}
def h₁ : List Move := {mv(h1)}
def a₀ : State := run (frame r₀) h₀
def a₁ : State := run (frame r₁) h₁
end Fto.Construct23.RadiusNineData
''')
# Store closed physical states as packed bytes. All cache identities are
# kernel checked against the original frame and move words.
p=out/'RadiusNineHeads.lean'
s=p.read_text().replace('end Fto.Construct23.RadiusNineData', '')
for label,r,h in [('₀',r0,h0),('₁',r1,h1)]:
    s+=f'def ca{label} : State := readSite {packed(play(model[16+r],h))}\n'
    s+=f'theorem ca{label}_eq : ca{label} = a{label} := by\n  funext j\n  exact (by decide +kernel : ∀ i : Site, ca{label} i = a{label} i) j\n'
for side,(r,ps) in enumerate(zip([r0,r1],prefixes)):
    for j,word in enumerate(ps):
        s+=f'def cb{side}_{j} : State := readSite {packed(play(model[16+r],word))}\n'
        s+=f'theorem cb{side}_{j}_eq : cb{side}_{j} = run (frame {r}) {mv(word)} := by\n  funext i\n  exact (by decide +kernel : ∀ j : Site, cb{side}_{j} j = run (frame {r}) {mv(word)} j) i\n'
    if side==0:
        s+='def cb0 (_ : List Move) : State := cb0_0\n'
    else:
        s+=f'def cb1 (k : List Move) : State := if k.take 14 = {mv(ps[0])} then cb1_0 else cb1_1\n'
    s+=f'theorem cb{side}_eq (k : List Move) (hk : k.take 14 ∈ ['+','.join(mv(x) for x in ps)+f']) : cb{side} k = run (frame {r}) (k.take 14) := by\n'
    if side==0:
        s+='  simp only [List.mem_singleton] at hk\n  rw [hk]\n  exact cb0_0_eq\n'
    else:
        s+='  simp only [List.mem_cons, List.not_mem_nil, or_false] at hk\n  rcases hk with hk | hk\n  · simp only [cb1, hk, ↓reduceIte]; exact cb1_0_eq\n  · have hn : k.take 14 ≠ '+mv(ps[0])+' := by rw [hk]; decide\n    simp only [cb1, if_neg hn, hk]; exact cb1_1_eq\n'
s+="""
/-- Checking cached physical endpoints is equivalent to checking the full
    words, provided their prefixes are among the certified cached heads. -/
def FastGood (z : Entry) : Prop :=
  (∀ j : Tip, cWord z.x j = Shell.perm z.c j) ∧ eWord z.x = z.e ∧
  z.k₀.length ≤ 23 ∧ z.k₁.length ≤ 23 ∧
  z.k₀.take 14 ∈ PREFIX0 ∧ z.k₁.take 14 ∈ PREFIX1 ∧
  (∀ j : Site, run ca₀ (z.x.map bmove) j = run (cb0 z.k₀) (z.k₀.drop 14) j) ∧
  (∀ j : Site, run ca₁ (z.x.map bmove) j = run (cb1 z.k₁) (z.k₁.drop 14) j)

instance (z : Entry) : Decidable (FastGood z) := by
  unfold FastGood
  infer_instance

theorem fast_sound {z : Entry} (hz : FastGood z) : Good a₀ a₁ r₀ r₁ z := by
  obtain ⟨hx,he,hk,hl,hp,hq,h₀,h₁⟩ := hz
  refine ⟨hx,he,hk,hl,?_,?_⟩
  · have h := funext h₀
    rw [ca₀_eq, cb0_eq _ hp, ← run_append, List.take_append_drop] at h
    exact fun j => congrFun h j
  · have h := funext h₁
    rw [ca₁_eq, cb1_eq _ hq, ← run_append, List.take_append_drop] at h
    exact fun j => congrFun h j
end Fto.Construct23.RadiusNineData
""".replace('PREFIX0','['+','.join(mv(x) for x in prefixes[0])+']').replace('PREFIX1','['+','.join(mv(x) for x in prefixes[1])+']')
p.write_text(s)
header=header.replace('import RadiusNineCertificate','import RadiusNineHeads')+'open Fto.Construct23.RadiusNineData\n'
for seg in range(12):
    s=header+f'namespace S{seg}\n'
    for j in range(30):
        lo=seg*960+j*32
        ids=[i for i,(c,e) in enumerate(coords) if lo<=c<lo+32]
        s+=f'def rows{j} : List Entry := ['+','.join(entry(i) for i in ids)+']\n'
        s+=f'theorem cover{j} : Covers {lo} 32 rows{j} := covers_of_rows _ _ _ (by decide +kernel)\n'
        s+=f'theorem good{j} : ∀ z ∈ rows{j}, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows{j}, FastGood z) z hz)\n'

    # Balanced joins keep kernel terms small.
    def join(lo,hi):
        if hi-lo==1: return (f'rows{lo}', f'cover{lo}', f'good{lo}')
        mid=(lo+hi)//2
        a,b,c=join(lo,mid); d,e,f=join(mid,hi)
        return f'({a} ++ {d})',f'(covers_join {b} {e})',f'(good_join {c} {f})'
    rowexpr,cv,gd=join(0,30)
    s+=f'def rows : List Entry := {rowexpr}\n'
    s+=f'theorem covered : Covers {seg*960} 960 rows := {cv}\n'
    s+=f'theorem valid : ∀ z ∈ rows, Good a₀ a₁ r₀ r₁ z := {gd}\n'
    s+=f'end S{seg}\nend Fto.Construct23.RadiusNineData\n'
    (out/f'RadiusNinePart{seg}.lean').write_text(s)
imports=''.join(f'import RadiusNinePart{i}\n' for i in range(12))
s=imports+'''namespace Fto.Construct23.RadiusNineResult
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
open Fto.Construct23.RadiusNineCertificate Fto.Construct23.RadiusNineData
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
'''
def alljoin(lo,hi):
    if hi-lo==1: return f'S{lo}.rows',f'S{lo}.covered',f'S{lo}.valid'
    mid=(lo+hi)//2
    a,b,c=alljoin(lo,mid); d,e,f=alljoin(mid,hi)
    return f'({a} ++ {d})',f'(covers_join {b} {e})',f'(good_join {c} {f})'
rows,cover,good=alljoin(0,12)
s+=f'def rows : List Entry := {rows}\ntheorem cover : Covers 0 11520 rows := {cover}\ntheorem good : ∀ z ∈ rows, Good a₀ a₁ r₀ r₁ z := {good}\n'
s+='''
theorem first (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a₀ w) 23 :=
  conclude r₀ r₁ h₀ h₁ (by decide) rows cover good w hw

theorem second (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a₁ w) 23 := by
  apply coveredAt r₁ h₁ 9 (by decide) (by decide) ?_ w hw
  intro c e hc
  have co := cover ⟨c.val,c.isLt⟩ e
  have ce : Fin.ofNat 11520 (0+c.val) = c := by
    apply Fin.ext
    simp
  rw [ce] at co
  rcases co with co | ⟨z,hz,hzc,hze⟩
  · rw [hc] at co
    contradiction
  obtain ⟨hx,he,hk,hl,h₀,h₁⟩ := good z hz
  exact ⟨z.x,z.k₁, (funext hx).trans (by rw [hzc]),
    he.trans hze,hl,funext h₁⟩

#print axioms first
#print axioms second
end Fto.Construct23.RadiusNineResult
'''
(out/'RadiusNineResult.lean').write_text(s)
