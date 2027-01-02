"""Reproduce the 21-turn anchor and the 20 additional complete families."""
import argparse
from itertools import product
import gzip
from hashlib import sha256
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from audit_rows import corners, native_end
from emit_lean_family import packed
from global_inverse import feed
from ledger import verify
from model import solved, require, frames, group_actions, moves, step, tables, corner_tree, play
from neighbor_seeds import canonical
from run import parse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R = HERE/'results/family-wave'
GRAPH = R/'reach-graph.tsv'
LEAVES = R/'reach-seeds.tsv'
PRIOR = HERE/'results/global-ring-completed.tsv'


def initialize(w):
    tables()
    with (w/'model').open('wb') as f:
        for r in (solved, *moves, *frames, *sorted(corner_tree())):
            f.write(r)
        for p, c in group_actions():
            f.write(p+c)
    subprocess.run(['c++', '-O3', '-std=c++17', HERE/'family_wave_reach.cpp',
                    '-o', w/'reach'], check=True)


def routes(b):
    # Resolve native symmetry indices to the 12 x 48 Lean factor table.
    raw=(ROOT/'lean/Fto/Symmetry.lean').read_text()
    parts=[(bytes.fromhex(p)[::-1],bytes.fromhex(c)[::-1])
           for p,c in re.findall('⟨0x([0-9a-f]+), 0x([0-9a-f]+),', raw)]
    idx={(step(q,p),c):(i,j) for i,(p,_) in enumerate(parts[:12])
         for j,(q,c) in enumerate(parts[12:])}
    require(len(parts)==60 and idx.keys()==set(group_actions()), 'symmetry layout')
    images={}
    for (p,c),a in idx.items():
        images.setdefault(step(c,step(solved[:24]+b,p[24:])),a)
    turns=[u for d in range(3) for u in product(range(16),repeat=d)]
    rows=[]
    for line in GRAPH.read_text().splitlines():
        x=solved[:24]+bytes.fromhex(line.split()[0])
        for u in turns:
            target=play(x,u)[24:]
            if target in images:
                rows.append(f'({packed(x)}, {list(u)}, {images[target]})')
                break
        else:
            raise ValueError('body outside anchor ball')
    require(len(rows)==23,'route count')
    return ',\n'.join(rows)


def source(raw):
    header, *lines = raw.decode().splitlines()
    tag, base = header.split()
    b = bytes.fromhex(base)
    require(tag == 'FTO1' and len(b) == 36 and len(lines) == 11520, 'core ledger')
    paths = [bytes(parse(line)) for line in lines]
    goals = [frames.index(native_end(c+b, p)) for c,p in zip(sorted(corners()),paths,strict=True)]
    require(max(map(len,paths)) <= 21, 'anchor budget exceeded')
    columns = ',\n'.join(packed(col) for col in zip(*(p.ljust(21,b'\xff') for p in paths)))
    return f"""import Fto.Lower.GlobalFamily
import Fto.Symmetry
namespace Fto.Examples.FamilyWaveAnchor
open Fibre Sliced Lower.GlobalFamily
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+b)}
def goals : Nat := {packed(goals)}
def moves : List Nat := [{columns}]
theorem valid : good ⟨11520, rows base, goals, moves⟩ = true := by decide +kernel
theorem anchor {{s t : State}} (hs : legal s) (orbit : Orbit.From (· = base) t)
    (hb : sameBase s t) : within s 21 := by
  have bound : ∀ p, base p < 60 := by decide +kernel
  apply Fibre.reduce (B := fun b => b = base) (C := fun c => ∃ i, corner i = c)
    (n := 21) table (by intro b h; subst b; exact bound)
    (fun b h c hc => ?_) orbit hb hs
  subst b
  obtain ⟨i,rfl⟩ := hc
  rw [← lane_eq base bound i]
  have h := valid
  simp only [good,Bool.and_eq_true,decide_eq_true_eq] at h
  exact weaken (replayBound ⟨11520,rows base,goals,moves⟩ h.2 i) (by decide)
theorem radiusTwo {{s t : State}} (hs : legal s) (u : List Move) (le : u.length ≤ 2)
    (orbit : Orbit.From (· = base) t) (hb : sameBase (run s u) t) : within s 23 := by
  exact prepend (anchor (legal_run hs u) orbit hb) (by omega)
def route (i : Fin 23) : Nat × List Move × Symmetry.Index :=
  ([{routes(b)}] : List (Nat × List Move × Symmetry.Index)).getD i.val (0,[],(0,0))
def target (i : Fin 23) : State := readSite (route i).1
private theorem links : ∀ i : Fin 23, (route i).2.1.length ≤ 2 ∧
    ∀ j : Site, 24 ≤ j.val → run (target i) (route i).2.1 j =
      Symmetry.act (route i).2.2 base j := by decide +kernel
private theorem sameRun {{s t : State}} (hs : sameBase s t) (w : List Move) :
    sameBase (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact hs
  | cons m w ih =>
    have preserve : ∀ a j, 24 ≤ (j : Site).val → 24 ≤ (src a j).val := by decide +kernel
    exact ih (s := step s m) (t := step t m) (fun j hj => hs _ (preserve m j hj))
theorem listed (i : Fin 23) {{s : State}} (hs : legal s) (hb : sameBase s (target i)) :
    within s 23 := by
  have ok : ∀ p, base p < 60 := by decide +kernel
  apply radiusTwo hs (route i).2.1 (links i).1 (Symmetry.generated ok (route i).2.2)
  intro j hj
  exact (sameRun hb _ j hj).trans ((links i).2 j hj)
#print axioms anchor
#print axioms radiusTwo
#print axioms listed
end Fto.Examples.FamilyWaveAnchor
""".encode()


