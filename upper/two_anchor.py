"""From data/upper run python3 ../../upper/two_anchor.py [--sample 16]."""
from argparse import ArgumentParser
from pathlib import Path
from struct import iter_unpack
from key_pages import SRC, A, pad, unpack
from sliced import packed

def data():
    raw = Path('seven/new13-1-11.bin').read_bytes()
    rows = lambda: iter_unpack('<B12sQQBI',raw)
    done = {(k,b) for k,b,_,_,_,m in rows() if m==0}
    for k,b,_,_,_,m in rows():
        if 0<m<2489:
            done.discard((k,b))
    assert len(done)==41217, len(done)
    result = [{} for _ in range(12)]
    for k,b,a,w,f,m in rows():
        if (k,b) in done:
            shift=pad(unpack(a),13)
            assert len(unpack(w))==13
            cols=bytes(A.index(x)+16*y for x,y in zip(shift,unpack(w)))
            result[k].setdefault(b,[]).append((f,cols))
    return result

def page(name,k,rows,width):
    checks=[]
    def tree(start,n):
        if n<=width:
            key=f'{name}R{start}'
            checks.append(f'theorem {key} : {name}.routes {start} {n} := by decide +kernel')
            return key
        m=n//2
        return f'(Duo.join (t := {name}) {start} {m} {n-m} {tree(start,m)} {tree(start+m,n-m)})'
    proof=tree(0,len(rows))
    routes='\n'.join(checks)
    def pairs(ps):
        frames,words=zip(*ps)
        return packed(frames)+', [\n'+',\n'.join(map(packed,zip(*words)))+']'
    keys,anchors=zip(*rows)
    a,b=zip(*anchors)
    colours=',\n'.join(map(packed,zip(*keys)))
    return f"""
namespace Fto.Physical.KeyBatch.TwoAnchor
set_option maxHeartbeats 150000000
set_option maxRecDepth 8192
def {name} : Duo := ⟨⟨{k},{len(rows)},#[{colours}],{pairs(a)}⟩,{pairs(b)}⟩
theorem {name}A : {name}.main.goodAt 13 = true := by decide +kernel
theorem {name}B : {name}.alt.goodAt 13 = true := by decide +kernel
{routes}
theorem {name}OK : {name}.ok = true :=
  Duo.verified {name}A {name}B {proof}
end Fto.Physical.KeyBatch.TwoAnchor
"""

def catalogue(names,total):
    ns='Fto.Physical.KeyBatch.TwoAnchor'
    return f'''
namespace {ns}
open Algebra Coverage
set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def duos : List Duo := [{', '.join(names)}]
theorem checked : duos.all Duo.ok = true := by
  simp only [duos,List.all_cons,List.all_nil,Bool.and_self,
    {', '.join(n+'OK' for n in names)}]

def pages := duos.map Duo.main
def entries := pages.flatMap Page.entries

theorem length : entries.length = {total} := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [entries,List.length_flatMap]
  simp only [len]
  decide +kernel

theorem unique : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem covered (db : NineTest.Complete NineRoutes.db) {{x : Entry}}
    (h : x ∈ entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 :=
  allShifts db checked h w

end {ns}
'''

if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--sample',type=int)
    parser.add_argument('--width',type=int,default=64)
    args=parser.parse_args()
    assert args.width>0
    groups=data()
    print(list(map(len,groups)))
    if args.sample:
        rows=sorted(groups[1].items())[:args.sample]
        Path('TwoSample.lean').write_text((SRC/'TwoAnchor.lean').read_text()+
            page('sample',1,rows,args.width)+catalogue(['sample'],len(rows)))
    else:
        folder=SRC/'TwoAnchor'
        folder.mkdir(exist_ok=True)
        names=[]
        for k in range(1,12):
            name=f'D{k:02}'
            names.append(name)
            (folder/(name+'.lean')).write_text('import Fto.TwoAnchor\n'+
                page(name,k,sorted(groups[k].items()),args.width))
        (SRC/'TwoAnchorList.lean').write_text(
            ''.join('import Fto.TwoAnchor.'+name+'\n' for name in names)+
            catalogue(names,41217))
