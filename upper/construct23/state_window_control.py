"""Planted end-to-end control for state_window.py."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'lower/h200')]
from model import solved,play,undo,frames
from universal_corners import word
p=argparse.ArgumentParser()
p.add_argument('--native',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
w='012345670123456701010125'
s=play(solved,undo(word(w)))
assert play(s,word(w)) in frames
with tempfile.TemporaryDirectory(prefix='fto-window-control-') as td:
    d=Path(td)
    (d/'targets').write_text(f'control\t{s.hex()}\n')
    (d/'near').write_text(f'control\t{w}\n')
    subprocess.run([sys.executable,str(HERE/'state_window.py'),str(d/'near'),
                    str(d/'targets'),'--native',str(a.native),'--output',str(d/'out'),
                    '--span','8'],check=True,capture_output=True)
    r=json.loads((d/'out/result.json').read_text())
    k,v=(d/'out/solutions.tsv').read_text().split()
    assert k=='control' and len(v)<=23 and play(s,word(v)) in frames
    r.update(passed=True,original=w,solution=v)
a.output.write_text(json.dumps(r,indent=2)+'\n')
