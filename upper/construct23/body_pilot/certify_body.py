"""Bind complete full-state witnesses to a packed Lean fixed-body theorem.

The generated modules live in a temporary Lean import root. The portable
ledger is the source of truth and is checked in both physical models.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from prepare import table
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import corner_tree,solved,frames,play
from run import fmt
from emit_lean_family import generate_body
from extend23 import check

def read(p): return dict(l.split() for l in p.read_text().splitlines())
def sha(b): return hashlib.sha256(b).hexdigest()
def build(folder):
    targets=read(folder/'targets.tsv')
    words={}
    for name in ('reused.tsv','words.tsv','retry15.tsv','retry90.tsv','retry300.tsv'):
        p=folder/name
        if not p.exists():continue
        for k,w in read(p).items():
            assert k not in words
            words[k]=w
    assert targets.keys()==words.keys(),f'{len(targets.keys()-words.keys())} unresolved'
    assert len(targets)==11520
    body=table('bodies.tsv')[6576]
    corners=sorted(corner_tree())
    by_state={}
    for k,w in words.items():
        s=bytes.fromhex(targets[k]);word=tuple(int(c,16) for c in w)
        assert len(s)==60 and sha(s)==k and s[24:]==body and len(word)<=23
        assert s not in by_state and play(s,word) in frames
        check(s,word)
        by_state[s]=word
    assert set(by_state)=={c+body for c in corners}
    raw=('base '+body.hex()+'\n'+''.join(fmt(by_state[c+body])+'\n' for c in corners)).encode()
    return raw

def main(folder,out,compile,archive=False):
    start=time.monotonic()
    raw=build(folder)
    data=gzip.compress(raw,mtime=0)
    ledger=folder/'ledger.txt.gz'
    if ledger.exists(): assert ledger.read_bytes()==data
    else: ledger.write_bytes(data)
    body=table('bodies.tsv')[6576]
    out.mkdir(parents=True,exist_ok=True)
    module=out
    generate_body('BodyPilot6576',data,module,solved[:24]+body,description='body pilot 6576')
    # Use a separate module root so Lean does not shadow the project's Fto tree.
    for src in module.glob('BodyPilot6576*.lean'):
        text=src.read_text().replace('import Fto.Examples.BodyPilot6576', 'import BodyPilot6576')
        if src.name=='BodyPilot6576.lean':
            text=text.replace('#print axioms covered', '''theorem orbitCovered {s t : State} (hs : legal s)
    (ho : Fto.Orbit.From (· = base) t) (hb : Fto.Fibre.sameBase s t) : within s 23 := by
  apply Fto.Fibre.reduce (B := fun b => b = base)
    (C := fun c => ∃ i, Fto.Fibre.corner i = c) (n := 23) Fto.Fibre.table
    (by intro b h; subst b; exact bound)
    (fun b h c hc => ?_) ho hb hs
  subst b
  obtain ⟨i,rfl⟩ := hc
  exact all_corners i

#print axioms orbitCovered''')
        src.write_text(text)
    names=['BodyPilot6576Base']+[f'BodyPilot6576Part{i}' for i in range(5)]+['BodyPilot6576']
    if archive:
        dest=folder/'lean'
        dest.mkdir(exist_ok=True)
        hashes={}
        for name in names:
            raw=(module/(name+'.lean')).read_bytes()
            encoded=gzip.compress(raw,mtime=0)
            path=dest/(name+'.lean.gz')
            path.write_bytes(encoded)
            hashes[name]=sha(raw)
        (dest/'manifest.json').write_text(json.dumps(hashes,indent=2)+'\n')
    if compile:
        # LEAN_PATH must include the generated root as well as lake's path.
        import os
        env=os.environ.copy()
        project_path=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],
            cwd=ROOT/'lean',env=env,text=True).strip()
        lean_path=str(out.resolve())+os.pathsep+project_path
        timings={}
        for name in names:
            src=module/(name+'.lean')
            tick=time.monotonic()
            result=subprocess.run(['lake','env','env','LEAN_PATH='+lean_path,'lean','-j1','--root='+str(out.resolve()),
                            '-o',str(module/(name+'.olean')),str(src.resolve())],
                           cwd=ROOT/'lean',env=env,capture_output=True,text=True)
            if result.returncode:
                raise RuntimeError(name+'\n'+result.stdout+result.stderr)
            timings[name]=round(time.monotonic()-tick,3)
            if name=='BodyPilot6576':
                expected="'Fto.Examples.BodyPilot6576.orbitCovered' depends on axioms: [propext, Classical.choice, Quot.sound]"
                assert ' '.join((result.stdout+result.stderr).split())==expected
            else:
                assert not result.stderr and 'sorry' not in result.stdout
            print('Lean checked',name,timings[name],flush=True)
        (folder/'lean-timing.json').write_text(json.dumps(timings,indent=2)+'\n')
    print('ledger SHA256',sha(gzip.decompress(data)),'seconds',round(time.monotonic()-start,3))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path);p.add_argument('module_root',type=Path)
    p.add_argument('--compile',action='store_true')
    p.add_argument('--archive',action='store_true')
    a=p.parse_args();main(a.folder.resolve(),a.module_root.resolve(),a.compile,a.archive)
