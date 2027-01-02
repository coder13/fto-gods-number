"""Emit rank-aligned Lean receipts; the bitmap is not used as proof."""
from pathlib import Path
import sys
import hashlib
import json
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'lower/h200'))
from model import frames, play, require

def pack(xs):
    return '0x'+bytes(xs)[::-1].hex()

def emit():
    rows = [line.split() for line in (HERE/'resolved.tsv').read_text().splitlines()]
    rows += [line.split() for line in (HERE/'input/splice-supplement.tsv').read_text().splitlines()]
    rows += [line.split() for line in (HERE/'input/global-extra.tsv').read_text().splitlines()]
    panel = [bytes.fromhex(x) for x in (HERE/'input/panel.txt').read_text().splitlines()]
    out = {}
    for j in range(1,9):
        group = [(int(k),bytes.fromhex(s),bytes(int(c,16) for c in w))
                 for p,k,s,w in rows if int(p)==j]
        group.sort(key=lambda row: row[0])
        body=panel[j]
        ns=f'Fto.NeighborStage.N{j}'
        lines=[f"""import NeighborRank
namespace {ns}
open Fto Fto.Sliced Fto.Fibre Fto.Construct23.FixedBodyCriterion
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def body : State := readSite {pack(body)}
"""]
        names=[]
        for b,lo in enumerate(range(0,len(group),16)):
            chunk=group[lo:lo+16]; n=len(chunk)
            states=[s for k,s,w in chunk]; words=[w.ljust(23,b'\xff') for k,s,w in chunk]
            goals=[frames.index(play(s,w)) for k,s,w in chunk]
            lines.append(f'def cells{b} : Rows\n')
            lines.extend(f'  | {p} => {pack(col)}\n' for p,col in enumerate(zip(*states)))
            lines.append('  | _ => 0\n')
            lines.append(f'def batch{b} : Batch := ⟨{n}, cells{b}, {pack(goals)}, [\n')
            lines.append(',\n'.join(pack(col) for col in zip(*words))+']⟩\n')
            lines.append(f'theorem good{b} : good batch{b} = true := by decide +kernel\n')
            lines.append(f'def rank{b} (i : Fin {n}) : Fin 11520 := Fin.ofNat 11520 (([{",".join(str(k) for k,s,w in chunk)}] : List Nat)[i.val]!)\n')
            lines.append(f"""theorem align{b} : ∀ i : Fin {n}, lane (cells{b}) i.val = join body (corner (rank{b} i)) := by
  have h : ∀ (i : Fin {n}) (p : Fin 60), lane (cells{b}) i.val p = join body (corner (rank{b} i)) p := by decide +kernel
  exact fun i => funext (h i)
def receipt{b} : RankBatch body 23 :=
  ⟨batch{b}, ⟨good{b}, by decide⟩, rank{b}, align{b}⟩
""")
            names.append(f'receipt{b}')
        lines.append(f'def bank : List (RankBatch body 23) := [{", ".join(names)}]\n')
        mask=int.from_bytes((HERE/'input/native-before.bin').read_bytes()[j*1440:(j+1)*1440], 'little')
        old=[k for k in range(11520) if not (mask>>k)&1]
        done=[k for k,s,w in group]
        remaining=[k for k in old if k not in set(done)]
        nslist=lambda xs: '['+','.join(map(str,xs))+']'
        lines.append(f'def old : List Nat := {nslist(old)}\n')
        lines.append(f'def remaining : List Nat := {nslist(remaining)}\n')
        lines.append(f'theorem indices_eq : Fto.NeighborStage.indices bank = {nslist(done)} := by decide +kernel\n')
        lines.append('theorem remaining_eq : Fto.NeighborStage.residual old bank = remaining := by decide +kernel\n')
        lines.append(f'theorem criterion (prior : ∀ i : Fin 11520, i.val ∉ old → legal (join body (corner i)) → within (join body (corner i)) 23) :\n')
        lines.append('    (∀ i : Fin 11520, i.val ∈ remaining → legal (join body (corner i)) → within (join body (corner i)) 23) ↔\n')
        lines.append('    ∀ s, legal s → sameBase s body → within s 23 := by\n')
        lines.append('  simpa only [remaining_eq] using Fto.NeighborStage.listCriterion body old bank prior\n')
        lines.append(f'theorem covered {{i : Fin 11520}} (h : rankHit bank i) : within (join body (corner i)) 23 := rankCovered h\n')
        lines.append(f'#print axioms covered\nend {ns}\n')
        out[f'Neighbor{j}.lean']=''.join(lines)
    return out

if __name__=='__main__':
    for name,text in emit().items():
        path=HERE/name
        if '--check' in sys.argv: require(path.read_text()==text, 'generated source differs: '+name)
        else: path.write_text(text)
