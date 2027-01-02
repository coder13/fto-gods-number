"""Bounded state-specific replacement of 6/7-turn windows in near solutions."""
import argparse,json,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'lower/h200')]
from model import identity,moves,step,play,undo,allow
from extend23 import check
from universal_corners import word,fmt
p=argparse.ArgumentParser()
p.add_argument('near',type=Path);p.add_argument('targets',type=Path)
p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
p.add_argument('--span',type=int,choices=(7,8),default=7)
a=p.parse_args();t=time.monotonic()
targets={k:bytes.fromhex(v) for k,v in (l.split() for l in a.targets.read_text().splitlines())}
near=[(k,word(w)) for k,w in (l.split() for l in a.near.read_text().splitlines())]
for k,w in near:
    from model import frames
    assert len(w)<=25 and play(targets[k],w) in frames
paths=[]
def visit(p,w):
    paths.append((w,p,play(identity,undo(w))))
    if len(w)<4:
        for m in range(16):
            if not w or allow[16*w[-1]+m]:visit(step(p,moves[m]),w+(m,))
visit(identity,())
with tempfile.TemporaryDirectory(prefix='fto-window-') as d:
    d=Path(d)
    with (d/'model').open('wb') as f:
        f.write(b''.join(moves));f.write(struct.pack('<I',len(paths)))
        for w,p,q in paths:
            f.write(bytes([len(w)])+fmt(w).encode()+b'0'*(4-len(w))+p+q)
    (d/'targets').write_text(''.join(f'{k} {targets[k].hex()} {fmt(w)}\n' for k,w in near))
    subprocess.run([str(a.native),str(d/'model'),str(d/'targets'),str(d/'out'),str(d/'stats'),str(a.span)],check=True)
    stats=(d/'stats').read_text().strip()
    raw=(d/'out').read_text().splitlines()
found={}
for line in raw:
    k,v=line.split();w=word(v)
    assert len(w)<=23
    check(targets[k],w)
    if k not in found or (len(w),w)<(len(found[k]),found[k]):found[k]=w
a.output.mkdir(parents=True,exist_ok=False)
(a.output/'solutions.tsv').write_text(''.join(f'{k}\t{fmt(w)}\n' for k,w in sorted(found.items())))
r=dict(input_candidates=len(near),input_targets=len({k for k,w in near}),new_targets=len(found),max_span=a.span,
       native=stats,seconds=round(time.monotonic()-t,3),
       scope='Preselected near words, exact colored-state window joins through the requested span. All positives dual-replayed.')
(a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
