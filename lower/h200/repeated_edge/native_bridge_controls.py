"""Exercise the complete native bridge with planted transported positives."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cross_body_splice import inverse
from global_checker_index_residual import GAPS
from inverse_six_test import conjugate
from model import corner_tree, group_actions, play, step, undo


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    with gzip.open(a.bank,'rt') as f:rows=[l.split() for l in f]
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree());acts=group_actions()
    script=Path(__file__).with_name('indexed_trace_bridge.py')
    results=[]
    with tempfile.TemporaryDirectory(prefix='fto-bridge-control-') as d:
        d=Path(d)
        for t in (0,313,997):
            r,i,w=rows[t];x=corners[int(i)]+bodies[int(r)]
            w=tuple(int(c,16) for c in w)
            g=(t+137)%len(acts);p,c=acts[g]
            original=step(inverse(c),step(x,inverse(p)))
            rename=inverse(bytes(conjugate(p)))
            sol=tuple(rename[m] for m in w)
            m=sol[0]^8
            target=play(original,undo((m,)))
            rem=d/f'rem{t}';rem.write_text(f'0\t{target.hex()}\n')
            dest=d/f'out{t}'
            subprocess.run([sys.executable,'-B',str(script),str(a.bank.resolve()),
                str(rem),str(dest),'--depth','1','--native'],check=True,
                stdout=subprocess.DEVNULL)
            report=json.loads((dest/'report.json').read_text())
            if report['solved']!=1 or not report['source_hits']:
                raise ValueError('planted bridge not recovered')
            results.append(dict(source_row=t,solved=1,source_hits=report['source_hits']))
    report=dict(controls=results,scope='Planted full-pipeline positives, dual-replayed.')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
