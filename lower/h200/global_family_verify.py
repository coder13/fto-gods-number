"""Check reconstructed ledgers in both sticker models and as full Lean families."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

from audit_rows import corners, native_end
from emit_lean_family import packed
from ledger import verify
from model import frames, require, solved
from run import parse

ROOT=Path(__file__).resolve().parents[2]


def source(body,raw):
    lines=raw.decode().splitlines()
    require(lines[0]=='FTO1 '+body.hex() and len(lines)==11521,'wrong ledger')
    words=[parse(s) for s in lines[1:]]
    goals=[frames.index(native_end(x+body,w)) for x,w in zip(sorted(corners()),words,strict=True)]
    require(max(map(len,words))<=23,'solution too long')
    cols=',\n'.join(packed(c) for c in zip(*(bytes(w).ljust(23,b'\xff') for w in words)))
    return f"""import Fto.Lower.GlobalFamily
namespace Fto.Examples.Gap{body.hex()}
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+body)}
def goals : Nat := {packed(goals)}
def moves : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, Lower.GlobalFamily.rows base, goals, moves⟩ = true :=
  by decide +kernel
theorem covered {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base) : within s 23 :=
  Lower.GlobalFamily.family base (by decide +kernel) goals moves valid (by decide) hs hb
#print axioms covered
end Fto.Examples.Gap{body.hex()}
""".encode()


def audit(path):
    body=bytes.fromhex(path.stem)
    raw=path.read_bytes()
    _,_,text,n,limit,_,_=verify(-1,gzip.compress(raw,mtime=0))
    require(body.hex()==text and n==11520 and limit<=23,'wrong body')
    src=source(body,raw)
    env=dict(os.environ)
    env.setdefault('LEAN_PATH',str(ROOT/'lean/.lake/build/lib/lean'))
    proc=subprocess.run(['lean','-j1','--stdin'],input=src,capture_output=True,
                        env=env,cwd=ROOT/'lean')
    log=(proc.stdout+proc.stderr).decode()
    expected=f"'Fto.Examples.Gap{text}.covered' depends on axioms: [propext, Classical.choice, Quot.sound]"
    require(proc.returncode==0 and expected==' '.join(log.split()),log[:1500])
    return dict(body=text,positions=n,ledger_sha256=sha256(raw).hexdigest(),
                lean_sha256=sha256(src).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--emit',help='print the Lean source of one body in hex')
    p.add_argument('--limit',type=int)
    a=p.parse_args()
    if a.emit:
        body=bytes.fromhex(a.emit)
        print(source(body,(a.folder/(body.hex()+'.txt')).read_bytes()).decode(),end='')
        return
    rows=[line.split() for line in (a.folder/'trace.tsv').read_text().splitlines()]
    require([k for k,m in rows]==(a.folder/'wanted.txt').read_text().splitlines(),'missing targets')
    paths=[a.folder/(k+'.txt') for k,m in rows if int(m)==0][:a.limit]
    require(paths and len(set(paths))==len(paths),'no unique bodies')
    with ProcessPoolExecutor(a.jobs) as pool:
        for record in pool.map(audit,paths):
            print(json.dumps(record,sort_keys=True),flush=True)


if __name__=='__main__':main()
