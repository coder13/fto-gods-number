"""Replay panel solutions and generate kernel-checkable 23-turn certificates."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import hashlib
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'upper/construct23'),str(ROOT/'upper')]
from short_receipts import play,frames
from extend23 import check
from sliced import batch

def generate(files,targets_path=None,namespace="Residual23"):
    targets=dict(l.split() for l in (targets_path or HERE/'targets.tsv').open())
    words={}
    for file in files:
        for l in file.open():
            id,w=l.split()
            assert id in targets and id not in words
            words[id]=w
    records=[]
    for id,w in sorted(words.items()):
        s=bytes.fromhex(targets[id])
        assert len(s)==60 and hashlib.sha256(s).hexdigest()==id
        word=tuple(int(c,16) for c in w)
        assert len(word)<=23
        goal=check(s,word)
        assert play(s,word)==goal
        records.append((int.from_bytes(s,'little'),word,frames.index(goal)))
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
namespace Fto.Sliced.Residual23
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        names=[]
        for i in range(0,len(records),16):
            name=f'batch{i//16}'
            batch(records[i:i+16],name)
            names.append(name)
            print(f'''theorem bound{i//16} (i : Fin {name}.count) :
    within (lane {name}.start i.val) 23 := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound {name} h.2 i) (by decide +kernel)''')
        print('end Fto.Sliced.Residual23')
        for i in range(len(names)):
            print(f'#print axioms Fto.Sliced.Residual23.bound{i}')
    return out.getvalue().replace("Residual23",namespace)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('files',type=Path,nargs='+')
    p.add_argument('--write',action='store_true')
    p.add_argument('--targets',type=Path)
    p.add_argument('--dest',type=Path,default=HERE/'Certificates.lean')
    p.add_argument('--namespace',default='Residual23')
    a=p.parse_args()
    text=generate(a.files,a.targets,a.namespace)
    dest=a.dest
    if a.write: dest.write_text(text)
    assert dest.read_text()==text
    print('Panel replay and Lean source match')
