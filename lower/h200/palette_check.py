"""Replay and prove the two frozen generic batches. No GPU or search required."""
import hashlib
import json
from pathlib import Path
import subprocess
import os
from tempfile import TemporaryDirectory

from model import frames, group_actions, step, require
from audit_rows import native_end
from emit_lean_family import packed
from palette_ledger import PaletteLedger, BODIES, N
from six_generic import partition
import six_generic_witnesses as frozen

ROOT=Path(__file__).resolve().parents[2]


def disjoint(rows,prior):
    """Distinct states here have distinct ordinary orbits because all share a free edge row."""
    edge=next(iter(rows))[24:36]
    require(all(x[24:36]==edge for x in rows),'mixed edge keys')
    ref=next(iter(rows))
    orbit={step(c,step(ref,p[24:36])) for p,c in group_actions()}
    require(len(orbit)==576,'edge is not free')
    require(not orbit.intersection(b[:12] for b in prior),'overlap with complete families')
    # Other singletons have stabilizer orders two and six. Their edge
    # stabilizers contain those subgroups, hence cannot meet a free edge orbit.
    require(len({x[24:] for x in rows})==1152,'assignment count')
    return len(rows)


def check_ledgers(rows):
    bases,_=frozen.manifest()
    banks={partition(x[36:]): PaletteLedger(x[24:]) for x in bases}
    for x,w in rows.items():
        batch=banks[partition(x[36:])]
        require(batch.offer(x,w) and not batch.offer(x,w),'first-hit tracking')
    reports=[]
    with TemporaryDirectory() as name:
        for i,b in enumerate(banks.values()):
            p=Path(name)/str(i)
            b.save(p)
            c=PaletteLedger.load(p,b.body(0))
            require(b.mask==c.mask and b.counts==c.counts and b.records==c.records,'restart disagrees')
            require(0<min(c.counts)<=max(c.counts)<N and b.total==frozen.COUNTS[i],'bad coverage')
            reports.append(dict(assigned_bodies=BODIES,covered=c.total,open=N*BODIES-c.total,
                                smallest=min(c.counts),largest=max(c.counts),
                                mask_sha256=hashlib.sha256(c.mask).hexdigest()))
    return reports


def lean_block(n,items,depth=23):
    states,words=zip(*items)
    require(1<=depth<=23 and all(len(w)<=depth for w in words),'replay budget')
    ends=[frames.index(native_end(x,w)) for x,w in items]
    k=len(items)
    cols=',\n'.join(packed(c) for c in zip(*(bytes(w).ljust(depth,b'\xff') for w in words)))
    starts='\n'.join(f'  | {j} => {packed(c)}' for j,c in enumerate(zip(*states)))
    return f"""import Fto.Sliced
namespace Fto.Examples.Palette{n}
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def starts : Rows
{starts}
  | _ => 0
def batch : Batch := ⟨{k}, starts, {packed(ends)}, [{cols}]⟩
theorem valid : good batch = true := by decide +kernel
theorem checked (i : Fin {k}) : within (lane starts i.val) {depth} := by
  have h := valid
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact replayBound batch h.2 i
#print axioms checked
end Fto.Examples.Palette{n}
""".encode()


def proof(rows):
    env=dict(os.environ,LEAN_PATH=str(ROOT/'lean/.lake/build/lib/lean'),LEAN_NUM_THREADS='1')
    out=[]
    items=sorted(rows.items())
    for n,i in enumerate(range(0,len(items),2048)):
        block=items[i:i+2048]
        source=lean_block(n,block)
        proc=subprocess.run(['lean','-j1','--stdin'],input=source,stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,env=env,cwd=ROOT/'lean')
        log=proc.stdout.decode()
        require(proc.returncode==0 and 'sorry' not in log and
                f"'Fto.Examples.Palette{n}.checked' depends on axioms: [propext, Classical.choice, Quot.sound]"
                in log.splitlines(),log[-800:])
        out.append(dict(block=n,rows=len(block),source_sha256=hashlib.sha256(source).hexdigest()))
    require(sum(b['rows'] for b in out)==len(rows),'missing Lean rows')
    return out


if __name__=='__main__':
    rows=frozen.verify()
    print(json.dumps(dict(ledgers=check_ledgers(rows),proofs=proof(rows)),indent=2))
