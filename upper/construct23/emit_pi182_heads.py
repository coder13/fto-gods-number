"""Emit physical Lean heads from Pi182's pinned portable model.

Only the 692 transformed heads are expanded. No tail search or orbit census
is performed. The full coverage claim still requires the split-bank matches.
"""
from pathlib import Path
import hashlib,sys,zipfile,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import moves,frames,step,play
from audit_pi182_control import D,SHA,H

def main():
    archive=D/"FTO-orbit-933120.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(archive) as z:
        raw=[bytes.fromhex(x) for x in z.read("model.txt").decode().split()]
        assert raw[:16]==list(moves) and raw[16:28]==frames
        pairs=list(zip(raw[28::2],raw[29::2]))
        heads=[]
        for file in ("prefixes.txt","repair.txt","last.txt"):
            for line in z.read(file).decode().splitlines():
                g,w,*_=line.split(); g=int(g); w=[int(c,16) for c in w]
                for p,c in pairs:
                    tg=frames.index(step(c,step(frames[g],p)))
                    word=[]
                    for m in w:
                        ns=[n for n in range(16) if step(moves[m],p)==step(p,moves[n])]
                        assert len(ns)==1
                        word.append(ns[0])
                    assert play(frames[tg],word)==step(c,step(play(frames[g],w),p))
                    heads.append((tg,word))
        ex=z.read("example.txt").decode().splitlines()
        state=bytes.fromhex(ex[0]); word=[int(c,16) for c in ex[1].split()[1]]
        goal=frames.index(play(state,word))
    assert len(heads)==692 and max(len(w) for _,w in heads)==20
    packed=lambda s:hex(int.from_bytes(s,"little"))
    moveslit=",".join(packed(s) for s in raw[:16])
    goalslit=",".join(packed(s) for s in raw[16:28])
    headlit=",\n".join(f"({g},["+",".join(map(str,w))+"])" for g,w in heads)
    sol=",".join(map(str,word))
    text=f"""import SplitProduct

/-! Pi182's physical model and expanded heads. No orbit census is asserted. -/
namespace Fto.Construct23.Pi182Heads
open Fto Fto.Construct23.SplitProduct
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def nativeMoves : List Nat := [{moveslit}]
def nativeGoals : List Nat := [{goalslit}]
def frame (r : Fin 12) : State := fun i =>
  solved (Fin.ofNat 60 (readSite (frameRow r.val) i))

theorem move_agreement : ∀ m : Move, ∀ i : Site,
    src m i = Fin.ofNat 60 (readSite (nativeMoves.getD m.val 0) i) := by
  decide +kernel

theorem frame_agreement : ∀ r : Fin 12, ∀ i : Site,
    frame r i = readSite (nativeGoals.getD r.val 0) i := by
  decide +kernel

def heads : List (Fin 12 × List Move) := [
{headlit}]

theorem heads_bound : ∀ h ∈ heads, h.2.length ≤ 23 := by decide +kernel

theorem head_cover (h : Fin heads.length) (tail : List Move)
    (stableTail : ∀ m ∈ tail, hMove m)
    (cost : (heads.get h).2.length + tail.length ≤ 23)
    {{s : State}}
    (l : project activeCore s =
      run (project activeCore (run (frame (heads.get h).1) (heads.get h).2)) tail)
    (r : project (fun i => !(activeCore i)) s =
      run (project (fun i => !(activeCore i))
        (run (frame (heads.get h).1) (heads.get h).2)) tail) : within s 23 := by
  exact covered activeCore (fun _ : Unit => frame (heads.get h).1)
    (fun _ : Unit => (heads.get h).2) (fun _ : Unit => tail)
    (fun _ => ⟨(heads.get h).1, rfl⟩)
    (fun _ m hm => h_stable m (stableTail m hm)) () () cost l r

def exampleState : State := readSite {packed(state)}
def exampleWord : List Move := [{sol}]
theorem example_replay : within exampleState 23 := by
  refine ⟨exampleWord, by decide, ⟨{goal}, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run exampleState exampleWord j = frame {goal} j := by
    decide +kernel
  exact h i

-- The final Pi182 representative, with its three-turn H ending.
-- This exercises the split certificate against the independent example.
theorem example_from_head : within exampleState 23 := by
  let h : Fin heads.length := ⟨688, by decide⟩
  apply head_cover h [4,3,15]
  · decide
  · decide
  · funext i
    have e : ∀ j : Site, project activeCore exampleState j =
        run (project activeCore (run (frame (heads.get h).1) (heads.get h).2)) [4,3,15] j := by
      decide +kernel
    exact e i
  · funext i
    have e : ∀ j : Site, project (fun x => !(activeCore x)) exampleState j =
        run (project (fun x => !(activeCore x)) (run (frame (heads.get h).1) (heads.get h).2)) [4,3,15] j := by
      decide +kernel
    exact e i

#print axioms move_agreement
#print axioms frame_agreement
#print axioms head_cover
#print axioms example_replay
#print axioms example_from_head
end Fto.Construct23.Pi182Heads
"""
    (D/"Pi182Heads.lean").write_text(text)
    print("heads",len(heads),"source SHA256",hashlib.sha256(text.encode()).hexdigest())
if __name__=="__main__": main()