def bodies():
    rows = [line.split() for line in GRAPH.read_text().splitlines()]
    names = {bytes.fromhex(k): int(t) for k,t in rows}
    require(len(rows)==len(names)==23 and list(names.values()).count(1)==20
            and set(names.values())=={0,1}, 'graph dimensions')
    b = next(iter(names))
    layer, sizes, populations = {b}, [], []
    for d in range(3):
        sizes.append(len(layer))
        populations.append(len({step(c,step(solved[:24]+x,p[24:]))
                                for x in layer for p,c in group_actions()})*11520//12)
        if d==1:
            require(layer=={x for x,v in names.items() if not v}, 'first radius')
        if d<2:
            layer |= {canonical(step(solved[:24]+x,m[24:]))[0] for x in layer for m in moves}
    require(layer==names.keys() and sizes==[1,3,23], 'second radius')
    require(all(canonical(x)[0]==x for x in layer), 'noncanonical graph')
    prior={bytes.fromhex(l.split()[0]) for l in PRIOR.read_text().splitlines()}
    require(len(prior)==1724 and prior.intersection(names)=={x for x,v in names.items() if not v},
            'baseline overlap')
    return names,populations


def build_evidence(w):
    names,populations=bodies()
    graph=w/'core.tsv'
    graph.write_text(''.join(f'{k.hex()}\t{int(i==0 or v)}\n' for i,(k,v) in enumerate(names.items())))
    subprocess.run([w/'reach',graph,LEAVES],cwd=w,check=True)
    proofs={bytes.fromhex(r['body']):r for r in map(json.loads,(R/'reach-proofs.jsonl').read_text().splitlines())}
    targets=[k for k,v in names.items() if v]
    require(len(proofs)==20 and list(proofs)==targets,'proof scope')
    expected=[next(iter(names))]+targets
    with (w/'new.txt').open('rb') as f:
        for i,b in enumerate(expected):
            raw=b''.join(next(f) for _ in range(11521))
            require(raw.startswith(b'FTO1 '+b.hex().encode()+b'\n'), 'wrong reconstructed body')
            if i==0:
                core=raw
            else:
                require(sha256(raw).hexdigest()==proofs[b]['ledger_sha256'],'ledger mismatch')
                (w/(b.hex()+'.txt')).write_bytes(raw)
        require(f.read()==b'','unexpected ledger')
    (w/'wanted.txt').write_text(''.join(b.hex()+'\n' for b in targets))
    (w/'trace.tsv').write_text(''.join(b.hex()+'\t0\n' for b in targets))
    report=verify(-1,gzip.compress(core,mtime=0))
    require(report[2]==expected[0].hex() and report[3]==11520 and report[4]<=21,'anchor replay')
    src=source(core)
    (w/'Anchor.lean').write_bytes(src)
    return dict(anchor=expected[0].hex(),anchor_sha256=sha256(core).hexdigest(),
                anchor_lean_sha256=sha256(src).hexdigest(),budget=report[4],
                radii_mod_rotations=populations,additional_families=len(targets),
                explicit_solutions=11520*len(targets),short_solutions=len(LEAVES.read_text().splitlines()))


def theorem(w, jobs, all_families):
    env=dict(os.environ)
    env.setdefault('LEAN_PATH',str(ROOT/'lean/.lake/build/lib/lean'))
    p=subprocess.run(['lean','-j1','--stdin'],input=(w/'Anchor.lean').read_bytes(),
                     cwd=ROOT/'lean',env=env,capture_output=True)
    log=(p.stdout+p.stderr).decode()
    expected=' '.join(f"'Fto.Examples.FamilyWaveAnchor.{n}' depends on axioms: "
                      "[propext, Classical.choice, Quot.sound]" for n in ('anchor','radiusTwo','listed'))
    require(p.returncode==0 and ' '.join(log.split())==expected,log[:2000])
    if all_families:
        p=subprocess.run(['python3','-B',HERE/'global_family_verify.py',w,'--jobs',str(jobs)],
                         cwd=HERE,env=env,stdout=subprocess.PIPE,check=True)
        require(p.stdout==(R/'reach-proofs.jsonl').read_bytes(),'proof record mismatch')


def negative_tests(w):
    graph, data = GRAPH.read_text(), LEAVES.read_text()
    first = data.splitlines()[0]
    key, index, path = first.split()
    invalid = first[:-1] + format(int(path[-1],16)^8,'x')
    for g, s, reason in [
        (graph, data.replace(first,invalid,1), 'invalid leaf'),
        (graph, data.replace(path,'0'*24,1), 'path length'),
        (graph, data+first+'\n', 'duplicate leaf'),
        (graph, data+key+'\t'+index, 'leaf input'),
        (graph, '', 'incomplete family'),
        (graph+graph.splitlines()[0]+'\n', data, 'noncanonical body'),
    ]:
        (w/'test-graph').write_text(g)
        (w/'test-data').write_text(s)
        p=subprocess.run([w/'reach','test-graph','test-data'], cwd=w,
                         capture_output=True, text=True)
        require(p.returncode==1 and p.stderr.splitlines()[-1]==reason,
                f'failed rejection test {reason} {p.stderr}')


def exceptions(w, dest):
    from family_wave_priority import baseline
    complete=w/'baseline'
    complete.write_text(''.join(x.hex()+'\n' for x in sorted(baseline())))
    subprocess.run(['c++','-O3','-std=c++17',HERE/'family_wave_exceptions.cpp',
                    '-o',w/'exceptions'],check=True)
    out=subprocess.check_output([w/'exceptions',R/'reach-priority.tsv',complete,w/'plan'],cwd=w)
    require(out==(R/'reach-exceptions.tsv').read_bytes(),'exception totals')
    if dest:
        with dest.open('xb') as f:f.write((w/'plan').read_bytes())


def discovery(w, folder, mode):
    feed(folder,w)
    lines=(folder/'feed.tsv').read_text().splitlines()[1:]
    (w/'bodies').write_text(''.join(s.split()[2]+'\n' for s in lines))
    require(len(lines)==1448 and lines[1436].split()[0]=='1436' and
            canonical(bytes.fromhex(lines[1436].split()[2]))[0].hex()==GRAPH.read_text().split()[0],
            'feed anchor')
    subprocess.run([w/'reach','1448','2','23','-',mode,PRIOR],cwd=w,check=True,stdout=sys.stderr)
    for name,target in [('subgraph.tsv',GRAPH),('leaves.tsv',LEAVES)]:
        require((w/name).read_bytes()==target.read_bytes(),'different discovery '+name)
    priority=subprocess.check_output([sys.executable,'-B',HERE/'family_wave_priority.py',w])
    require(priority==(R/'reach-priority.tsv').read_bytes(),'priority changed')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--discover',type=Path,help='path to materialized orbit_feed.py directory')
    p.add_argument('--mode',choices=['sparse','packed','compare','race','scalar'],default='sparse')
    p.add_argument('--all',action='store_true',help='also replay all 20 derived ledgers in Lean')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--emit',type=Path,help='write anchor Lean source to a new file')
    p.add_argument('--plan',type=Path,help='write symbolic two-turn route plan to a new file')
    args=p.parse_args()
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        initialize(w)
        negative_tests(w)
        if args.discover:
            discovery(w,args.discover.resolve(),args.mode)
        result=build_evidence(w)
        require(result==json.loads((R/'reach-summary.json').read_text()),'summary changed')
        if args.discover or args.plan:
            exceptions(w,args.plan)
        theorem(w,args.jobs,args.all)
        if args.emit:
            with args.emit.open('xb') as f:f.write((w/'Anchor.lean').read_bytes())
        print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
