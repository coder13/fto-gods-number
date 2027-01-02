"""Rebuild the entire corner-only family from compact witnesses and check in Lean."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess

from emit_lean_family import packed
from extend23 import check, rename
from model import corner_tree, group_actions, require, solved, step, frames, moves
from run import fmt, parse
from neighbor_seeds import canonical

R = Path(__file__).resolve().parent/'results'


def expand(data):
    sym = [(p,c) for p,c in group_actions() if step(c,step(solved,p))[24:]==solved[24:]]
    require(len(sym)==48,'wrong stabilizer')
    best = {solved:[]}
    for line in data.decode().splitlines():
        raw,word = line.split('\t')
        x,w = bytes.fromhex(raw),parse(word)
        require(x[24:]==solved[24:],'wrong body')
        check(x,w,20)
        orbit = {}
        for p,c in sym:
            t = step(c,step(x,p))
            v = rename(p,w)
            if t not in orbit or v<orbit[t]:
                orbit[t] = v
        require(x==min(orbit) and best.keys().isdisjoint(orbit),'overlapping orbits')
        best.update(orbit)
    rows = [c+solved[24:] for c in sorted(corner_tree())]
    require(len(best)==len(rows)==11520 and best.keys()==set(rows),'incomplete')
    paths = [best[x] for x in rows]
    goals = [frames.index(check(x,w,20)) for x,w in zip(rows,paths,strict=True)]
    return paths,goals


def prove(folder, seeds, neighbor=False):
    if neighbor:
        name = 'Neighbor'
        ledger = (folder/'neighbor.txt').read_bytes()
        header,*rows = ledger.decode().splitlines()
        body, = {canonical(step(solved,m)[24:])[0] for m in moves}
        require(header=='FTO1 '+body.hex(),'neighbor identity')
        paths = [parse(w) for w in rows]
        goals = [frames.index(check(x+body,w,20)) for x,w in zip(sorted(corner_tree()),paths,strict=True)]
        base = 'readSite '+packed(solved[:24]+body)
    else:
        name = 'Returns'
        base = 'solved'
        paths,goals = expand(seeds)
        ledger = ('FTO1 '+solved[24:].hex()+'\n'+''.join(fmt(w)+'\n' for w in paths)).encode()
        (folder/'returns.txt').write_bytes(ledger)
    cols = ',\n'.join(packed(c) for c in zip(*(bytes(w).ljust(20,b'\xff') for w in paths),strict=True))
    src = f"""import Fto.Lower.GlobalReturns
namespace Fto.Examples.{name}
open Fto.Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := {base}
def goals : Nat := {packed(goals)}
def turns : List Nat := [{cols}]
def proofBatch : Sliced.Batch := ⟨11520, GlobalFamily.rows base, goals, turns⟩
theorem valid : Sliced.good proofBatch = true := by decide +kernel
theorem anchor {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base) : within s 20 :=
  GlobalRadius.cover (n:=20) (r:=0) base (by decide +kernel) goals turns valid
    (by decide) hs ⟨[],base,by decide,Orbit.From.start rfl,hb⟩
theorem radiusThree {{s : State}} (hs : legal s) (h : GlobalRadius.Nearby base 3 s) :
    within s 23 :=
  GlobalRadius.cover (n:=20) base (by decide +kernel) goals turns valid (by decide) hs h
theorem variableRadius (i : Fin proofBatch.count) {{s : State}} (p : List Move)
    (hit : Orbit.From (fun t => t = Sliced.lane proofBatch.start i.val) (run s p))
    (cost : p.length + GlobalReturns.cost i.val turns ≤ 23) : within s 23 :=
  GlobalReturns.viaRow proofBatch valid i p hit cost
#print axioms anchor
#print axioms radiusThree
#print axioms variableRadius
end Fto.Examples.{name}
""".encode()
    (folder/(name+'.lean')).write_bytes(src)
    p = subprocess.run(['lean','-j1','--stdin'],input=src,cwd=R.parents[2]/'lean',capture_output=True)
    log = (p.stdout+p.stderr).decode()
    expected = ' '.join(f"'Fto.Examples.{name}.{theorem}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                        for theorem in ('anchor','radiusThree','variableRadius'))
    require(p.returncode==0 and ' '.join(log.split())==expected,log[:1600])
    evidence = {} if neighbor else dict(nonidentity_orbits=len(seeds.splitlines()),seed_sha256=sha256(seeds).hexdigest())
    return dict(**evidence,
                ledger_sha256=sha256(ledger).hexdigest(),lean_sha256=sha256(src).hexdigest(),
                lengths=dict(sorted(Counter(map(len,paths)).items())))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--seeds',type=Path,default=R/'global-return-seeds.tsv')
    parser.add_argument('--neighbor',action='store_true')
    a = parser.parse_args()
    print(json.dumps(prove(a.folder,a.seeds.read_bytes(),a.neighbor),indent=2))
